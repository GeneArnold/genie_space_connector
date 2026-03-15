#!/usr/bin/env python3
"""
Update Existing Genie Spaces with Custom Metadata
==================================================

This script finds existing Genie Space entities and updates them with
custom metadata and READMEs.
"""

import os
import json
from typing import Dict, List, Optional
import requests
from datetime import datetime
from dotenv import load_dotenv
from rich.console import Console
from rich.progress import track

# Load environment variables
load_dotenv()

# Initialize console
console = Console()

try:
    from pyatlan.client.atlan import AtlanClient
    from pyatlan.model.assets import CustomEntity
    from pyatlan.model.fluent_search import FluentSearch
    from pyatlan.errors import AtlanError
except ImportError as e:
    console.print(f"[red]❌ Import error: {e}[/red]")
    exit(1)


class UpdateGenieMetadata:
    """Update existing Genie Spaces with metadata"""

    def __init__(self):
        # Databricks config
        self.databricks_url = "https://dbc-8d941db8-48cd.cloud.databricks.com"
        self.databricks_token = os.getenv("DATABRICKS_TOKEN")
        self.databricks_headers = {
            "Authorization": f"Bearer {self.databricks_token}",
            "Content-Type": "application/json"
        }

        # Atlan client
        self.client = AtlanClient()

    def find_existing_genie_spaces(self) -> List[CustomEntity]:
        """Find all existing Genie Space entities in Atlan"""

        console.print("[bold]Searching for existing Genie Spaces in Atlan...[/bold]")

        try:
            # Use simpler search approach
            from pyatlan.model.search import IndexSearchRequest

            # Create a basic request to find CustomEntity assets
            request = IndexSearchRequest(
                dsl={
                    "from": 0,
                    "size": 50,
                    "query": {
                        "bool": {
                            "filter": [
                                {"term": {"__typeName.keyword": "CustomEntity"}}
                            ]
                        }
                    }
                },
                attributes=[
                    "name",
                    "qualifiedName",
                    "connectionQualifiedName",
                    "connectorName",
                    "customAttributes",
                    "userDescription",
                    "assetUserDefinedType",
                    "guid"
                ]
            )

            response = self.client.asset.search(request)

            # Filter for Genie Spaces
            genie_spaces = []
            for asset in response.current_page():
                # Check if it's a Genie Space (by type or connection)
                is_genie = False

                # Check by connection qualified name
                if hasattr(asset, 'connection_qualified_name'):
                    if 'genie-spaces' in asset.connection_qualified_name:
                        is_genie = True

                # Check by user defined type
                if hasattr(asset, 'asset_user_defined_type'):
                    if asset.asset_user_defined_type == "Genie Space":
                        is_genie = True

                if is_genie:
                    genie_spaces.append(asset)
                    console.print(f"  Found: {asset.name} ({asset.guid})")

            console.print(f"[green]✓ Found {len(genie_spaces)} Genie Space(s)[/green]\n")
            return genie_spaces

        except Exception as e:
            console.print(f"[red]Error searching: {e}[/red]")
            return []

    def fetch_databricks_metadata(self, space_name: str) -> Optional[Dict]:
        """Fetch metadata from Databricks for a specific space"""

        # Get all spaces
        endpoint = f"{self.databricks_url}/api/2.0/genie/spaces"

        try:
            response = requests.get(endpoint, headers=self.databricks_headers)
            response.raise_for_status()
            spaces = response.json().get('spaces', [])

            # Find matching space
            for space in spaces:
                if space.get('title') == space_name:
                    # Get detailed info
                    space_id = space['space_id']
                    detail_endpoint = f"{self.databricks_url}/api/2.0/genie/spaces/{space_id}?include_serialized_space=true"
                    detail_response = requests.get(detail_endpoint, headers=self.databricks_headers)
                    detail_response.raise_for_status()

                    return self.extract_metadata(space, detail_response.json())

            return None

        except Exception as e:
            console.print(f"[yellow]Could not fetch Databricks metadata: {e}[/yellow]")
            return None

    def extract_metadata(self, space: Dict, detailed: Dict) -> Dict:
        """Extract metadata from Databricks response"""

        metadata = {
            "space_id": space.get('space_id'),
            "warehouse_id": space.get('warehouse_id'),
            "tables": [],
            "table_descriptions": {},
            "sample_questions": [],
            "instructions": None,
            "table_count": 0,
            "has_instructions": False
        }

        if detailed and 'serialized_space' in detailed:
            serialized = detailed['serialized_space']

            # Parse if string
            if isinstance(serialized, str):
                try:
                    serialized = json.loads(serialized)
                except:
                    return metadata

            # Extract data
            if 'data_sources' in serialized:
                ds = serialized['data_sources']

                if 'tables' in ds:
                    for table_item in ds['tables']:
                        if isinstance(table_item, dict):
                            table_name = (table_item.get('name') or
                                        table_item.get('table') or
                                        table_item.get('table_name', ''))
                            if table_name:
                                metadata['tables'].append(table_name)
                        else:
                            metadata['tables'].append(str(table_item))

                if 'table_descriptions' in ds:
                    metadata['table_descriptions'] = ds['table_descriptions']

            if 'text_instructions' in serialized:
                metadata['instructions'] = serialized['text_instructions']
                metadata['has_instructions'] = bool(serialized['text_instructions'])

            if 'sample_questions' in serialized:
                metadata['sample_questions'] = serialized['sample_questions']

        metadata['table_count'] = len(metadata['tables'])
        return metadata

    def format_tables_rich_text(self, metadata: Dict) -> str:
        """Format tables for rich text field"""

        if not metadata['tables']:
            return "<p><i>No tables configured</i></p>"

        html = """<table style="width:100%; border-collapse: collapse;">
<thead>
<tr style="background-color: #f0f0f0;">
<th style="border: 1px solid #ddd; padding: 8px;">Table</th>
<th style="border: 1px solid #ddd; padding: 8px;">Description</th>
</tr>
</thead>
<tbody>"""

        for table in metadata['tables']:
            desc = metadata['table_descriptions'].get(table, "—")
            parts = table.split('.')
            if len(parts) == 3:
                formatted_table = f"<b>{parts[0]}</b>.{parts[1]}.<b>{parts[2]}</b>"
            else:
                formatted_table = f"<b>{table}</b>"

            html += f"""
<tr>
<td style="border: 1px solid #ddd; padding: 8px; font-family: monospace;">{formatted_table}</td>
<td style="border: 1px solid #ddd; padding: 8px;">{desc}</td>
</tr>"""

        html += """
</tbody>
</table>"""

        return html

    def update_entity_with_metadata(self, entity: CustomEntity, metadata: Dict) -> bool:
        """Update an existing entity with custom metadata"""

        try:
            # Create an updater by trimming to required fields
            updater = entity.trim_to_required()

            # Prepare custom metadata
            custom_metadata_dict = {
                "spaceid": metadata['space_id'] or "",
                "warehouseid": metadata['warehouse_id'] or "",
                "tableCount": str(metadata['table_count']),
                "tables": self.format_tables_rich_text(metadata),
                "hasInstructions": str(metadata['has_instructions']).lower()
            }

            # Set custom metadata - using the correct key
            updater.custom_attributes = {
                "GeneSpacesDetails": json.dumps(custom_metadata_dict)
            }

            # Also update description with summary
            updater.user_description = f"""Databricks Genie Space with {metadata['table_count']} tables.
Space ID: {metadata['space_id']}
Warehouse: {metadata['warehouse_id']}"""

            if metadata['has_instructions']:
                updater.user_description += "\n✓ Has custom business instructions"

            # Save the update
            console.print(f"    Applying custom metadata...")
            response = self.client.asset.save(updater)

            if response.assets_updated(asset_type=CustomEntity):
                console.print(f"    [green]✓ Custom metadata applied successfully[/green]")

                # Check what was actually saved
                updated = response.assets_updated(asset_type=CustomEntity)[0]
                if hasattr(updated, 'custom_attributes') and updated.custom_attributes:
                    console.print(f"    [dim]Custom attributes present: {bool(updated.custom_attributes)}[/dim]")

                return True
            else:
                console.print(f"    [yellow]⚠ No update detected[/yellow]")
                return False

        except Exception as e:
            console.print(f"    [red]✗ Error updating: {e}[/red]")
            if "Invalid key" in str(e):
                console.print("    [yellow]Hint: Check if 'GeneSpacesDetails' custom metadata set exists[/yellow]")
            return False

    def run_update(self):
        """Main update process"""

        console.print("[bold cyan]🔄 Updating Existing Genie Spaces with Custom Metadata[/bold cyan]\n")

        # Find existing entities
        existing_entities = self.find_existing_genie_spaces()

        if not existing_entities:
            console.print("[yellow]No existing Genie Spaces found in Atlan[/yellow]")
            return

        # Update each entity
        console.print("[bold]Updating entities with custom metadata...[/bold]\n")
        success_count = 0

        for entity in existing_entities:
            console.print(f"[cyan]Processing: {entity.name}[/cyan]")

            # Fetch metadata from Databricks
            metadata = self.fetch_databricks_metadata(entity.name)

            if not metadata:
                console.print(f"  [yellow]⚠ No Databricks metadata found[/yellow]\n")
                continue

            console.print(f"  Space ID: {metadata['space_id']}")
            console.print(f"  Tables: {metadata['table_count']}")

            # Update the entity
            if self.update_entity_with_metadata(entity, metadata):
                success_count += 1

            console.print()

        # Summary
        console.print("="*50)
        console.print(f"[bold green]✅ Update Complete![/bold green]")
        console.print(f"  • Processed: {len(existing_entities)} entities")
        console.print(f"  • Successfully updated: {success_count}")
        console.print(f"\n[cyan]Check your Genie Spaces in Atlan to verify the custom metadata![/cyan]")


def main():
    """Main execution"""

    # Check environment
    required = ["DATABRICKS_TOKEN", "ATLAN_BASE_URL", "ATLAN_API_KEY"]
    missing = [var for var in required if not os.getenv(var)]

    if missing:
        console.print(f"[red]Missing environment variables: {', '.join(missing)}[/red]")
        return

    # Note about custom metadata
    console.print("[yellow]Note: This script updates existing entities with 'Gene Spaces Details' custom metadata[/yellow]")
    console.print("Internal key: GeneSpacesDetails\n")

    # Run updater
    updater = UpdateGenieMetadata()
    updater.run_update()


if __name__ == "__main__":
    main()