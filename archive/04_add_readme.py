#!/usr/bin/env python3
"""
Add README Documentation to Genie Spaces
=========================================

This script adds rich, formatted README documentation to each Genie Space
using all the metadata we extracted from Databricks.
"""

import os
import json
from typing import Dict, List, Optional
import requests
from dotenv import load_dotenv
from rich.console import Console
from datetime import datetime

# Load environment variables
load_dotenv()

# Initialize console
console = Console()

try:
    from pyatlan.client.atlan import AtlanClient
    from pyatlan.model.assets import CustomEntity, Readme
    from pyatlan.model.fluent_search import FluentSearch
    from pyatlan.errors import AtlanError
except ImportError:
    console.print("[red]❌ pyatlan not installed. Run: pip install pyatlan[/red]")
    exit(1)


def create_genie_space_readme(space: Dict, metadata: Dict) -> str:
    """
    Create a beautiful README markdown for a Genie Space.

    This template includes all the rich metadata in a well-formatted way.
    """

    # Start with header
    readme = f"""# 🎯 {space.get('title', 'Genie Space')}

## Overview
This is a Databricks Genie Space - an AI-powered analytics workspace that enables natural language queries over enterprise data.

---

## 📊 Quick Facts

| Property | Value |
|----------|-------|
| **Space ID** | `{metadata.get('space_id', 'N/A')}` |
| **Warehouse** | `{metadata.get('warehouse_id', 'N/A')}` |
| **Tables Used** | {metadata.get('table_count', 0)} |
| **Has Business Rules** | {'✅ Yes' if metadata.get('has_instructions') else '❌ No'} |
| **Last Synced** | {datetime.now().strftime('%Y-%m-%d %H:%M')} |

---

## 🗃️ Data Sources

This Genie Space queries the following tables:

"""

    # Add tables section
    if metadata.get('tables'):
        for table in metadata['tables']:
            # Parse table name for better display
            parts = table.split('.')
            if len(parts) == 3:
                catalog, schema, table_name = parts
                readme += f"- **`{table}`**\n"
                readme += f"  - Catalog: `{catalog}`\n"
                readme += f"  - Schema: `{schema}`\n"
                readme += f"  - Table: `{table_name}`\n"

                # Add description if available
                if metadata.get('table_descriptions', {}).get(table):
                    readme += f"  - Description: {metadata['table_descriptions'][table]}\n"
                readme += "\n"
            else:
                readme += f"- `{table}`\n"
    else:
        readme += "_No tables configured_\n"

    readme += "\n---\n\n"

    # Add sample questions section
    if metadata.get('sample_questions'):
        readme += "## 💭 Sample Questions\n\n"
        readme += "Users can ask questions like:\n\n"
        for i, question in enumerate(metadata['sample_questions'][:10], 1):
            readme += f"{i}. {question}\n"
        if len(metadata['sample_questions']) > 10:
            readme += f"\n_...and {len(metadata['sample_questions']) - 10} more questions_\n"
        readme += "\n---\n\n"

    # Add business instructions section if present
    if metadata.get('instructions'):
        readme += "## 📝 Business Rules & Instructions\n\n"
        # Limit to first 500 chars for readability
        instructions = metadata['instructions']
        if len(instructions) > 500:
            instructions = instructions[:497] + "..."
        readme += f"```\n{instructions}\n```\n\n"
        readme += "---\n\n"

    # Add SQL components section
    if any([metadata.get('filters'), metadata.get('measures'), metadata.get('dimensions')]):
        readme += "## 🔧 SQL Components\n\n"

        if metadata.get('filters'):
            readme += f"### Filters ({len(metadata['filters'])})\n"
            for f in metadata['filters'][:3]:
                readme += f"- **{f.get('alias', 'unnamed')}**: `{f.get('sql_expression', 'N/A')}`\n"
            if len(metadata['filters']) > 3:
                readme += f"- _...and {len(metadata['filters']) - 3} more_\n"
            readme += "\n"

        if metadata.get('measures'):
            readme += f"### Measures ({len(metadata['measures'])})\n"
            for m in metadata['measures'][:3]:
                readme += f"- **{m.get('alias', 'unnamed')}**: `{m.get('sql_expression', 'N/A')}`\n"
            if len(metadata['measures']) > 3:
                readme += f"- _...and {len(metadata['measures']) - 3} more_\n"
            readme += "\n"

        if metadata.get('dimensions'):
            readme += f"### Dimensions ({len(metadata['dimensions'])})\n"
            for d in metadata['dimensions'][:3]:
                readme += f"- **{d.get('alias', 'unnamed')}**: `{d.get('sql_expression', 'N/A')}`\n"
            if len(metadata['dimensions']) > 3:
                readme += f"- _...and {len(metadata['dimensions']) - 3} more_\n"
            readme += "\n"

        readme += "---\n\n"

    # Add access section
    readme += f"""## 🔗 Access

[Open in Databricks](https://dbc-8d941db8-48cd.cloud.databricks.com/genie/spaces/{metadata.get('space_id', '')})

---

## 📌 Additional Information

- **Connection**: Test Genie Connection
- **Asset Type**: Genie Space (CustomEntity)
- **Synced From**: Databricks Genie API

---

_This README was auto-generated from Databricks Genie metadata_
"""

    return readme


class GenieSpaceReadmeUpdater:
    """Update Genie Spaces with README documentation"""

    def __init__(self):
        self.client = AtlanClient()
        self.databricks_url = "https://dbc-8d941db8-48cd.cloud.databricks.com"
        self.databricks_token = os.getenv("DATABRICKS_TOKEN")
        self.databricks_headers = {
            "Authorization": f"Bearer {self.databricks_token}",
            "Content-Type": "application/json"
        }

    def find_genie_spaces(self) -> List[CustomEntity]:
        """Find all Genie Space assets in Atlan"""

        console.print("\n[bold]Searching for Genie Spaces in Atlan...[/bold]")

        try:
            # Search for CustomEntity assets with type "Genie Space"
            from pyatlan.model.fluent_search import FluentSearch, CompoundQuery
            from pyatlan.model.search import IndexSearchRequest, Term

            # Build search request
            request = (
                IndexSearchRequest()
                .where(Term.with_type_name("CustomEntity"))
                .page_size(50)
                .include_on_results(["name", "qualifiedName", "assetUserDefinedType"])
            )

            response = self.client.asset.search(request)

            # Filter for Genie Spaces
            genie_spaces = []
            for asset in response.current_page():
                if hasattr(asset, 'asset_user_defined_type') and asset.asset_user_defined_type == "Genie Space":
                    genie_spaces.append(asset)

            console.print(f"[green]✓ Found {len(genie_spaces)} Genie Space(s)[/green]")
            return genie_spaces

        except Exception as e:
            console.print(f"[red]Error searching for Genie Spaces: {e}[/red]")
            return []

    def fetch_space_details(self, space_name: str) -> Optional[Dict]:
        """Fetch detailed metadata from Databricks for a space"""

        # First get list of all spaces
        endpoint = f"{self.databricks_url}/api/2.0/genie/spaces"

        try:
            response = requests.get(endpoint, headers=self.databricks_headers)
            response.raise_for_status()
            spaces = response.json().get('spaces', [])

            # Find matching space
            for space in spaces:
                if space.get('title') == space_name:
                    # Get detailed info
                    detail_endpoint = f"{self.databricks_url}/api/2.0/genie/spaces/{space['space_id']}?include_serialized_space=true"
                    detail_response = requests.get(detail_endpoint, headers=self.databricks_headers)
                    detail_response.raise_for_status()
                    return space, detail_response.json()

            return None, None

        except Exception as e:
            console.print(f"[yellow]Could not fetch details for {space_name}: {e}[/yellow]")
            return None, None

    def extract_metadata(self, space: Dict, detailed: Dict) -> Dict:
        """Extract metadata from Databricks response"""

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

            # Extract data
            if 'data_sources' in serialized:
                ds = serialized['data_sources']

                # Tables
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

                # Table descriptions
                if 'table_descriptions' in ds:
                    metadata['table_descriptions'] = ds['table_descriptions']

            # Instructions
            if 'text_instructions' in serialized:
                metadata['instructions'] = serialized['text_instructions']
                metadata['has_instructions'] = bool(serialized['text_instructions'])

            # Sample questions
            if 'sample_questions' in serialized:
                metadata['sample_questions'] = serialized['sample_questions']

            # SQL snippets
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

    def update_readme(self, asset: CustomEntity, readme_content: str) -> bool:
        """Update the README for a CustomEntity asset"""

        try:
            # Create an updater for the asset
            updater = asset.trim_to_required()

            # Set the readme attribute
            updater.readme = readme_content

            # Save the update
            response = self.client.asset.save(updater)

            if response.assets_updated(asset_type=CustomEntity):
                return True

            return False

        except Exception as e:
            console.print(f"[red]Error updating README: {e}[/red]")
            return False

    def run(self):
        """Main execution"""

        console.print("[bold cyan]🚀 Adding READMEs to Genie Spaces[/bold cyan]\n")

        # Find all Genie Spaces
        genie_spaces = self.find_genie_spaces()

        if not genie_spaces:
            console.print("[yellow]No Genie Spaces found in Atlan[/yellow]")
            return

        # Process each space
        success_count = 0

        for genie_asset in genie_spaces:
            console.print(f"\n[cyan]Processing: {genie_asset.name}[/cyan]")

            # Fetch metadata from Databricks
            space, detailed = self.fetch_space_details(genie_asset.name)

            if not space:
                console.print(f"  [yellow]⚠ Could not find in Databricks[/yellow]")
                continue

            # Extract metadata
            metadata = self.extract_metadata(space, detailed)

            # Create README
            readme = create_genie_space_readme(space, metadata)

            # Update asset
            if self.update_readme(genie_asset, readme):
                console.print(f"  [green]✓ README added successfully[/green]")
                success_count += 1
            else:
                console.print(f"  [red]✗ Failed to add README[/red]")

        # Summary
        console.print(f"\n[bold green]✅ Complete![/bold green]")
        console.print(f"  Added READMEs to {success_count}/{len(genie_spaces)} Genie Spaces")
        console.print(f"\n[cyan]Check them out in Atlan![/cyan]")


def main():
    """Main execution"""

    # Check environment
    if not os.getenv("DATABRICKS_TOKEN") or not os.getenv("ATLAN_API_KEY"):
        console.print("[red]Missing environment variables![/red]")
        return

    # Run updater
    updater = GenieSpaceReadmeUpdater()
    updater.run()


if __name__ == "__main__":
    main()