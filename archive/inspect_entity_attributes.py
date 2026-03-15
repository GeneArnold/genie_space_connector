#!/usr/bin/env python3
"""
Inspect ALL attributes of an entity to find where custom metadata should go
"""

import os
from dotenv import load_dotenv
from pyatlan.client.atlan import AtlanClient
from pyatlan.model.assets import CustomEntity
from rich.console import Console
import json

load_dotenv()
console = Console()

client = AtlanClient()

# Check FinServ entity
qn = "default/genie-spaces/1772227846/finserv-compliance-demo"

console.print("[bold]Inspecting entity attributes[/bold]\n")

try:
    # Get the entity
    entity = client.asset.get_by_qualified_name(
        qualified_name=qn,
        asset_type=CustomEntity
    )

    console.print(f"Entity: {entity.name}\n")

    # List ALL attributes that might be related to custom metadata
    console.print("[cyan]Checking for metadata-related attributes:[/cyan]")

    # Check various possible attribute names
    possible_attrs = [
        'custom_attributes',
        'customAttributes',
        'business_attributes',
        'businessAttributes',
        'attributes',
        'custom_metadata',
        'customMetadata',
        'metadata',
        'custom_business_attributes',
        'GeneSpacesDetails',  # Maybe it's directly on the entity?
        'gene_spaces_details',
        'spaceid',  # Maybe individual fields?
    ]

    for attr_name in possible_attrs:
        if hasattr(entity, attr_name):
            value = getattr(entity, attr_name)
            if value is not None:
                console.print(f"✓ {attr_name}: {type(value).__name__}")
                if isinstance(value, dict):
                    console.print(f"    Keys: {list(value.keys())[:5]}")
                elif isinstance(value, str) and len(value) < 200:
                    console.print(f"    Value: {value}")
                elif hasattr(value, '__dict__'):
                    # It's an object, check its attributes
                    obj_attrs = [a for a in dir(value) if not a.startswith('_')]
                    console.print(f"    Object attributes: {obj_attrs[:10]}...")

    # Check the raw entity dict
    console.print("\n[cyan]Entity as dict (first level keys):[/cyan]")
    if hasattr(entity, '__dict__'):
        for key in sorted(entity.__dict__.keys()):
            if not key.startswith('_'):
                console.print(f"  - {key}")

    # Check if entity.attributes has custom metadata fields
    if hasattr(entity, 'attributes'):
        console.print("\n[cyan]Checking entity.attributes object:[/cyan]")
        attrs = entity.attributes
        if attrs:
            # Look for custom metadata related attributes
            for attr_name in dir(attrs):
                if not attr_name.startswith('_') and 'custom' in attr_name.lower():
                    console.print(f"  - {attr_name}")
                    value = getattr(attrs, attr_name, None)
                    if value:
                        console.print(f"      Value type: {type(value).__name__}")

    # Try to get the raw JSON representation
    console.print("\n[cyan]Entity JSON representation (checking for custom fields):[/cyan]")
    if hasattr(entity, 'to_json'):
        entity_json = entity.to_json()
        parsed = json.loads(entity_json)
        # Look for custom metadata keys
        for key in parsed.keys():
            if 'custom' in key.lower() or 'gene' in key.lower() or 'space' in key.lower():
                console.print(f"  - {key}: {type(parsed[key]).__name__}")
                if isinstance(parsed[key], dict):
                    console.print(f"      Keys: {list(parsed[key].keys())}")

except Exception as e:
    console.print(f"[red]Error: {e}[/red]")
    import traceback
    traceback.print_exc()