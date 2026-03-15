#!/usr/bin/env python3
"""
Get the CORRECT hashed attribute names from typedef API
This is the missing piece!
"""

import os
import json
import requests
from dotenv import load_dotenv
from rich.console import Console
from pyatlan.client.atlan import AtlanClient

load_dotenv()
console = Console()

base_url = os.getenv("ATLAN_BASE_URL")
api_key = os.getenv("ATLAN_API_KEY")

# Use typedef API to get business metadata definitions
url = f"{base_url}/api/meta/types/typedefs?type=BUSINESS_METADATA"

headers = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json"
}

console.print("[bold]Getting typedef with HASHED attribute names...[/bold]\n")

try:
    response = requests.get(url, headers=headers)
    console.print(f"Status: {response.status_code}\n")

    if response.status_code == 200:
        data = response.json()

        # Look for Gene Spaces Details
        if 'businessMetadataDefs' in data:
            for bm_def in data['businessMetadataDefs']:
                name = bm_def.get('name', '')
                display_name = bm_def.get('displayName', '')

                # Check if this is our custom metadata
                if 'Gene' in display_name or 'gene' in name.lower():
                    console.print(f"[bold green]FOUND: {display_name}[/bold green]")
                    console.print(f"Internal name: {name}")
                    console.print(f"GUID: {bm_def.get('guid')}\n")

                    # Get the attribute definitions with HASHED NAMES
                    console.print("[cyan]HASHED ATTRIBUTE NAMES:[/cyan]")
                    if 'attributeDefs' in bm_def:
                        for attr in bm_def['attributeDefs']:
                            display = attr.get('displayName', '')
                            hashed = attr.get('name', '')  # THIS IS THE KEY!
                            attr_type = attr.get('typeName', '')
                            is_multi = attr.get('cardinality', '') == 'SET'

                            console.print(f"\n  Display name: {display}")
                            console.print(f"  [bold yellow]→ HASHED name: {hashed}[/bold yellow]")
                            console.print(f"  Type: {attr_type}")
                            console.print(f"  Multi-value: {is_multi}")

                            if attr.get('options'):
                                console.print(f"  Options: {attr['options']}")

                    console.print("\n" + "="*60)
                    console.print("[bold]KEY DISCOVERY:[/bold]")
                    console.print("We need to use the HASHED names, not display names!")
                    console.print("For example, 'spaceid' might actually be something like 'jCmYkl2xN'")

                    # Save the mapping
                    mapping = {}
                    if 'attributeDefs' in bm_def:
                        for attr in bm_def['attributeDefs']:
                            display = attr.get('displayName', '')
                            hashed = attr.get('name', '')
                            mapping[display] = hashed

                    console.print("\n[bold cyan]MAPPING TO USE:[/bold cyan]")
                    console.print(json.dumps(mapping, indent=2))

                    with open('hashed_names_mapping.json', 'w') as f:
                        json.dump({
                            'business_metadata_name': name,
                            'display_name': display_name,
                            'attribute_mapping': mapping
                        }, f, indent=2)

                    console.print("\n[green]Saved to hashed_names_mapping.json[/green]")
        else:
            console.print("[red]No businessMetadataDefs in response[/red]")
            console.print(f"Keys: {data.keys()}")
    else:
        console.print(f"[red]Failed: {response.status_code}[/red]")
        console.print(response.text[:500])

except Exception as e:
    console.print(f"[red]Error: {e}[/red]")
    import traceback
    traceback.print_exc()