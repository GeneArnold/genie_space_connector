#!/usr/bin/env python3
"""
Check existing CustomEntity assets to see their qualified names
"""

import os
from dotenv import load_dotenv
from pyatlan.client.atlan import AtlanClient
from pyatlan.model.fluent_search import FluentSearch
from pyatlan.model.search import IndexSearchRequest, Term
from rich.console import Console

# Load environment variables
load_dotenv()

# Initialize console
console = Console()

# Initialize client
client = AtlanClient()

console.print("[bold]Searching for existing CustomEntity assets...[/bold]\n")

try:
    # Simple search for CustomEntity assets
    from pyatlan.model.assets import CustomEntity

    search = (
        FluentSearch()
        .where(FluentSearch.asset_type(CustomEntity))
        .page_size(10)
        .include_on_results(["name", "qualifiedName", "connectionQualifiedName", "assetUserDefinedType"])
    )

    response = client.asset.search(search)

    if response.count > 0:
        console.print(f"[green]Found {response.count} CustomEntity assets:[/green]\n")
        for asset in response.current_page():
            console.print(f"Name: {asset.name}")
            console.print(f"  Qualified Name: {asset.qualified_name}")
            if hasattr(asset, 'connection_qualified_name'):
                console.print(f"  Connection QN: {asset.connection_qualified_name}")
            if hasattr(asset, 'asset_user_defined_type'):
                console.print(f"  Type: {asset.asset_user_defined_type}")
            console.print()
    else:
        console.print("[yellow]No CustomEntity assets found[/yellow]")

except Exception as e:
    console.print(f"[red]Error: {e}[/red]")