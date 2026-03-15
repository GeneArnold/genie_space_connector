#!/usr/bin/env python3
"""
Test if there's a specific custom metadata API we should use
"""

import os
from dotenv import load_dotenv
from pyatlan.client.atlan import AtlanClient
from pyatlan.model.assets import CustomEntity
from rich.console import Console

load_dotenv()
console = Console()

client = AtlanClient()

# Check what custom metadata methods are available
console.print("[bold]Checking available custom metadata methods on client:[/bold]\n")

# Check if there's a custom_metadata client
if hasattr(client, 'custom_metadata'):
    console.print("✓ client.custom_metadata exists")
    cm_client = client.custom_metadata
    methods = [m for m in dir(cm_client) if not m.startswith('_')]
    console.print(f"  Methods: {methods[:10]}")

# Check for typedef related methods (custom metadata is stored as typedefs)
if hasattr(client, 'typedef'):
    console.print("\n✓ client.typedef exists")
    typedef_client = client.typedef
    methods = [m for m in dir(typedef_client) if not m.startswith('_')]
    console.print(f"  Methods: {methods[:10]}")

    # Try to get the custom metadata definition
    console.print("\n[cyan]Looking for GeneSpacesDetails typedef...[/cyan]")
    try:
        # Get all business metadata typedefs
        if hasattr(typedef_client, 'get_all'):
            all_defs = typedef_client.get_all()
            if hasattr(all_defs, 'business_metadata_defs'):
                console.print("Business metadata definitions found:")
                for bm_def in all_defs.business_metadata_defs:
                    if 'gene' in bm_def.name.lower() or 'space' in bm_def.name.lower():
                        console.print(f"  - {bm_def.name}")
                        console.print(f"    Display: {bm_def.display_name}")
                        console.print(f"    GUID: {bm_def.guid}")

                        # Check attribute definitions
                        if hasattr(bm_def, 'attribute_defs'):
                            console.print("    Attributes:")
                            for attr in bm_def.attribute_defs:
                                console.print(f"      - {attr.name} ({attr.type_name})")
    except Exception as e:
        console.print(f"[yellow]Could not get typedefs: {e}[/yellow]")

# Now test setting custom metadata using the correct internal structure
console.print("\n[bold]Testing custom metadata update with correct structure:[/bold]\n")

qn = "default/genie-spaces/1772227846/finserv-compliance-demo"

try:
    entity = client.asset.get_by_qualified_name(
        qualified_name=qn,
        asset_type=CustomEntity
    )

    console.print(f"Entity: {entity.name}")

    # Check if there's a set_custom_metadata method
    if hasattr(entity, 'set_custom_metadata'):
        console.print("✓ Entity has set_custom_metadata method")

    # Try updating with the structure Atlan expects
    updater = entity.trim_to_required()

    # Based on what we know, let's try the exact structure
    updater.business_attributes = {
        "GeneSpacesDetails": {
            "spaceid": "01f0f23ea57f1254b88479b429e6d774",
            "warehouseid": "2b6f29859d604d29",
            "tableCount": 4,
            "tables": "Test",
            "hasInstructions": False
        }
    }

    # Also keep custom_attributes as backup
    import json
    updater.custom_attributes = {
        "GeneSpacesDetails": json.dumps({
            "spaceid": "01f0f23ea57f1254b88479b429e6d774",
            "warehouseid": "2b6f29859d604d29",
            "tableCount": "4",
            "tables": "Test",
            "hasInstructions": "false"
        })
    }

    response = client.asset.save(updater)
    console.print("[green]✓ Saved entity[/green]")

except Exception as e:
    console.print(f"[red]Error: {e}[/red]")