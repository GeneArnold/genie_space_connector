#!/usr/bin/env python3
"""
Check where the UI stored the manual update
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
qn = "default/genie-spaces/1772227846/finserv-compliance-demo"

console.print("[bold]Checking where UI stored spaceid = 1234...[/bold]\n")

try:
    # Get the entity
    entity = client.asset.get_by_qualified_name(
        qualified_name=qn,
        asset_type=CustomEntity
    )

    console.print(f"Entity: {entity.name}\n")

    # Check ALL possible locations
    console.print("[cyan]1. custom_attributes:[/cyan]")
    if entity.custom_attributes:
        for key, value in entity.custom_attributes.items():
            console.print(f"  Key: {key}")
            if isinstance(value, str) and value.startswith('{'):
                data = json.loads(value)
                console.print(f"    spaceid: {data.get('spaceid', 'NOT FOUND')}")
            else:
                console.print(f"  Value: {value}")
    else:
        console.print("  None")

    console.print("\n[cyan]2. business_attributes:[/cyan]")
    if entity.business_attributes:
        console.print(f"  {entity.business_attributes}")
        if isinstance(entity.business_attributes, dict):
            for key, value in entity.business_attributes.items():
                console.print(f"  Key: {key}")
                console.print(f"  Value: {value}")
                if isinstance(value, dict) and 'spaceid' in value:
                    console.print(f"    [green]FOUND spaceid: {value['spaceid']}[/green]")
    else:
        console.print("  None")

    console.print("\n[cyan]3. attributes object:[/cyan]")
    if hasattr(entity, 'attributes') and entity.attributes:
        # Check if attributes has any custom metadata
        attrs = entity.attributes

        # Check for various possible attribute names
        possible_attrs = [
            'custom_metadata', 'customMetadata',
            'gene_spaces_details', 'GeneSpacesDetails',
            'spaceid'
        ]

        for attr_name in possible_attrs:
            if hasattr(attrs, attr_name):
                value = getattr(attrs, attr_name)
                if value is not None:
                    console.print(f"  {attr_name}: {value}")

    console.print("\n[cyan]4. Direct entity attributes:[/cyan]")
    # Check if spaceid is directly on the entity
    if hasattr(entity, 'spaceid'):
        console.print(f"  entity.spaceid: {entity.spaceid}")

    # Check the raw dict
    console.print("\n[cyan]5. Entity __dict__ (looking for '1234'):[/cyan]")
    entity_dict = entity.__dict__
    for key, value in entity_dict.items():
        if not key.startswith('_'):
            value_str = str(value)
            if '1234' in value_str:
                console.print(f"  [green]FOUND '1234' in {key}[/green]")
                console.print(f"    Value: {value_str[:200]}...")

    console.print("\n" + "="*60)
    console.print("[bold green]KEY FINDING:[/bold green]")
    console.print("Look for where '1234' appears above.")
    console.print("That's where the UI is storing the custom metadata!")

except Exception as e:
    console.print(f"[red]Error: {e}[/red]")
    import traceback
    traceback.print_exc()