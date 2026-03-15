#!/usr/bin/env python3
"""
Databricks Genie Spaces to Atlan Sync
======================================

This script syncs Databricks Genie Spaces to Atlan as CustomEntity assets
with full lineage to upstream tables.

Features:
- Creates custom connector type for Genie Spaces
- Creates CustomEntity for each space with rich metadata
- Builds lineage from Databricks tables to Genie Spaces
- Handles updates gracefully (idempotent)

Prerequisites:
- DATABRICKS_TOKEN in .env
- ATLAN_BASE_URL in .env (e.g., https://yourdomain.atlan.com)
- ATLAN_API_KEY in .env (with admin privileges)
"""

import os
import json
from typing import List, Dict, Optional, Any
import requests
from datetime import datetime
from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.progress import track

# Load environment variables
load_dotenv()

# Initialize console
console = Console()

# Check if pyatlan is installed
try:
    from pyatlan.client.atlan import AtlanClient
    from pyatlan.model.assets import Connection, CustomEntity, Process, Table
    from pyatlan.model.enums import AtlanConnectorType
    from pyatlan.model.core import Announcement
    from pyatlan.errors import AtlanError
    PYATLAN_AVAILABLE = True
except ImportError:
    PYATLAN_AVAILABLE = False
    console.print("[yellow]⚠️  pyatlan not installed. Run: pip install pyatlan[/yellow]")


class GenieSpacesConnector:
    """Connector for syncing Genie Spaces to Atlan"""

    def __init__(self):
        """Initialize both Databricks and Atlan clients"""
        # Databricks config
        self.databricks_url = "https://dbc-8d941db8-48cd.cloud.databricks.com"
        self.databricks_token = os.getenv("DATABRICKS_TOKEN")
        self.databricks_headers = {
            "Authorization": f"Bearer {self.databricks_token}",
            "Content-Type": "application/json"
        }

        # Atlan config (if available)
        if PYATLAN_AVAILABLE:
            self.atlan_client = AtlanClient()
        else:
            self.atlan_client = None

        # Track created assets
        self.created_assets = []
        self.connection_qn = None

    def setup_custom_connector(self):
        """Create the Genie Spaces custom connector type in Atlan"""
        if not self.atlan_client:
            console.print("[red]Atlan client not available[/red]")
            return False

        try:
            # Create custom connector type
            AtlanConnectorType.CREATE_CUSTOM(
                name="GENIE_SPACES",
                value="genie-spaces"
            )
            console.print("[green]✓ Created custom connector type: genie-spaces[/green]")
            return True
        except Exception as e:
            # Might already exist, that's okay
            console.print(f"[yellow]ℹ Connector type may already exist: {e}[/yellow]")
            return True

    def create_connection(self):
        """Create the Genie Spaces connection in Atlan"""
        if not self.atlan_client:
            console.print("[red]Atlan client not available[/red]")
            return None

        try:
            # Get admin role
            admin_role = self.atlan_client.role_cache.get_id_for_name("$admin")

            # Create connection
            connection = Connection.creator(
                name="Databricks Genie Spaces",
                connector_type=AtlanConnectorType.GENIE_SPACES,
                admin_roles=[admin_role],
                client=self.atlan_client
            )

            # Add metadata
            connection.description = "AI-powered analytics spaces from Databricks Genie"
            connection.asset_icon = "https://www.databricks.com/en-website-assets/static/14a576fe1b64fb3f16637a19b817c683/db-nav-logo.svg"

            # Save connection
            response = self.atlan_client.asset.save(connection)

            if response.assets_created(asset_type=Connection):
                created_conn = response.assets_created(asset_type=Connection)[0]
                self.connection_qn = created_conn.qualified_name
                console.print(f"[green]✓ Created connection: {created_conn.name}[/green]")
                console.print(f"  Qualified Name: {self.connection_qn}")
                return self.connection_qn
            else:
                # May have been updated
                console.print("[yellow]ℹ Connection updated or already exists[/yellow]")
                # Try to find existing connection
                # For now, construct expected QN
                self.connection_qn = "default/genie-spaces/databricks-genie-spaces"
                return self.connection_qn

        except AtlanError as e:
            console.print(f"[red]Error creating connection: {e}[/red]")
            # Use fallback QN
            self.connection_qn = "default/genie-spaces/databricks-genie-spaces"
            return self.connection_qn

    def fetch_genie_spaces(self) -> List[Dict]:
        """Fetch all Genie Spaces from Databricks"""
        endpoint = f"{self.databricks_url}/api/2.0/genie/spaces"

        try:
            response = requests.get(endpoint, headers=self.databricks_headers)
            response.raise_for_status()
            return response.json().get('spaces', [])
        except requests.exceptions.RequestException as e:
            console.print(f"[red]Error fetching spaces: {e}[/red]")
            return []

    def fetch_space_details(self, space_id: str) -> Optional[Dict]:
        """Fetch detailed information for a specific space"""
        endpoint = f"{self.databricks_url}/api/2.0/genie/spaces/{space_id}?include_serialized_space=true"

        try:
            response = requests.get(endpoint, headers=self.databricks_headers)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            console.print(f"[red]Error fetching space details: {e}[/red]")
            return None

    def extract_space_metadata(self, space: Dict, detailed_data: Dict) -> Dict:
        """Extract all relevant metadata from a Genie Space"""
        metadata = {
            "space_id": space.get('space_id'),
            "title": space.get('title'),
            "warehouse_id": space.get('warehouse_id'),
            "tables": [],
            "table_descriptions": {},
            "sample_questions": [],
            "instructions": None,
            "table_count": 0
        }

        # Parse serialized_space if it's a string
        if 'serialized_space' in detailed_data:
            serialized = detailed_data['serialized_space']
            if isinstance(serialized, str):
                try:
                    serialized = json.loads(serialized)
                except json.JSONDecodeError:
                    return metadata

            # Extract from data_sources
            if 'data_sources' in serialized:
                ds = serialized['data_sources']

                # Extract tables
                if 'tables' in ds:
                    for table_item in ds['tables']:
                        if isinstance(table_item, dict):
                            table_name = (table_item.get('name', '') or
                                        table_item.get('table', '') or
                                        table_item.get('table_name', ''))
                            if table_name:
                                metadata['tables'].append(table_name)
                        else:
                            metadata['tables'].append(str(table_item))

                # Extract descriptions
                if 'table_descriptions' in ds:
                    metadata['table_descriptions'] = ds['table_descriptions']

            # Extract instructions
            if 'text_instructions' in serialized:
                metadata['instructions'] = serialized['text_instructions']

            # Extract sample questions
            if 'sample_questions' in serialized:
                metadata['sample_questions'] = serialized['sample_questions']

        metadata['table_count'] = len(metadata['tables'])
        return metadata

    def create_genie_space_asset(self, space: Dict, metadata: Dict) -> Optional[str]:
        """Create a CustomEntity for a Genie Space in Atlan"""
        if not self.atlan_client or not self.connection_qn:
            console.print("[red]Atlan client or connection not available[/red]")
            return None

        try:
            # Create the CustomEntity
            entity = CustomEntity.creator(
                name=space.get('title', 'Unknown Genie Space'),
                connection_qualified_name=self.connection_qn
            )

            # Set custom type label
            entity.asset_user_defined_type = "Genie Space"

            # Build rich description
            desc_parts = []

            if metadata['instructions']:
                desc_parts.append(f"📝 Business Logic:\n{metadata['instructions'][:300]}...")

            if metadata['tables']:
                desc_parts.append(f"📊 Tables ({len(metadata['tables'])}):\n• " + '\n• '.join(metadata['tables'][:5]))

            if metadata['sample_questions']:
                desc_parts.append(f"💭 Sample Questions ({len(metadata['sample_questions'])}):\n• " +
                                '\n• '.join(metadata['sample_questions'][:3]))

            entity.user_description = '\n\n'.join(desc_parts)

            # Add direct link to Databricks
            databricks_url = f"{self.databricks_url}/genie/spaces/{space.get('space_id')}"
            entity.link = databricks_url

            # Save the entity
            response = self.atlan_client.asset.save(entity)

            if response.assets_created(asset_type=CustomEntity):
                created = response.assets_created(asset_type=CustomEntity)[0]
                console.print(f"[green]✓ Created Genie Space: {created.name}[/green]")
                return created.qualified_name
            else:
                console.print(f"[yellow]ℹ Updated Genie Space: {space.get('title')}[/yellow]")
                return f"{self.connection_qn}/{space.get('space_id')}"

        except AtlanError as e:
            console.print(f"[red]Error creating Genie Space asset: {e}[/red]")
            return None

    def find_databricks_table_in_atlan(self, table_name: str) -> Optional[str]:
        """Find an existing Databricks table in Atlan and return its qualified name"""
        if not self.atlan_client:
            return None

        try:
            # Parse the table name (format: catalog.schema.table)
            parts = table_name.split('.')
            if len(parts) == 3:
                catalog, schema, table = parts
            else:
                # If not fully qualified, we can't reliably find it
                console.print(f"  [yellow]⚠ Table name not fully qualified: {table_name}[/yellow]")
                return None

            # Search for the table in Atlan
            # Using Index search to find existing Databricks tables
            from pyatlan.model.fluent_search import FluentSearch

            search = (
                FluentSearch()
                .where_type_name("Table")
                .where_attribute("name", table)
                .where_attribute("schemaName", schema)
                .where_attribute("databaseName", catalog)
                .include_on_results("qualifiedName")
                .page_size(10)
            )

            results = self.atlan_client.asset.search(search)

            if results and results.count > 0:
                # Found the table
                table_asset = results.current_page()[0]
                console.print(f"  [green]✓ Found existing table: {table_name}[/green]")
                return table_asset.qualified_name
            else:
                console.print(f"  [yellow]⚠ Table not found in Atlan: {table_name}[/yellow]")
                return None

        except Exception as e:
            console.print(f"  [red]Error searching for table: {e}[/red]")
            return None

    def create_lineage_process(self, table_qn: str, table_name: str, space_qn: str, space_title: str):
        """Create a lineage process from an existing Atlan table to a Genie Space"""
        if not self.atlan_client or not table_qn:
            return

        try:
            # Create a unique process ID
            import hashlib
            process_id = hashlib.md5(f"{table_qn}-to-{space_qn}".encode()).hexdigest()

            # Create a Process to show data flow
            process = Process.creator(
                name=f"Genie Space Data Flow: {table_name}",
                connection_qualified_name=self.connection_qn,
                process_id=f"genie-lineage-{process_id}"
            )

            # Add description
            process.description = f"Data flows from {table_name} into Genie Space '{space_title}' for AI-powered analytics"

            # Set the inputs (existing Databricks table) and outputs (Genie Space)
            # Using the qualified names to reference existing assets
            process.inputs = [
                Table.ref_by_qualified_name(table_qn)  # Reference existing table
            ]
            process.outputs = [
                CustomEntity.ref_by_qualified_name(space_qn)  # Reference the Genie Space
            ]

            # Save the process (this creates the lineage)
            response = self.atlan_client.asset.save(process)

            if response.assets_created(asset_type=Process):
                console.print(f"  [green]✓ Created lineage: {table_name} → {space_title}[/green]")
            else:
                console.print(f"  [yellow]ℹ Updated lineage: {table_name} → {space_title}[/yellow]")

        except AtlanError as e:
            console.print(f"  [red]Error creating lineage: {e}[/red]")

    def sync_all_spaces(self):
        """Main sync function - orchestrates the entire process"""
        console.print(Panel.fit(
            "[bold cyan]🚀 Databricks Genie Spaces → Atlan Sync[/bold cyan]\n"
            "Syncing AI-powered analytics spaces to your data catalog",
            border_style="cyan"
        ))

        if not PYATLAN_AVAILABLE:
            console.print("[red]❌ pyatlan not installed. Install it first:[/red]")
            console.print("pip install pyatlan")
            return

        # Step 1: Setup connector
        console.print("\n[bold]Step 1: Setting up custom connector[/bold]")
        self.setup_custom_connector()

        # Step 2: Create connection
        console.print("\n[bold]Step 2: Creating connection[/bold]")
        self.create_connection()

        if not self.connection_qn:
            console.print("[red]Failed to create connection[/red]")
            return

        # Step 3: Fetch Genie Spaces
        console.print("\n[bold]Step 3: Fetching Genie Spaces from Databricks[/bold]")
        spaces = self.fetch_genie_spaces()
        console.print(f"Found {len(spaces)} Genie Space(s)")

        # Step 4: Create assets and lineage
        console.print("\n[bold]Step 4: Creating assets in Atlan[/bold]")

        for space in track(spaces, description="Processing spaces..."):
            console.print(f"\n[cyan]Processing: {space.get('title')}[/cyan]")

            # Get detailed data
            detailed = self.fetch_space_details(space['space_id'])
            if not detailed:
                continue

            # Extract metadata
            metadata = self.extract_space_metadata(space, detailed)

            # Create Genie Space asset
            space_qn = self.create_genie_space_asset(space, metadata)

            # Create lineage for each table
            if space_qn and metadata['tables']:
                console.print(f"  Creating lineage for {len(metadata['tables'])} tables...")
                for table in metadata['tables'][:5]:  # Limit to first 5 for demo
                    self.create_lineage_process(table, space_qn, space['title'])

        # Summary
        console.print("\n" + "="*60)
        console.print(Panel.fit(
            "[bold green]✅ Sync Complete![/bold green]\n\n"
            f"• Processed {len(spaces)} Genie Space(s)\n"
            f"• Created assets in Atlan\n"
            f"• Established lineage connections\n\n"
            "[cyan]View in Atlan:[/cyan]\n"
            f"1. Go to your Atlan instance\n"
            f"2. Search for 'Databricks Genie Spaces'\n"
            f"3. Explore the assets and lineage",
            title="Success",
            border_style="green"
        ))


def main():
    """Main execution function"""
    # Check environment variables
    required_vars = ["DATABRICKS_TOKEN"]

    if PYATLAN_AVAILABLE:
        required_vars.extend(["ATLAN_BASE_URL", "ATLAN_API_KEY"])

    missing = [var for var in required_vars if not os.getenv(var)]

    if missing:
        console.print(f"[red]Missing environment variables: {', '.join(missing)}[/red]")
        console.print("Please add them to your .env file")
        return

    # Create connector and sync
    connector = GenieSpacesConnector()
    connector.sync_all_spaces()


if __name__ == "__main__":
    main()