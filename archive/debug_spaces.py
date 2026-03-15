#!/usr/bin/env python3
"""
Debug script to check what we're getting from Databricks API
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

# Fetch spaces
endpoint = f"{databricks_url}/api/2.0/genie/spaces"

console.print("[bold]Fetching Genie Spaces from Databricks...[/bold]")

response = requests.get(endpoint, headers=databricks_headers)
response.raise_for_status()

data = response.json()
console.print(f"\n[cyan]Response type: {type(data)}[/cyan]")
console.print(f"[cyan]Response keys: {data.keys() if isinstance(data, dict) else 'N/A'}[/cyan]\n")

spaces = data.get('spaces', [])
console.print(f"[green]Found {len(spaces)} spaces[/green]\n")

for i, space in enumerate(spaces[:2]):  # Just check first 2
    console.print(f"[yellow]Space {i+1}:[/yellow]")
    console.print(f"  Type: {type(space)}")

    if isinstance(space, dict):
        console.print(f"  Keys: {space.keys()}")
        console.print(f"  Title: {space.get('title', 'NO TITLE')}")
        console.print(f"  Space ID: {space.get('space_id', 'NO ID')}")
    else:
        console.print(f"  Value: {space}")
    console.print()