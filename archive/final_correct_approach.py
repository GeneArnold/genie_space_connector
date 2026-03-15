#!/usr/bin/env python3
"""
Final attempt using the CORRECT approach based on all discoveries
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

console.print("[bold]Final approach - Setting custom metadata properly[/bold]\n")

try:
    # Get entity
    entity = client.asset.get_by_qualified_name(
        qualified_name=qn,
        asset_type=CustomEntity
    )
    console.print(f"Found: {entity.name}\n")

    # The key insight: business_attributes needs the EXACT structure
    # that matches what the UI expects
    console.print("[cyan]Setting business_attributes with exact structure...[/cyan]")

    # Create a clean entity for update
    updater = entity.trim_to_required()

    # Set business attributes - the key is using the display name!
    updater.business_attributes = {
        "Gene Spaces Details": {  # Display name with spaces
            "spaceid": "FINAL_TEST_999",
            "warehouseid": "warehouse_final",
            "tableCount": 5,
            "tables": "<p>This is a test from API</p>",
            "hasInstructions": True
        }
    }

    console.print("Business attributes structure:")
    console.print(f"  Key: 'Gene Spaces Details'")
    console.print(f"  spaceid: FINAL_TEST_999")
    console.print(f"  warehouseid: warehouse_final")
    console.print(f"  tableCount: 5")
    console.print(f"  hasInstructions: True")

    # Use the save_replacing_cm method to completely replace custom metadata
    console.print("\n[cyan]Using save_replacing_cm to save...[/cyan]")
    response = client.asset.save_replacing_cm(updater)

    if response and response.mutated_entities:
        console.print("[green]✓ Entity updated successfully[/green]")
        console.print(f"  Mutated entities: {response.mutated_entities}")
    else:
        console.print("[yellow]Response received but no confirmation of mutation[/yellow]")

    console.print("\n[bold cyan]CHECK THE UI NOW![/bold cyan]")
    console.print("Does spaceid show 'FINAL_TEST_999'?")
    console.print("If not, the UI uses a completely different system.")

    # Also verify what got saved
    console.print("\n[cyan]Verifying what was saved via API...[/cyan]")
    verified = client.asset.get_by_qualified_name(
        qualified_name=qn,
        asset_type=CustomEntity
    )

    if verified.business_attributes:
        console.print(f"business_attributes saved: {verified.business_attributes}")
    else:
        console.print("No business_attributes found")

    if verified.custom_attributes:
        console.print(f"custom_attributes: {list(verified.custom_attributes.keys())}")

except Exception as e:
    console.print(f"[red]Error: {e}[/red]")
    import traceback
    traceback.print_exc()

console.print("\n" + "="*60)
console.print("[yellow]IMPORTANT:[/yellow]")
console.print("If the UI still shows '1234' and not 'FINAL_TEST_999', then:")
console.print("1. The UI custom metadata is completely separate from API")
console.print("2. This is likely a limitation/bug in Atlan")
console.print("3. You may need to contact Atlan support")
console.print("\nWorkaround: Use the description field for visible metadata")