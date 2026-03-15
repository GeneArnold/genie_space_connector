#!/usr/bin/env python3
"""
Test using the set_custom_metadata method directly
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

console.print("[bold]Testing set_custom_metadata method[/bold]\n")

try:
    # Get the entity
    entity = client.asset.get_by_qualified_name(
        qualified_name=qn,
        asset_type=CustomEntity
    )

    console.print(f"Found: {entity.name}")

    # Use the set_custom_metadata method
    console.print("\n[cyan]Using set_custom_metadata method[/cyan]")

    # Check what parameters it expects
    import inspect
    sig = inspect.signature(entity.set_custom_metadata)
    console.print(f"Method signature: {sig}")

    # Try calling it with our metadata - it expects a dict of custom metadata sets
    entity.set_custom_metadata({
        "GeneSpacesDetails": {
            "spaceid": "01f0f23ea57f1254b88479b429e6d774",
            "warehouseid": "2b6f29859d604d29",
            "tableCount": 4,
            "tables": "Simple test",
            "hasInstructions": False
        }
    })

    console.print("[green]✓ Called set_custom_metadata[/green]")

    # Save the entity
    console.print("\nSaving entity...")
    response = client.asset.save(entity)

    if response.assets_updated(asset_type=CustomEntity):
        console.print("[green]✓ Entity saved[/green]")
    else:
        console.print("[yellow]No update detected[/yellow]")

    # Verify
    console.print("\n[bold]Verifying...[/bold]")
    updated = client.asset.get_by_qualified_name(
        qualified_name=qn,
        asset_type=CustomEntity
    )

    if hasattr(updated, 'business_attributes'):
        console.print(f"business_attributes: {updated.business_attributes}")
    if hasattr(updated, 'custom_attributes'):
        console.print(f"custom_attributes: {list(updated.custom_attributes.keys()) if updated.custom_attributes else None}")

    console.print("\n[cyan]Check the Atlan UI now to see if the fields are populated![/cyan]")

except Exception as e:
    console.print(f"[red]Error: {e}[/red]")
    import traceback
    traceback.print_exc()