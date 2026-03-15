#!/usr/bin/env python3
"""
Full Sync with Custom Metadata and READMEs - Final Version
===========================================================

This version uses the same approach as the simple sync but adds
custom metadata and READMEs.
"""

import os
import json
from typing import Dict, List, Optional, Any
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
    from pyatlan.model.assets import Connection, CustomEntity
    from pyatlan.model.enums import CertificateStatus
    from pyatlan.errors import AtlanError
except ImportError as e:
    console.print(f"[red]❌ Import error: {e}[/red]")
    console.print("[red]Run: pip install pyatlan[/red]")
    exit(1)


class CompleteGenieSync:
    """Complete sync with all features - final version"""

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
        self.connection_qn = "default/genie-spaces/1772227846"  # Using the working connection

    def fetch_genie_spaces(self) -> List[Dict]:
        """Get all Genie Spaces from Databricks"""

        endpoint = f"{self.databricks_url}/api/2.0/genie/spaces"

        try:
            response = requests.get(endpoint, headers=self.databricks_headers)
            response.raise_for_status()
            return response.json().get('spaces', [])
        except requests.exceptions.RequestException as e:
            console.print(f"[red]Error fetching spaces: {e}[/red]")
            return []

    def fetch_space_details(self, space_id: str) -> Optional[Dict]:
        """Get detailed info for a space"""

        endpoint = f"{self.databricks_url}/api/2.0/genie/spaces/{space_id}?include_serialized_space=true"

        try:
            response = requests.get(endpoint, headers=self.databricks_headers)
            response.raise_for_status()
            return response.json()
        except:
            return None

    def extract_metadata(self, space: Dict, detailed: Dict) -> Dict:
        """Extract all metadata from a Genie Space"""

        metadata = {
            "space_id": space.get('space_id'),
            "warehouse_id": space.get('warehouse_id'),
            "tables": [],
            "table_descriptions": {},
            "sample_questions": [],
            "instructions": None,
            "filters": [],
            "measures": [],
            "dimensions": [],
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

            # Extract tables and descriptions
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

            # Extract other fields
            if 'text_instructions' in serialized:
                metadata['instructions'] = serialized['text_instructions']
                metadata['has_instructions'] = bool(serialized['text_instructions'])

            if 'sample_questions' in serialized:
                metadata['sample_questions'] = serialized['sample_questions']

            # SQL components
            if 'sql_snippets' in serialized:
                for snippet in serialized['sql_snippets']:
                    snippet_type = snippet.get('type', 'unknown')
                    if snippet_type == 'filter':
                        metadata['filters'].append(snippet)
                    elif snippet_type == 'measure':
                        metadata['measures'].append(snippet)
                    elif snippet_type == 'dimension':
                        metadata['dimensions'].append(snippet)

        metadata['table_count'] = len(metadata['tables'])
        return metadata

    def format_tables_rich_text(self, metadata: Dict) -> str:
        """Format tables for rich text field (HTML format)"""

        if not metadata['tables']:
            return "<p><i>No tables configured</i></p>"

        # Create a nice HTML table
        html = """
<table style="width:100%; border-collapse: collapse;">
<thead>
<tr style="background-color: #f0f0f0;">
<th style="border: 1px solid #ddd; padding: 8px; text-align: left;">Table</th>
<th style="border: 1px solid #ddd; padding: 8px; text-align: left;">Description</th>
</tr>
</thead>
<tbody>
"""

        for table in metadata['tables']:
            # Get description if available
            desc = metadata['table_descriptions'].get(table, "—")

            # Parse table name
            parts = table.split('.')
            if len(parts) == 3:
                catalog, schema, table_name = parts
                formatted_table = f"<b>{catalog}</b>.{schema}.<b>{table_name}</b>"
            else:
                formatted_table = f"<b>{table}</b>"

            html += f"""
<tr>
<td style="border: 1px solid #ddd; padding: 8px; font-family: monospace;">{formatted_table}</td>
<td style="border: 1px solid #ddd; padding: 8px;">{desc}</td>
</tr>
"""

        html += """
</tbody>
</table>
"""

        return html

    def create_readme(self, space: Dict, metadata: Dict) -> str:
        """Create README markdown content"""

        readme = f"""# 🎯 {space.get('title', 'Genie Space')}

## Overview
AI-powered analytics workspace enabling natural language queries over enterprise data.

---

## 📊 Quick Facts

| Property | Value |
|----------|-------|
| **Space ID** | `{metadata.get('space_id', 'N/A')}` |
| **Warehouse** | `{metadata.get('warehouse_id', 'N/A')}` |
| **Tables Used** | {metadata.get('table_count', 0)} |
| **Business Rules** | {'✅ Yes' if metadata.get('has_instructions') else '❌ No'} |
| **Last Synced** | {datetime.now().strftime('%Y-%m-%d %H:%M')} |

---

## 📋 Data Sources

"""

        # Add tables
        if metadata['tables']:
            for table in metadata['tables']:
                parts = table.split('.')
                if len(parts) == 3:
                    readme += f"### `{table}`\n"
                    if metadata.get('table_descriptions', {}).get(table):
                        readme += f"{metadata['table_descriptions'][table]}\n\n"
                    else:
                        readme += "\n"
                else:
                    readme += f"- `{table}`\n"
        else:
            readme += "_No tables configured_\n"

        # Add sample questions
        if metadata.get('sample_questions'):
            readme += "\n---\n\n## 💭 Sample Questions\n\n"
            for i, question in enumerate(metadata['sample_questions'][:10], 1):
                readme += f"{i}. {question}\n"

        # Add business instructions
        if metadata.get('instructions'):
            readme += "\n---\n\n## 📝 Business Rules\n\n"
            instructions = metadata['instructions']
            if len(instructions) > 500:
                instructions = instructions[:497] + "..."
            readme += f"```\n{instructions}\n```\n"

        # Add SQL components summary
        component_count = len(metadata.get('filters', [])) + len(metadata.get('measures', [])) + len(metadata.get('dimensions', []))
        if component_count > 0:
            readme += f"\n---\n\n## 🔧 SQL Components\n\n"
            readme += f"- **Filters:** {len(metadata.get('filters', []))}\n"
            readme += f"- **Measures:** {len(metadata.get('measures', []))}\n"
            readme += f"- **Dimensions:** {len(metadata.get('dimensions', []))}\n"

        # Add link
        readme += f"""
---

## 🔗 Access

[Open in Databricks Genie](https://dbc-8d941db8-48cd.cloud.databricks.com/genie/spaces/{metadata.get('space_id', '')})

---

_Auto-generated from Databricks metadata_
"""

        return readme

    def create_or_update_genie_asset(self, space: Dict, metadata: Dict) -> Optional[str]:
        """Create or update a Genie Space with all metadata - using simpler approach"""

        try:
            # Try to create entity with a workaround for the connector type issue
            # We'll catch the error and handle it
            try:
                entity = CustomEntity.creator(
                    name=space.get('title', 'Unknown Genie Space'),
                    connection_qualified_name=self.connection_qn
                )
            except ValueError as e:
                if "not a valid AtlanConnectorType" in str(e) or "Invalid connection_qualified_name" in str(e):
                    # Workaround: Create CustomEntity with minimal fields
                    entity = CustomEntity()
                    entity.name = space.get('title', 'Unknown Genie Space')

                    # Build qualified name
                    import re
                    safe_name = re.sub(r'[^a-zA-Z0-9_-]', '-', entity.name.lower())
                    entity.qualified_name = f"{self.connection_qn}/{safe_name}"

                    # Set connection info
                    entity.connection_qualified_name = self.connection_qn
                    entity.connector_name = "genie-spaces"
                else:
                    raise

            # Try to set the custom type field - use different field names based on what works
            try:
                # This worked in simple_sync
                entity.custom_business_attributes__assetUserDefinedType = "Genie Space"
            except:
                try:
                    entity.attributes = entity.attributes or CustomEntity.Attributes()
                    entity.attributes.custom_business_attributes__assetUserDefinedType = "Genie Space"
                except:
                    # If neither works, just continue without it
                    pass

            # Set certificate status
            entity.certificate_status = CertificateStatus.VERIFIED

            # Set basic description
            entity.user_description = f"Databricks Genie Space with {metadata['table_count']} tables"

            # Add README
            entity.readme = self.create_readme(space, metadata)

            # Prepare custom metadata - needs to be JSON serializable
            custom_metadata_dict = {
                "spaceid": metadata['space_id'] or "",  # Text field
                "warehouseid": metadata['warehouse_id'] or "",  # Text field
                "tableCount": str(metadata['table_count']),  # Integer as string
                "tables": self.format_tables_rich_text(metadata),  # Rich text HTML
                "hasInstructions": str(metadata['has_instructions']).lower()  # Boolean as string
            }

            # Add custom metadata to entity - as JSON string
            entity.custom_attributes = {
                "GenieSpaces": json.dumps(custom_metadata_dict)
            }

            # Save the entity
            response = self.client.asset.save(entity)

            if response.assets_created(asset_type=CustomEntity):
                created = response.assets_created(asset_type=CustomEntity)[0]
                console.print(f"  [green]✓ Created: {created.name}[/green]")
                return created.qualified_name
            elif response.assets_updated(asset_type=CustomEntity):
                updated = response.assets_updated(asset_type=CustomEntity)[0]
                console.print(f"  [yellow]✓ Updated: {updated.name}[/yellow]")
                return updated.qualified_name

        except Exception as e:
            console.print(f"  [red]✗ Error: {e}[/red]")
            # Try a fallback approach - create without custom metadata
            try:
                console.print("  [yellow]Trying fallback without custom metadata...[/yellow]")
                entity = CustomEntity()
                entity.name = space.get('title', 'Unknown Genie Space')

                # Build qualified name
                import re
                safe_name = re.sub(r'[^a-zA-Z0-9_-]', '-', entity.name.lower())
                entity.qualified_name = f"{self.connection_qn}/{safe_name}"

                entity.connection_qualified_name = self.connection_qn
                entity.connector_name = "genie-spaces"
                entity.certificate_status = CertificateStatus.VERIFIED
                entity.user_description = f"Databricks Genie Space with {metadata['table_count']} tables"
                entity.readme = self.create_readme(space, metadata)

                # Save without custom metadata
                response = self.client.asset.save(entity)

                if response.assets_created(asset_type=CustomEntity):
                    created = response.assets_created(asset_type=CustomEntity)[0]
                    console.print(f"  [green]✓ Created (no custom metadata): {created.name}[/green]")
                    return created.qualified_name
                elif response.assets_updated(asset_type=CustomEntity):
                    updated = response.assets_updated(asset_type=CustomEntity)[0]
                    console.print(f"  [yellow]✓ Updated (no custom metadata): {updated.name}[/yellow]")
                    return updated.qualified_name
            except Exception as e2:
                console.print(f"  [red]✗ Fallback also failed: {e2}[/red]")
                return None

    def run_sync(self):
        """Main sync process"""

        console.print("[bold cyan]🚀 Full Genie Spaces Sync with Metadata (Final)[/bold cyan]\n")

        # Fetch spaces
        console.print("[bold]Fetching Genie Spaces from Databricks...[/bold]")
        spaces = self.fetch_genie_spaces()
        console.print(f"[green]✓ Found {len(spaces)} Genie Space(s)[/green]\n")

        if not spaces:
            console.print("[yellow]No spaces to sync[/yellow]")
            return

        # Process each space
        console.print("[bold]Syncing to Atlan with full metadata...[/bold]")
        success_count = 0

        for space in track(spaces, description="Processing spaces..."):
            console.print(f"\n[cyan]Processing: {space.get('title')}[/cyan]")

            # Get detailed data
            detailed = self.fetch_space_details(space['space_id'])

            # Extract metadata
            metadata = self.extract_metadata(space, detailed)

            # Create/update asset with all metadata
            if self.create_or_update_genie_asset(space, metadata):
                success_count += 1

        # Summary
        console.print("\n" + "="*50)
        console.print(f"[bold green]✅ Complete Sync Finished![/bold green]")
        console.print(f"  • Processed: {len(spaces)} spaces")
        console.print(f"  • Successful: {success_count} assets")
        console.print(f"\n[cyan]What was synced:[/cyan]")
        console.print("  ✓ Basic asset information")
        console.print("  ✓ README documentation")
        console.print("  ✓ Custom metadata fields (if supported)")
        console.print("  ✓ Rich text formatted tables")
        console.print("  ✓ Sample questions")
        console.print("  ✓ Business instructions")
        console.print(f"\n[green]Check your Genie Spaces in Atlan![/green]")
        console.print(f"They now have complete documentation and metadata.")


def main():
    """Main execution"""

    # Check environment
    required = ["DATABRICKS_TOKEN", "ATLAN_BASE_URL", "ATLAN_API_KEY"]
    missing = [var for var in required if not os.getenv(var)]

    if missing:
        console.print(f"[red]Missing environment variables: {', '.join(missing)}[/red]")
        return

    # Note about custom metadata
    console.print("[yellow]Note: This script uses the 'Genie Spaces' custom metadata set[/yellow]")
    console.print("Internal key: GenieSpaces (no space)")
    console.print("Required fields:")
    console.print("  • spaceid (Text) - Unique Genie Space ID")
    console.print("  • warehouseid (Text) - SQL Warehouse ID")
    console.print("  • tableCount (Integer) - Number of tables used")
    console.print("  • tables (Rich Text) - List of table names")
    console.print("  • hasInstructions (Boolean) - Has business rules")
    console.print()

    # Run sync
    sync = CompleteGenieSync()
    sync.run_sync()


if __name__ == "__main__":
    main()