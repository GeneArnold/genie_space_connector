#!/usr/bin/env python3
"""
Update Genie Spaces custom metadata using the CORRECT hashed attribute names
"""

import os
import json
from dotenv import load_dotenv
from pyatlan.client.atlan import AtlanClient
from pyatlan.model.assets import CustomEntity
from rich.console import Console

load_dotenv()
console = Console()

# Load the hashed names mapping
with open('hashed_names_mapping.json', 'r') as f:
    mapping_data = json.load(f)

# The internal name of the business metadata
BM_NAME = mapping_data['business_metadata_name']  # nTLJOfek3qpCsHpuEtucDI

# The hashed attribute names
ATTR_SPACEID = mapping_data['attribute_mapping']['spaceId']  # KX63mpjT0Zo8ZuIeXSgOMK
ATTR_WAREHOUSEID = mapping_data['attribute_mapping']['warehouseId']  # c38PoVlGTlAOfsGJIt63wd
ATTR_TABLECOUNT = mapping_data['attribute_mapping']['tableCount']  # ZEzMwGWo1VDJ7ecUvyZwcN
ATTR_TABLES = mapping_data['attribute_mapping']['tables']  # Ha3TtFxyPaqNpD6m27ylLJ
ATTR_HASINSTRUCTIONS = mapping_data['attribute_mapping']['hasInstructions']  # dV10Fsqy7yslHyHdzgJnQF

client = AtlanClient()

# Test with FinServ entity first
qn = "default/genie-spaces/1772227846/finserv-compliance-demo"

console.print("[bold]Updating custom metadata with HASHED attribute names[/bold]\n")
console.print(f"Business Metadata Name: {BM_NAME}")
console.print(f"Testing on: FinServ Compliance Demo\n")

try:
    # Get the entity
    entity = client.asset.get_by_qualified_name(
        qualified_name=qn,
        asset_type=CustomEntity
    )
    console.print(f"✓ Found entity: {entity.name}\n")

    # Create updater from entity
    updater = entity.trim_to_required()

    # Set business_attributes using the INTERNAL business metadata name
    # and HASHED attribute names
    updater.business_attributes = {
        BM_NAME: {  # Use the internal name, not display name!
            ATTR_SPACEID: "HASHED_TEST_2024",
            ATTR_WAREHOUSEID: "warehouse_hashed",
            ATTR_TABLECOUNT: 10,
            ATTR_TABLES: "<p>Testing with <b>hashed names</b></p>",
            ATTR_HASINSTRUCTIONS: True
        }
    }

    console.print("[cyan]Setting business_attributes with:[/cyan]")
    console.print(f"  Business Metadata: '{BM_NAME}'")
    console.print(f"  {ATTR_SPACEID} = 'HASHED_TEST_2024'")
    console.print(f"  {ATTR_WAREHOUSEID} = 'warehouse_hashed'")
    console.print(f"  {ATTR_TABLECOUNT} = 10")
    console.print(f"  {ATTR_TABLES} = '<p>Testing with <b>hashed names</b></p>'")
    console.print(f"  {ATTR_HASINSTRUCTIONS} = True\n")

    # Save using the save_replacing_cm method
    console.print("[cyan]Saving with save_replacing_cm...[/cyan]")
    response = client.asset.save_replacing_cm(updater)

    if response and response.mutated_entities:
        console.print("[green]✓ Entity updated successfully![/green]")
        console.print(f"  Mutated entities: {response.mutated_entities}\n")

        # Verify what was saved
        console.print("[cyan]Verifying saved data...[/cyan]")
        verified = client.asset.get_by_qualified_name(
            qualified_name=qn,
            asset_type=CustomEntity
        )

        if verified.business_attributes:
            console.print("[green]✓ business_attributes found:[/green]")
            # Pretty print the business attributes
            ba = verified.business_attributes
            for bm_key, attrs in ba.items():
                console.print(f"  {bm_key}:")
                for attr_key, attr_val in attrs.items():
                    console.print(f"    {attr_key}: {attr_val}")
        else:
            console.print("[yellow]No business_attributes returned[/yellow]")

        console.print("\n" + "="*60)
        console.print("[bold cyan]CHECK THE UI NOW![/bold cyan]")
        console.print("The spaceId field should show: 'HASHED_TEST_2024'")
        console.print("If it works, we've solved it!")
    else:
        console.print("[yellow]Response received but no mutation confirmation[/yellow]")

except Exception as e:
    console.print(f"[red]Error: {e}[/red]")
    import traceback
    traceback.print_exc()

console.print("\n[bold]Summary:[/bold]")
console.print("We're now using:")
console.print("1. The internal business metadata name (not display name)")
console.print("2. The hashed attribute names (not display names)")
console.print("3. The save_replacing_cm method")
console.print("\nThis should finally make the custom metadata appear in the UI!")