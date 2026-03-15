#!/usr/bin/env python3
"""
Debug what we're getting from Databricks detailed API
"""

import os
import json
import requests
from dotenv import load_dotenv
from rich.console import Console

# Load environment variables
load_dotenv()

# Initialize console
console = Console()

databricks_url = "https://dbc-8d941db8-48cd.cloud.databricks.com"
databricks_token = os.getenv("DATABRICKS_TOKEN")
databricks_headers = {
    "Authorization": f"Bearer {databricks_token}",
    "Content-Type": "application/json"
}

# Get all spaces first
endpoint = f"{databricks_url}/api/2.0/genie/spaces"
response = requests.get(endpoint, headers=databricks_headers)
spaces = response.json().get('spaces', [])

console.print(f"[bold]Found {len(spaces)} spaces[/bold]\n")

# Check the first space in detail
if spaces:
    first_space = spaces[0]
    console.print(f"[cyan]Checking first space: {first_space.get('title')}[/cyan]")
    console.print(f"Space ID: {first_space.get('space_id')}\n")

    # Get detailed info
    space_id = first_space['space_id']
    detail_endpoint = f"{databricks_url}/api/2.0/genie/spaces/{space_id}?include_serialized_space=true"

    console.print(f"[bold]Fetching detailed data...[/bold]")
    detail_response = requests.get(detail_endpoint, headers=databricks_headers)
    detail_response.raise_for_status()

    detailed = detail_response.json()

    # Check what keys we have
    console.print(f"Top-level keys: {detailed.keys()}\n")

    # Check serialized_space
    if 'serialized_space' in detailed:
        serialized = detailed['serialized_space']

        # Check if it's a string
        if isinstance(serialized, str):
            console.print("[yellow]serialized_space is a string, parsing...[/yellow]")
            try:
                serialized = json.loads(serialized)
                console.print("[green]Successfully parsed JSON[/green]\n")
            except Exception as e:
                console.print(f"[red]Failed to parse: {e}[/red]")
                console.print(f"First 500 chars: {serialized[:500]}")
                exit(1)

        console.print(f"[bold]Keys in serialized_space:[/bold]")
        for key in serialized.keys():
            console.print(f"  - {key}")

        # Check data_sources
        if 'data_sources' in serialized:
            console.print(f"\n[bold]data_sources content:[/bold]")
            ds = serialized['data_sources']

            if isinstance(ds, dict):
                console.print(f"  Type: dict")
                console.print(f"  Keys: {ds.keys()}")

                # Check tables
                if 'tables' in ds:
                    tables = ds['tables']
                    console.print(f"\n[bold]Tables:[/bold]")
                    console.print(f"  Type: {type(tables)}")
                    console.print(f"  Count: {len(tables) if hasattr(tables, '__len__') else 'N/A'}")

                    if tables:
                        console.print(f"  First item type: {type(tables[0])}")
                        console.print(f"  First item: {tables[0]}")
                else:
                    console.print("  [yellow]No 'tables' key found[/yellow]")

                # Check table_descriptions
                if 'table_descriptions' in ds:
                    console.print(f"\n[bold]Table descriptions:[/bold]")
                    td = ds['table_descriptions']
                    console.print(f"  Type: {type(td)}")
                    if isinstance(td, dict):
                        console.print(f"  Keys: {list(td.keys())[:3]}...")
            else:
                console.print(f"  Type: {type(ds)}")
                console.print(f"  Value: {ds}")

        # Check for sample questions
        if 'sample_questions' in serialized:
            sq = serialized['sample_questions']
            console.print(f"\n[bold]Sample questions:[/bold]")
            console.print(f"  Count: {len(sq) if sq else 0}")
            if sq:
                console.print(f"  First: {sq[0]}")

        # Check for instructions
        if 'text_instructions' in serialized:
            ti = serialized['text_instructions']
            console.print(f"\n[bold]Text instructions:[/bold]")
            console.print(f"  Length: {len(ti) if ti else 0}")
            if ti:
                console.print(f"  First 100 chars: {ti[:100]}...")

    # Save full response for inspection
    with open('debug_response.json', 'w') as f:
        json.dump(detailed, f, indent=2)
    console.print(f"\n[green]Full response saved to debug_response.json[/green]")