#!/usr/bin/env python3
"""
Test setting business metadata the proper way
"""

import os
from dotenv import load_dotenv
from pyatlan.client.atlan import AtlanClient
from pyatlan.model.assets import CustomEntity
from rich.console import Console

load_dotenv()
console = Console()

client = AtlanClient()
qn = "default/genie-spaces/1772227846/finserv-compliance-demo"

console.print("[bold]Testing business metadata (the proper way)[/bold]\n")

try:
    # Get entity
    entity = client.asset.get_by_qualified_name(
        qualified_name=qn,
        asset_type=CustomEntity
    )

    console.print(f"Entity: {entity.name}\n")

    # Try using save_merging_cm (save merging custom metadata)
    console.print("[cyan]Trying save_merging_cm method...[/cyan]")

    # Set simple business attributes
    entity.business_attributes = {
        "Gene Spaces Details": {
            "spaceid": "FROM_API_456",
            "warehouseid": "test_warehouse"
        }
    }

    # Use the special save method for custom metadata
    try:
        response = client.asset.save_merging_cm(entity)
        console.print("[green]✓ Saved with save_merging_cm[/green]")
    except Exception as e1:
        console.print(f"[yellow]save_merging_cm failed: {e1}[/yellow]")

        # Try save_replacing_cm
        console.print("\n[cyan]Trying save_replacing_cm...[/cyan]")
        try:
            response = client.asset.save_replacing_cm(entity)
            console.print("[green]✓ Saved with save_replacing_cm[/green]")
        except Exception as e2:
            console.print(f"[yellow]save_replacing_cm failed: {e2}[/yellow]")

    console.print("\n[bold cyan]CHECK THE UI NOW![/bold cyan]")
    console.print("Does spaceid show 'FROM_API_456'?")

except Exception as e:
    console.print(f"[red]Error: {e}[/red]")
    import traceback
    traceback.print_exc()