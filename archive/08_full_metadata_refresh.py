#!/usr/bin/env python3
"""
Full Metadata Refresh for Existing Genie Spaces
================================================

This script fetches complete metadata from Databricks and updates
all existing Genie Spaces in Atlan.
"""

import os
import json
from typing import Dict, Optional
import requests
from dotenv import load_dotenv
from rich.console import Console
from rich.progress import track
import re

# Load environment variables
load_dotenv()

# Initialize console
console = Console()

try:
    from pyatlan.client.atlan import AtlanClient
    from pyatlan.model.assets import CustomEntity
    from pyatlan.errors import AtlanError
except ImportError as e:
    console.print(f"[red]❌ Import error: {e}[/red]")
    exit(1)


class FullMetadataRefresh:
    """Refresh all Genie Spaces with complete metadata"""

    def __init__(self):
        self.client = AtlanClient()
        self.connection_qn = "default/genie-spaces/1772227846"

        # Databricks config
        self.databricks_url = "https://dbc-8d941db8-48cd.cloud.databricks.com"
        self.databricks_token = os.getenv("DATABRICKS_TOKEN")
        self.databricks_headers = {
            "Authorization": f"Bearer {self.databricks_token}",
            "Content-Type": "application/json"
        }

    def fetch_detailed_metadata(self, space_id: str) -> Optional[Dict]:
        """Fetch detailed metadata for a specific space"""
        endpoint = f"{self.databricks_url}/api/2.0/genie/spaces/{space_id}?include_serialized_space=true"

        try:
            response = requests.get(endpoint, headers=self.databricks_headers)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            console.print(f"    [yellow]Could not fetch detailed data: {e}[/yellow]")
            return None

    def extract_full_metadata(self, space: Dict, detailed: Dict) -> Dict:
        """Extract complete metadata from Databricks response"""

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

        metadata['table_count'] = len(metadata['tables'])
        return metadata

    def format_tables_rich_text(self, metadata: Dict) -> str:
        """Format tables for rich text field with full details"""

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

    def build_qualified_name(self, space_name: str) -> str:
        """Build the expected qualified name for a space"""
        safe_name = re.sub(r'[^a-zA-Z0-9_-]', '-', space_name.lower())
        return f"{self.connection_qn}/{safe_name}"

    def refresh_all_spaces(self):
        """Main process to refresh all spaces with complete metadata"""

        console.print("[bold cyan]🔄 Full Metadata Refresh for Genie Spaces[/bold cyan]\n")

        # Get all spaces from Databricks
        console.print("[bold]Fetching all spaces from Databricks...[/bold]")
        endpoint = f"{self.databricks_url}/api/2.0/genie/spaces"

        try:
            response = requests.get(endpoint, headers=self.databricks_headers)
            response.raise_for_status()
            spaces = response.json().get('spaces', [])
        except Exception as e:
            console.print(f"[red]Error: {e}[/red]")
            return

        console.print(f"[green]Found {len(spaces)} spaces[/green]\n")

        # Process each space
        console.print("[bold]Refreshing metadata for each space...[/bold]\n")
        success_count = 0
        table_counts = []

        for space in track(spaces, description="Processing spaces..."):
            space_name = space.get('title', 'Unknown')
            space_id = space.get('space_id')

            console.print(f"\n[cyan]{space_name}[/cyan]")
            console.print(f"  Space ID: {space_id}")

            # Get detailed metadata
            detailed = self.fetch_detailed_metadata(space_id)
            if not detailed:
                console.print("  [yellow]⚠ Could not fetch detailed metadata[/yellow]")
                continue

            # Extract full metadata
            metadata = self.extract_full_metadata(space, detailed)
            console.print(f"  Tables found: {metadata['table_count']}")
            console.print(f"  Has instructions: {metadata['has_instructions']}")
            if metadata['sample_questions']:
                console.print(f"  Sample questions: {len(metadata['sample_questions'])}")

            table_counts.append(metadata['table_count'])

            # Build qualified name and get entity
            qn = self.build_qualified_name(space_name)

            try:
                # Get the existing entity
                entity = self.client.asset.get_by_qualified_name(
                    qualified_name=qn,
                    asset_type=CustomEntity
                )

                # Create updater
                updater = entity.trim_to_required()

                # Prepare custom metadata with full details
                custom_metadata_dict = {
                    "spaceid": metadata['space_id'] or "",
                    "warehouseid": metadata['warehouse_id'] or "",
                    "tableCount": str(metadata['table_count']),
                    "tables": self.format_tables_rich_text(metadata),
                    "hasInstructions": str(metadata['has_instructions']).lower()
                }

                # Set custom metadata
                updater.custom_attributes = {
                    "GeneSpacesDetails": json.dumps(custom_metadata_dict)
                }

                # Also update description with more details
                desc_lines = [
                    f"Databricks Genie Space with {metadata['table_count']} tables."
                ]

                if metadata['table_count'] > 0:
                    desc_lines.append(f"Tables: {', '.join(metadata['tables'][:3])}")
                    if metadata['table_count'] > 3:
                        desc_lines.append(f"...and {metadata['table_count'] - 3} more")

                if metadata['has_instructions']:
                    desc_lines.append("✓ Has custom business instructions")

                if metadata['sample_questions']:
                    desc_lines.append(f"✓ {len(metadata['sample_questions'])} sample questions available")

                updater.user_description = "\n".join(desc_lines)

                # Save the update
                console.print("  Updating entity...")
                response = self.client.asset.save(updater)

                if response.assets_updated(asset_type=CustomEntity):
                    console.print("  [green]✓ Updated successfully with full metadata[/green]")
                    success_count += 1
                else:
                    console.print("  [yellow]⚠ No update detected[/yellow]")

            except Exception as e:
                console.print(f"  [red]✗ Error: {e}[/red]")

        # Summary
        console.print("\n" + "="*50)
        console.print(f"[bold green]✅ Metadata Refresh Complete![/bold green]")
        console.print(f"  • Processed: {len(spaces)} spaces")
        console.print(f"  • Successfully updated: {success_count}")
        console.print(f"  • Total tables found: {sum(table_counts)}")

        if success_count > 0:
            console.print(f"\n[cyan]Check your Genie Spaces in Atlan UI now![/cyan]")
            console.print("The 'Gene Spaces Details' custom metadata should show:")
            console.print("  • Actual table counts (not 0)")
            console.print("  • Rich HTML table listings")
            console.print("  • Correct space and warehouse IDs")
            console.print("  • Business instruction flags")


def main():
    # Check environment
    required = ["DATABRICKS_TOKEN", "ATLAN_BASE_URL", "ATLAN_API_KEY"]
    missing = [var for var in required if not os.getenv(var)]

    if missing:
        console.print(f"[red]Missing environment variables: {', '.join(missing)}[/red]")
        return

    # Run refresh
    refresher = FullMetadataRefresh()
    refresher.refresh_all_spaces()


if __name__ == "__main__":
    main()