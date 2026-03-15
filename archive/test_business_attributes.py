#!/usr/bin/env python3
"""
Test setting custom metadata via business_attributes instead of custom_attributes
"""

import os
import json
from dotenv import load_dotenv
from pyatlan.client.atlan import AtlanClient
from pyatlan.model.assets import CustomEntity
from rich.console import Console

load_dotenv()
console = Console()

client = AtlanClient()

# Test with FinServ
qn = "default/genie-spaces/1772227846/finserv-compliance-demo"

console.print("[bold]Testing business_attributes for custom metadata[/bold]\n")

try:
    # Get the entity
    entity = client.asset.get_by_qualified_name(
        qualified_name=qn,
        asset_type=CustomEntity
    )

    console.print(f"Found: {entity.name}")

    # Check current business_attributes
    console.print(f"\nCurrent business_attributes: {entity.business_attributes}")
    console.print(f"Current custom_attributes: {list(entity.custom_attributes.keys()) if entity.custom_attributes else None}\n")

    # Create updater
    updater = entity.trim_to_required()

    # Try setting via business_attributes
    console.print("[cyan]Setting metadata via business_attributes[/cyan]")

    # Try format 1: Direct values
    updater.business_attributes = {
        "GeneSpacesDetails": {
            "spaceid": "01f0f23ea57f1254b88479b429e6d774",
            "warehouseid": "2b6f29859d604d29",
            "tableCount": 4,
            "tables": "Test table HTML",
            "hasInstructions": False
        }
    }

    try:
        response = client.asset.save(updater)
        console.print("[green]✓ Saved with business_attributes[/green]")
    except Exception as e:
        console.print(f"[yellow]Failed with dict: {e}[/yellow]")

        # Try format 2: JSON string (like custom_attributes)
        console.print("\n[cyan]Trying JSON string format[/cyan]")
        updater2 = entity.trim_to_required()

        updater2.business_attributes = {
            "GeneSpacesDetails": json.dumps({
                "spaceid": "01f0f23ea57f1254b88479b429e6d774",
                "warehouseid": "2b6f29859d604d29",
                "tableCount": "4",  # As string
                "tables": "Test table HTML",
                "hasInstructions": "false"  # As string
            })
        }

        try:
            response = client.asset.save(updater2)
            console.print("[green]✓ Saved with JSON string in business_attributes[/green]")
        except Exception as e2:
            console.print(f"[yellow]Failed with JSON string: {e2}[/yellow]")

    # Check what got saved
    console.print("\n[bold]Fetching entity again...[/bold]")
    updated = client.asset.get_by_qualified_name(
        qualified_name=qn,
        asset_type=CustomEntity
    )

    console.print(f"Updated business_attributes: {updated.business_attributes}")
    console.print(f"Updated custom_attributes: {list(updated.custom_attributes.keys()) if updated.custom_attributes else None}")

except Exception as e:
    console.print(f"[red]Error: {e}[/red]")
    import traceback
    traceback.print_exc()