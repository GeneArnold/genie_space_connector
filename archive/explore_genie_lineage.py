#!/usr/bin/env python3
"""
Databricks Genie Spaces LINEAGE Explorer
=========================================

This script focuses on extracting lineage information from Genie Spaces,
showing which tables they use and preparing to create data lineage in Atlan.

The goal: Create a complete lineage graph showing:
Tables (sources) → Genie Space → Users/Applications (consumers)
"""

import os
import json
from typing import List, Dict, Optional, Set, Tuple, Any
import requests
from dotenv import load_dotenv
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.tree import Tree
from rich import print as rprint

# Load environment variables
load_dotenv()

# Initialize Rich console for pretty output
console = Console()


class GenieLineageExtractor:
    """Extract lineage information from Genie Spaces"""

    def __init__(self, workspace_url: str, token: str):
        """Initialize the client."""
        self.workspace_url = workspace_url.rstrip('/')
        self.token = token
        self.headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }

    def list_genie_spaces(self) -> Optional[List[Dict]]:
        """Get all Genie Spaces."""
        endpoint = f"{self.workspace_url}/api/2.0/genie/spaces"
        try:
            response = requests.get(endpoint, headers=self.headers)
            response.raise_for_status()
            return response.json().get('spaces', [])
        except requests.exceptions.RequestException as e:
            console.print(f"[red]Error: {e}[/red]")
            return None

    def get_space_with_lineage(self, space_id: str) -> Optional[Dict]:
        """Get detailed space info including tables for lineage."""
        endpoint = f"{self.workspace_url}/api/2.0/genie/spaces/{space_id}?include_serialized_space=true"
        try:
            response = requests.get(endpoint, headers=self.headers)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            console.print(f"[red]Error fetching space {space_id}: {e}[/red]")
            return None


def extract_lineage_info(space: Dict, serialized_space: Any) -> Dict:
    """
    Extract all lineage-relevant information from a Genie Space.

    Returns structured lineage data including:
    - Input tables (upstream lineage)
    - Table relationships (joins)
    - Computed fields (transformations)
    """
    # Parse if it's a string
    if isinstance(serialized_space, str):
        try:
            serialized_space = json.loads(serialized_space)
            console.print("[yellow]  ℹ Parsed serialized_space from JSON string[/yellow]")
        except json.JSONDecodeError as e:
            console.print(f"[red]  ❌ Failed to parse serialized_space: {e}[/red]")
            return {}

    lineage_data = {
        "space_info": {
            "space_id": space.get('space_id'),
            "title": space.get('title'),
            "warehouse_id": space.get('warehouse_id'),
            "qualified_name": f"genie-spaces/{space.get('space_id')}"
        },
        "upstream_tables": [],
        "table_descriptions": {},
        "joins": [],
        "transformations": [],
        "computed_fields": [],
        "lineage_graph": {}
    }

    # Extract upstream tables (SOURCE of lineage)
    if 'data_sources' in serialized_space:
        data_sources = serialized_space['data_sources']

        # Get all tables - these are the upstream sources
        if 'tables' in data_sources:
            raw_tables = data_sources['tables']

            # Handle both dict and string formats
            for table_item in raw_tables:
                if isinstance(table_item, dict):
                    # Extract table name from dict
                    table_name = table_item.get('name', '') or table_item.get('table', '') or table_item.get('table_name', '')
                    if table_name:
                        lineage_data['upstream_tables'].append(table_name)
                else:
                    # It's already a string
                    lineage_data['upstream_tables'].append(str(table_item))

            console.print(f"[green]✓ Found {len(lineage_data['upstream_tables'])} upstream tables[/green]")

            # Build lineage graph
            for table in lineage_data['upstream_tables']:
                # Each table is an input to the Genie Space
                if table not in lineage_data['lineage_graph']:
                    lineage_data['lineage_graph'][table] = {
                        "type": "TABLE",
                        "qualified_name": f"databricks/{table}",
                        "flows_to": [lineage_data['space_info']['qualified_name']]
                    }

        # Get table descriptions for context
        if 'table_descriptions' in data_sources:
            lineage_data['table_descriptions'] = data_sources['table_descriptions']
            console.print(f"[green]✓ Found descriptions for {len(lineage_data['table_descriptions'])} tables[/green]")

    # Extract join specifications (RELATIONSHIPS in lineage)
    if 'join_specifications' in serialized_space:
        for join_spec in serialized_space['join_specifications']:
            join_info = {
                "left_table": join_spec.get('left_table'),
                "right_table": join_spec.get('right_table'),
                "join_type": join_spec.get('join_type', 'INNER'),
                "condition": join_spec.get('join_condition')
            }
            lineage_data['joins'].append(join_info)

        if lineage_data['joins']:
            console.print(f"[green]✓ Found {len(lineage_data['joins'])} table relationships[/green]")

    # Extract SQL snippets (TRANSFORMATIONS in lineage)
    if 'sql_snippets' in serialized_space:
        for snippet in serialized_space['sql_snippets']:
            transformation = {
                "alias": snippet.get('alias'),
                "type": snippet.get('type'),  # filter, measure, dimension
                "expression": snippet.get('sql_expression'),
                "description": snippet.get('description')
            }

            # Categorize transformations
            if snippet.get('type') in ['measure', 'dimension']:
                lineage_data['computed_fields'].append(transformation)
            else:
                lineage_data['transformations'].append(transformation)

        if lineage_data['computed_fields']:
            console.print(f"[green]✓ Found {len(lineage_data['computed_fields'])} computed fields[/green]")
        if lineage_data['transformations']:
            console.print(f"[green]✓ Found {len(lineage_data['transformations'])} transformations[/green]")

    return lineage_data


def display_lineage_visualization(lineage_data: Dict):
    """Create a visual representation of the lineage."""

    space_title = lineage_data['space_info']['title']

    # Create lineage tree
    tree = Tree(f"[bold magenta]🎯 {space_title}[/bold magenta] (Genie Space)")

    # Add upstream tables
    if lineage_data['upstream_tables']:
        tables_branch = tree.add("[cyan]📊 Source Tables (Upstream)[/cyan]")
        for table in lineage_data['upstream_tables']:
            # Parse catalog.schema.table
            parts = table.split('.')
            if len(parts) == 3:
                catalog, schema, table_name = parts
                table_display = f"[green]{catalog}[/green].[yellow]{schema}[/yellow].[cyan]{table_name}[/cyan]"
            else:
                table_display = f"[cyan]{table}[/cyan]"

            # Add description if available
            desc = lineage_data['table_descriptions'].get(table, '')
            if desc:
                desc_preview = desc[:50] + "..." if len(desc) > 50 else desc
                table_display += f" [dim]({desc_preview})[/dim]"

            tables_branch.add(table_display)

    # Add joins/relationships
    if lineage_data['joins']:
        joins_branch = tree.add("[yellow]🔗 Table Relationships[/yellow]")
        for join in lineage_data['joins'][:3]:  # Show first 3
            join_display = f"{join['left_table']} ↔ {join['right_table']} ({join['join_type']})"
            joins_branch.add(join_display)
        if len(lineage_data['joins']) > 3:
            joins_branch.add(f"... and {len(lineage_data['joins']) - 3} more")

    # Add computed fields
    if lineage_data['computed_fields']:
        computed_branch = tree.add("[green]📐 Computed Fields[/green]")
        for field in lineage_data['computed_fields'][:5]:  # Show first 5
            field_display = f"{field['alias']} ({field['type']})"
            computed_branch.add(field_display)
        if len(lineage_data['computed_fields']) > 5:
            computed_branch.add(f"... and {len(lineage_data['computed_fields']) - 5} more")

    console.print(tree)


def create_atlan_lineage_model(lineage_data: Dict) -> Dict:
    """
    Create the Atlan asset model with lineage relationships.

    This shows how we'll create the assets and lineage in Atlan.
    """

    # The Genie Space CustomEntity
    genie_space_asset = {
        "typeName": "CustomEntity",
        "attributes": {
            "name": lineage_data['space_info']['title'],
            "qualifiedName": lineage_data['space_info']['qualified_name'],
            "assetUserDefinedType": "Genie Space",
            "description": f"AI-powered analytics space using {len(lineage_data['upstream_tables'])} tables",
            # Custom attributes for the space
            "customAttributes": {
                "spaceId": lineage_data['space_info']['space_id'],
                "warehouseId": lineage_data['space_info']['warehouse_id'],
                "tableCount": len(lineage_data['upstream_tables']),
                "joinCount": len(lineage_data['joins']),
                "computedFieldCount": len(lineage_data['computed_fields'])
            }
        }
    }

    # Lineage processes (showing data flow)
    lineage_processes = []

    for table in lineage_data['upstream_tables']:
        # Create a lineage process from table to Genie Space
        process = {
            "typeName": "Process",
            "attributes": {
                "name": f"Data flow: {table} → {lineage_data['space_info']['title']}",
                "qualifiedName": f"lineage/{table}/to/{lineage_data['space_info']['space_id']}",
                # Inputs: the source table
                "inputs": [
                    {
                        "typeName": "Table",  # Assuming tables exist in Atlan
                        "uniqueAttributes": {
                            "qualifiedName": f"databricks/{table}"
                        }
                    }
                ],
                # Outputs: the Genie Space
                "outputs": [
                    {
                        "typeName": "CustomEntity",
                        "uniqueAttributes": {
                            "qualifiedName": lineage_data['space_info']['qualified_name']
                        }
                    }
                ]
            }
        }
        lineage_processes.append(process)

    return {
        "genie_space": genie_space_asset,
        "lineage_processes": lineage_processes,
        "upstream_count": len(lineage_data['upstream_tables']),
        "total_relationships": len(lineage_processes)
    }


def main():
    """Main execution function"""

    console.print(Panel.fit(
        "[bold cyan]🔗 Genie Spaces LINEAGE Explorer[/bold cyan]\n"
        "Discovering data lineage for AI-powered analytics",
        border_style="cyan"
    ))

    # Configuration
    DATABRICKS_URL = "https://dbc-8d941db8-48cd.cloud.databricks.com"
    DATABRICKS_TOKEN = os.getenv("DATABRICKS_TOKEN")

    if not DATABRICKS_TOKEN:
        console.print("[red]Error: DATABRICKS_TOKEN not found in .env[/red]")
        return

    # Initialize client
    client = GenieLineageExtractor(DATABRICKS_URL, DATABRICKS_TOKEN)

    # Get all spaces
    spaces = client.list_genie_spaces()
    if not spaces:
        console.print("[yellow]No Genie Spaces found[/yellow]")
        return

    console.print(f"[green]Found {len(spaces)} Genie Space(s)[/green]\n")

    # Process each space for lineage
    all_lineage_data = []
    all_atlan_models = []

    for space in spaces:
        console.print(f"\n{'='*60}")
        console.print(f"[bold cyan]Analyzing: {space.get('title')}[/bold cyan]")

        # Get detailed space data
        detailed = client.get_space_with_lineage(space['space_id'])

        if detailed and 'serialized_space' in detailed:
            # Extract lineage
            lineage_data = extract_lineage_info(space, detailed['serialized_space'])

            # Display visualization
            display_lineage_visualization(lineage_data)

            # Create Atlan model
            atlan_model = create_atlan_lineage_model(lineage_data)

            console.print(f"\n[bold]Lineage Summary:[/bold]")
            console.print(f"  • Upstream tables: {len(lineage_data['upstream_tables'])}")
            console.print(f"  • Table relationships: {len(lineage_data['joins'])}")
            console.print(f"  • Computed fields: {len(lineage_data['computed_fields'])}")
            console.print(f"  • [green]Ready to create {atlan_model['total_relationships']} lineage connections in Atlan![/green]")

            all_lineage_data.append(lineage_data)
            all_atlan_models.append(atlan_model)

    # Save lineage data
    if all_lineage_data:
        with open('genie_spaces_lineage.json', 'w') as f:
            json.dump(all_lineage_data, f, indent=2)
        console.print(f"\n[green]💾 Lineage data saved to genie_spaces_lineage.json[/green]")

        with open('genie_spaces_atlan_lineage.json', 'w') as f:
            json.dump(all_atlan_models, f, indent=2)
        console.print(f"[green]💾 Atlan lineage models saved to genie_spaces_atlan_lineage.json[/green]")

    # Final summary
    console.print(f"\n{'='*60}")
    console.print(Panel.fit(
        "[bold green]🎉 Lineage Analysis Complete![/bold green]\n\n"
        f"Discovered lineage for {len(spaces)} Genie Space(s)\n\n"
        "[cyan]What we can create in Atlan:[/cyan]\n"
        "• Genie Space assets with full metadata\n"
        "• Lineage connections from source tables\n"
        "• Complete data flow visualization\n"
        "• Impact analysis capabilities\n\n"
        "[yellow]The lineage will show:[/yellow]\n"
        "📊 Source Tables → 🎯 Genie Spaces → 👥 Business Users\n\n"
        "This creates complete traceability from raw data\n"
        "through to AI-powered analytics!",
        title="Success",
        border_style="green"
    ))


if __name__ == "__main__":
    main()