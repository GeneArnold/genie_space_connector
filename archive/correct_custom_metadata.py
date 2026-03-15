#!/usr/bin/env python3
"""
CORRECT way to set custom metadata based on Atlan documentation
"""

import os
from dotenv import load_dotenv
from pyatlan.client.atlan import AtlanClient
from pyatlan.model.assets import CustomEntity
from pyatlan.model.custom_metadata import CustomMetadataDict
from rich.console import Console

load_dotenv()
console = Console()

client = AtlanClient()

# Test with FinServ
qn = "default/genie-spaces/1772227846/finserv-compliance-demo"

console.print("[bold]Using CORRECT custom metadata approach from Atlan docs[/bold]\n")

try:
    # Get entity
    entity = client.asset.get_by_qualified_name(
        qualified_name=qn,
        asset_type=CustomEntity
    )
    console.print(f"Found: {entity.name}\n")

    # CREATE CustomMetadataDict - USE HUMAN-READABLE NAME!
    console.print("[cyan]Creating CustomMetadataDict with human-readable name...[/cyan]")
    cm_dict = CustomMetadataDict(name="Gene Spaces Details")  # WITH SPACES!

    # SET VALUES DIRECTLY ON THE OBJECT (like a dict)
    console.print("[cyan]Setting values on CustomMetadataDict...[/cyan]")
    cm_dict["spaceid"] = "01f0f23ea57f1254b88479b429e6d774"
    cm_dict["warehouseid"] = "2b6f29859d604d29"
    cm_dict["tableCount"] = 4  # Integer, not string!
    cm_dict["tables"] = "<p>Test HTML content</p>"  # HTML string
    cm_dict["hasInstructions"] = False  # Boolean, not string!

    console.print(f"  Set spaceid: {cm_dict['spaceid']}")
    console.print(f"  Set warehouseid: {cm_dict['warehouseid']}")
    console.print(f"  Set tableCount: {cm_dict['tableCount']}")
    console.print(f"  Set hasInstructions: {cm_dict['hasInstructions']}")

    # SET ON ENTITY WITH CLIENT
    console.print("\n[cyan]Setting custom metadata on entity...[/cyan]")
    entity.set_custom_metadata(client=client, custom_metadata=cm_dict)

    # SAVE
    console.print("\n[cyan]Saving entity...[/cyan]")
    response = client.asset.save(entity)

    if response.assets_updated(asset_type=CustomEntity):
        console.print("[bold green]✅ SUCCESS! Entity updated[/bold green]")
        console.print("\n[bold cyan]CHECK THE ATLAN UI NOW![/bold cyan]")
        console.print("The 'Gene Spaces Details' fields should be populated!")
    else:
        console.print("[yellow]No update detected[/yellow]")

except Exception as e:
    console.print(f"[red]Error: {e}[/red]")
    import traceback
    traceback.print_exc()