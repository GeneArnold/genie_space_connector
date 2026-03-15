#!/usr/bin/env python3
"""
Check what custom metadata ALL Genie Spaces currently have
"""

import os
import json
from dotenv import load_dotenv
from pyatlan.client.atlan import AtlanClient
from pyatlan.model.assets import CustomEntity
from rich.console import Console
import re

# Load environment variables
load_dotenv()

# Initialize console
console = Console()

def check_all():
    """Check all Genie Spaces"""

    client = AtlanClient()
    connection_qn = "default/genie-spaces/1772227846"

    # Known space names
    space_names = [
        "Wide World Importers - Processed Gold",
        "POV Use-case - Genie",
        "FinServ Compliance Demo",
        "Revenue Analytics Demo",
        "New Space"  # There are 2 with this name
    ]

    console.print("[bold]Checking all Genie Spaces for custom metadata:[/bold]\n")

    for name in space_names:
        # Build qualified name
        safe_name = re.sub(r'[^a-zA-Z0-9_-]', '-', name.lower())
        qn = f"{connection_qn}/{safe_name}"

        console.print(f"[cyan]{name}[/cyan]")
        console.print(f"  QN: {qn}")

        try:
            # Get entity
            entity = client.asset.get_by_qualified_name(
                qualified_name=qn,
                asset_type=CustomEntity
            )

            # Check custom attributes
            if hasattr(entity, 'custom_attributes') and entity.custom_attributes:
                console.print(f"  [green]✓ Has custom attributes[/green]")

                if 'GeneSpacesDetails' in entity.custom_attributes:
                    console.print(f"    [green]✓ Has GeneSpacesDetails key[/green]")

                    # Parse and show what's in there
                    try:
                        data = json.loads(entity.custom_attributes['GeneSpacesDetails'])
                        console.print(f"    Fields present:")
                        for key, value in data.items():
                            if key == 'tables':
                                console.print(f"      - {key}: (HTML content, {len(value)} chars)")
                            else:
                                console.print(f"      - {key}: {value}")
                    except:
                        console.print(f"    [yellow]Could not parse JSON[/yellow]")
                else:
                    console.print(f"    [red]✗ No GeneSpacesDetails key[/red]")
                    console.print(f"    Keys: {list(entity.custom_attributes.keys())}")
            else:
                console.print(f"  [red]✗ No custom attributes[/red]")

            # Also check description
            if hasattr(entity, 'user_description') and entity.user_description:
                console.print(f"  Description: {entity.user_description[:100]}...")

        except Exception as e:
            console.print(f"  [red]✗ Not found: {e}[/red]")

        console.print()

if __name__ == "__main__":
    check_all()