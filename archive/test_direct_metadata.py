#!/usr/bin/env python3
"""
Try setting custom metadata directly without JSON encoding
"""

import os
from dotenv import load_dotenv
from pyatlan.client.atlan import AtlanClient
from pyatlan.model.assets import CustomEntity
from rich.console import Console

load_dotenv()
console = Console()

client = AtlanClient()

# Test with FinServ since that's what you have open
qn = "default/genie-spaces/1772227846/finserv-compliance-demo"

console.print("[bold]Testing direct metadata update[/bold]\n")

try:
    # Get the entity
    entity = client.asset.get_by_qualified_name(
        qualified_name=qn,
        asset_type=CustomEntity
    )

    console.print(f"Found: {entity.name}")
    console.print(f"GUID: {entity.guid}\n")

    # Try different approaches

    # Approach 1: Direct dictionary (no JSON)
    console.print("[cyan]Approach 1: Direct dictionary[/cyan]")
    updater = entity.trim_to_required()

    updater.custom_attributes = {
        "GeneSpacesDetails": {
            "spaceid": "01f0f23ea57f1254b88479b429e6d774",
            "warehouseid": "2b6f29859d604d29",
            "tableCount": 4,  # Try as integer
            "tables": "Table list here",  # Simple string for now
            "hasInstructions": False  # Boolean
        }
    }

    try:
        response = client.asset.save(updater)
        console.print("[green]✓ Saved with direct dictionary[/green]")
    except Exception as e:
        console.print(f"[yellow]Failed: {e}[/yellow]")

        # Approach 2: Try with underscores instead of camelCase
        console.print("\n[cyan]Approach 2: Underscore field names[/cyan]")
        updater2 = entity.trim_to_required()

        updater2.custom_attributes = {
            "GeneSpacesDetails": {
                "space_id": "01f0f23ea57f1254b88479b429e6d774",
                "warehouse_id": "2b6f29859d604d29",
                "table_count": 4,
                "tables": "Table list",
                "has_instructions": False
            }
        }

        try:
            response = client.asset.save(updater2)
            console.print("[green]✓ Saved with underscores[/green]")
        except Exception as e2:
            console.print(f"[yellow]Failed: {e2}[/yellow]")

            # Approach 3: Set individual fields
            console.print("\n[cyan]Approach 3: Individual custom metadata fields[/cyan]")
            updater3 = entity.trim_to_required()

            # Maybe the structure is different - try setting just one field
            updater3.custom_attributes = {
                "GeneSpacesDetails.spaceid": "01f0f23ea57f1254b88479b429e6d774"
            }

            try:
                response = client.asset.save(updater3)
                console.print("[green]✓ Saved with dot notation[/green]")
            except Exception as e3:
                console.print(f"[yellow]Failed: {e3}[/yellow]")

    # Check what actually got saved
    console.print("\n[bold]Fetching entity again to check...[/bold]")
    updated = client.asset.get_by_qualified_name(
        qualified_name=qn,
        asset_type=CustomEntity
    )

    if hasattr(updated, 'custom_attributes') and updated.custom_attributes:
        console.print(f"Custom attributes: {updated.custom_attributes}")
    else:
        console.print("[red]No custom attributes found[/red]")

except Exception as e:
    console.print(f"[red]Error: {e}[/red]")
    import traceback
    traceback.print_exc()