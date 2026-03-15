#!/usr/bin/env python3
"""
Final approach - create CustomMetadataDict properly
"""

import os
from dotenv import load_dotenv
from pyatlan.client.atlan import AtlanClient
from pyatlan.model.assets import CustomEntity
from pyatlan.model.custom_metadata import CustomMetadataDict
from rich.console import Console
import inspect

load_dotenv()
console = Console()

client = AtlanClient()
qn = "default/genie-spaces/1772227846/finserv-compliance-demo"

console.print("[bold]Final test - Using CustomMetadataDict[/bold]\n")

# Check CustomMetadataDict constructor
console.print("CustomMetadataDict constructor:")
sig = inspect.signature(CustomMetadataDict.__init__)
console.print(f"  {sig}\n")

try:
    # Get entity
    entity = client.asset.get_by_qualified_name(
        qualified_name=qn,
        asset_type=CustomEntity
    )
    console.print(f"Found: {entity.name}\n")

    # Create a CustomMetadataDict object
    console.print("[cyan]Creating CustomMetadataDict...[/cyan]")

    # Try different initialization approaches
    # Approach 1: With name and attributes
    try:
        cm_dict = CustomMetadataDict(
            name="GeneSpacesDetails",
            attributes={
                "spaceid": "01f0f23ea57f1254b88479b429e6d774",
                "warehouseid": "2b6f29859d604d29",
                "tableCount": 4,
                "tables": "Test HTML",
                "hasInstructions": False
            }
        )
        console.print("[green]✓ Created CustomMetadataDict with name and attributes[/green]")

        # Set it on the entity
        entity.set_custom_metadata(cm_dict)
        console.print("[green]✓ Set custom metadata on entity[/green]")

        # Save
        response = client.asset.save(entity)
        console.print("[green]✓ Saved entity[/green]")

        console.print("\n[bold green]SUCCESS! Check the Atlan UI now![/bold green]")

    except Exception as e1:
        console.print(f"[yellow]Approach 1 failed: {e1}[/yellow]")

        # Approach 2: Check existing structure
        console.print("\n[cyan]Checking existing custom metadata structure...[/cyan]")

        # Get a fresh entity
        entity2 = client.asset.get_by_qualified_name(
            qualified_name=qn,
            asset_type=CustomEntity
        )

        # Check if it has custom_metadata
        if hasattr(entity2, 'custom_metadata'):
            cm = entity2.custom_metadata
            console.print(f"Entity has custom_metadata: {type(cm)}")

            if cm:
                # Check what's in it
                console.print(f"  Current value: {cm}")

except Exception as e:
    console.print(f"[red]Error: {e}[/red]")
    import traceback
    traceback.print_exc()