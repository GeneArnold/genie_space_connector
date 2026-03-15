#!/usr/bin/env python3
"""
Test that we're now extracting tables correctly
"""

import os
import json
import requests
from dotenv import load_dotenv
from rich.console import Console

load_dotenv()
console = Console()

databricks_url = "https://dbc-8d941db8-48cd.cloud.databricks.com"
databricks_token = os.getenv("DATABRICKS_TOKEN")
databricks_headers = {
    "Authorization": f"Bearer {databricks_token}",
    "Content-Type": "application/json"
}

# Get spaces
endpoint = f"{databricks_url}/api/2.0/genie/spaces"
response = requests.get(endpoint, headers=databricks_headers)
spaces = response.json().get('spaces', [])

console.print(f"[bold]Checking table extraction for all {len(spaces)} spaces:[/bold]\n")

for space in spaces:
    space_name = space.get('title')
    space_id = space.get('space_id')

    # Get detailed info
    detail_endpoint = f"{databricks_url}/api/2.0/genie/spaces/{space_id}?include_serialized_space=true"
    detail_response = requests.get(detail_endpoint, headers=databricks_headers)
    detailed = detail_response.json()

    # Extract tables with the FIX
    tables = []
    if 'serialized_space' in detailed:
        serialized = detailed['serialized_space']
        if isinstance(serialized, str):
            serialized = json.loads(serialized)

        if 'data_sources' in serialized and 'tables' in serialized['data_sources']:
            for table_item in serialized['data_sources']['tables']:
                if isinstance(table_item, dict):
                    # FIXED: Using 'identifier' key
                    table_name = table_item.get('identifier')
                    if table_name:
                        tables.append(table_name)

    console.print(f"[cyan]{space_name}[/cyan]")
    console.print(f"  Tables found: [green]{len(tables)}[/green]")
    if tables:
        for i, table in enumerate(tables[:3], 1):
            console.print(f"    {i}. {table}")
        if len(tables) > 3:
            console.print(f"    ... and {len(tables) - 3} more")
    console.print()