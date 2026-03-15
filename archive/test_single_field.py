#!/usr/bin/env python3
"""
Test updating JUST the spaceid field in custom metadata
Start simple, get one field working
"""

import os
import json
from dotenv import load_dotenv
from pyatlan.client.atlan import AtlanClient
from pyatlan.model.assets import CustomEntity
from rich.console import Console

# Load environment variables
load_dotenv()

# Initialize console
console = Console()

def test_single_field():
    """Test updating just spaceid"""

    client = AtlanClient()

    # Pick ONE specific entity we know exists
    qualified_name = "default/genie-spaces/1772227846/wide-world-importers---processed-gold"

    console.print(f"[bold]Testing single field update[/bold]")
    console.print(f"Target: {qualified_name}\n")

    try:
        # Get the existing entity
        entity = client.asset.get_by_qualified_name(
            qualified_name=qualified_name,
            asset_type=CustomEntity
        )

        console.print(f"✓ Found entity: {entity.name}")
        console.print(f"  GUID: {entity.guid}")

        # Check current custom attributes
        if hasattr(entity, 'custom_attributes') and entity.custom_attributes:
            console.print(f"  Current custom attributes: {entity.custom_attributes}")
        else:
            console.print(f"  No custom attributes currently")

        # Create an updater - trim to required fields
        updater = entity.trim_to_required()

        # Set JUST the spaceid in custom metadata
        # Try the simplest possible format
        custom_metadata = {
            "spaceid": "01f10ea33fc010dcb2dc604b75ac4336"
        }

        # Set custom attributes - the key is "GeneSpacesDetails"
        updater.custom_attributes = {
            "GeneSpacesDetails": json.dumps(custom_metadata)
        }

        console.print(f"\n[cyan]Attempting to set custom metadata:[/cyan]")
        console.print(f"  Key: GeneSpacesDetails")
        console.print(f"  Value: {json.dumps(custom_metadata)}")

        # Save
        console.print(f"\n[bold]Saving...[/bold]")
        response = client.asset.save(updater)

        # Check response
        if response.assets_updated(asset_type=CustomEntity):
            console.print(f"[green]✓ Asset updated[/green]")

            # Get the updated entity
            updated = response.assets_updated(asset_type=CustomEntity)[0]

            # Check if custom attributes are in the response
            if hasattr(updated, 'custom_attributes'):
                console.print(f"  Response has custom_attributes: {updated.custom_attributes}")
            else:
                console.print(f"  [yellow]No custom_attributes in response[/yellow]")

            # Fetch the entity again to verify
            console.print(f"\n[bold]Fetching entity again to verify...[/bold]")
            verified = client.asset.get_by_qualified_name(
                qualified_name=qualified_name,
                asset_type=CustomEntity
            )

            if hasattr(verified, 'custom_attributes') and verified.custom_attributes:
                console.print(f"[green]✓ Custom attributes persisted:[/green]")
                console.print(f"  {verified.custom_attributes}")

                # Check if our specific key is there
                if 'GeneSpacesDetails' in verified.custom_attributes:
                    console.print(f"[green]✓ GeneSpacesDetails key found![/green]")
                    value = verified.custom_attributes['GeneSpacesDetails']
                    parsed = json.loads(value)
                    console.print(f"  spaceid: {parsed.get('spaceid')}")
                else:
                    console.print(f"[red]✗ GeneSpacesDetails key NOT found[/red]")
                    console.print(f"  Keys present: {verified.custom_attributes.keys()}")
            else:
                console.print(f"[red]✗ No custom attributes found after save[/red]")
        else:
            console.print(f"[red]✗ No update detected in response[/red]")

    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_single_field()