#!/usr/bin/env python3
"""
Verify what's stored after using hashed names
"""

import os
import json
import requests
from dotenv import load_dotenv
from pyatlan.client.atlan import AtlanClient
from pyatlan.model.assets import CustomEntity
from rich.console import Console

load_dotenv()
console = Console()

base_url = os.getenv("ATLAN_BASE_URL")
api_key = os.getenv("ATLAN_API_KEY")
headers = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json"
}

guid = "36b5b240-29d9-4d1b-a8ec-6a560809c5ad"  # FinServ entity
qn = "default/genie-spaces/1772227846/finserv-compliance-demo"

console.print("[bold]Verifying custom metadata after hashed names update[/bold]\n")

# Method 1: Direct API call
console.print("[cyan]Method 1: Direct API call[/cyan]")
url = f"{base_url}/api/meta/entity/guid/{guid}"
params = {
    "minExtInfo": False,
    "ignoreRelationships": False
}

try:
    response = requests.get(url, headers=headers, params=params)

    if response.status_code == 200:
        data = response.json()
        entity = data.get('entity', {})

        console.print("[green]✓ Got entity from API[/green]")

        # Check for business attributes
        if 'businessAttributes' in entity:
            console.print("\n[green]businessAttributes found:[/green]")
            ba = entity['businessAttributes']

            # Pretty print with both raw keys and values
            for bm_name, attrs in ba.items():
                console.print(f"\n  Business Metadata: '{bm_name}'")
                for attr_key, attr_val in attrs.items():
                    console.print(f"    {attr_key}: {attr_val}")

            # Check if our value is there
            if 'HASHED_TEST_2024' in json.dumps(ba):
                console.print("\n[bold green]✓ Found 'HASHED_TEST_2024' in businessAttributes![/bold green]")
        else:
            console.print("[yellow]No businessAttributes in API response[/yellow]")

        # Check custom attributes too
        if 'attributes' in entity:
            attrs = entity['attributes']
            custom_attrs = {k: v for k, v in attrs.items()
                           if k.startswith('__customAttributes_')}
            if custom_attrs:
                console.print("\n[cyan]Custom attribute fields:[/cyan]")
                for key, val in custom_attrs.items():
                    console.print(f"  {key}: {val[:100] if val else val}")
    else:
        console.print(f"[red]API call failed: {response.status_code}[/red]")

except Exception as e:
    console.print(f"[red]API Error: {e}[/red]")

# Method 2: PyAtlan SDK
console.print("\n[cyan]Method 2: PyAtlan SDK[/cyan]")
try:
    client = AtlanClient()
    entity = client.asset.get_by_qualified_name(
        qualified_name=qn,
        asset_type=CustomEntity
    )

    console.print("[green]✓ Got entity via SDK[/green]")

    if entity.business_attributes:
        console.print("\n[green]business_attributes via SDK:[/green]")
        for bm_name, attrs in entity.business_attributes.items():
            console.print(f"\n  Business Metadata: '{bm_name}'")
            for attr_key, attr_val in attrs.items():
                console.print(f"    {attr_key}: {attr_val}")
    else:
        console.print("[yellow]No business_attributes via SDK[/yellow]")

    if entity.custom_attributes:
        console.print("\n[cyan]custom_attributes via SDK:[/cyan]")
        for key, val in entity.custom_attributes.items():
            console.print(f"  {key}: {val[:100] if isinstance(val, str) and val else val}")

except Exception as e:
    console.print(f"[red]SDK Error: {e}[/red]")

# Method 3: Check business metadata specific endpoint
console.print("\n[cyan]Method 3: Business metadata endpoint[/cyan]")
bm_url = f"{base_url}/api/meta/entity/guid/{guid}/businessmetadata"

try:
    response = requests.get(bm_url, headers=headers)

    if response.status_code == 200:
        bm_data = response.json()
        console.print("[green]✓ Got business metadata endpoint response[/green]")

        if bm_data:
            console.print(json.dumps(bm_data, indent=2)[:1000])

            if 'HASHED_TEST_2024' in json.dumps(bm_data):
                console.print("\n[bold green]✓ Found 'HASHED_TEST_2024' in business metadata![/bold green]")
        else:
            console.print("[yellow]Empty business metadata response[/yellow]")
    else:
        console.print(f"Status: {response.status_code}")

except Exception as e:
    console.print(f"[red]Business metadata endpoint error: {e}[/red]")

console.print("\n" + "="*60)
console.print("[bold cyan]IMPORTANT:[/bold cyan]")
console.print("Check the Atlan UI now at:")
console.print(f"{base_url}/assets/{guid}/overview")
console.print("\nLook for the 'Gene Spaces Details' section.")
console.print("The spaceId field should show: 'HASHED_TEST_2024'")
console.print("\nIf it doesn't appear, we may need to:")
console.print("1. Wait a moment for the UI to refresh")
console.print("2. Try a hard refresh (Ctrl+Shift+R)")
console.print("3. Check if there's a caching issue")