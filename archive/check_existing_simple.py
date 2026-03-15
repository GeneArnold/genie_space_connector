#!/usr/bin/env python3
"""
Check existing CustomEntity assets - simple approach
"""

import os
from dotenv import load_dotenv
from pyatlan.client.atlan import AtlanClient
from pyatlan.model.assets import CustomEntity
from rich.console import Console

# Load environment variables
load_dotenv()

# Initialize console
console = Console()

# Initialize client
client = AtlanClient()

console.print("[bold]Fetching a specific CustomEntity asset...[/bold]\n")

try:
    # Try to get a specific CustomEntity by qualified name
    # We know "Test Metadata Entity" was created
    test_qn = "default/genie-spaces/1772227846/test-metadata-entity"

    # Try different approaches
    console.print(f"[cyan]Trying to fetch by qualified name: {test_qn}[/cyan]")

    # Try with get_by_qualified_name
    try:
        asset = client.asset.get_by_qualified_name(
            qualified_name=test_qn,
            asset_type=CustomEntity
        )
        if asset:
            console.print(f"[green]Found asset![/green]")
            console.print(f"  Name: {asset.name}")
            console.print(f"  QN: {asset.qualified_name}")
            console.print(f"  Connection QN: {asset.connection_qualified_name}")
    except Exception as e:
        console.print(f"[yellow]Not found with that QN: {e}[/yellow]")

    # Try searching without the search builder
    console.print("\n[cyan]Trying basic asset search...[/cyan]")
    from pyatlan.model.search import IndexSearchRequest

    # Create a basic request with just the DSL
    request = IndexSearchRequest(
        dsl={
            "query": {
                "bool": {
                    "filter": [
                        {"term": {"__typeName.keyword": "CustomEntity"}}
                    ]
                }
            },
            "size": 10
        },
        attributes=["name", "qualifiedName", "connectionQualifiedName", "assetUserDefinedType"]
    )

    response = client.asset.search(request)

    console.print(f"[green]Found {response.count} CustomEntity assets[/green]\n")

    for asset in response.current_page():
        console.print(f"Name: {asset.name}")
        console.print(f"  QN: {asset.qualified_name}")
        if hasattr(asset, 'connection_qualified_name'):
            console.print(f"  Connection QN: {asset.connection_qualified_name}")
        if hasattr(asset, 'asset_user_defined_type'):
            console.print(f"  Type: {asset.asset_user_defined_type}")
        console.print()

except Exception as e:
    console.print(f"[red]Error: {e}[/red]")
    import traceback
    traceback.print_exc()