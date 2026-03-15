#!/usr/bin/env python3
"""
Set business metadata directly via API using hashed names
"""

import os
import json
import requests
from dotenv import load_dotenv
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

# Load the hashed names
with open('hashed_names_mapping.json', 'r') as f:
    mapping = json.load(f)

BM_NAME = mapping['business_metadata_name']  # nTLJOfek3qpCsHpuEtucDI
attrs = mapping['attribute_mapping']

console.print("[bold]Setting business metadata via direct API[/bold]\n")

# Try multiple approaches
# Approach 1: POST to entity endpoint with businessAttributes
console.print("[cyan]Approach 1: POST to entity endpoint[/cyan]")

update_url = f"{base_url}/api/meta/entity/guid/{guid}"
payload = {
    "businessAttributes": {
        BM_NAME: {
            attrs['spaceId']: "API_DIRECT_2024",
            attrs['warehouseId']: "direct_warehouse",
            attrs['tableCount']: 15,
            attrs['tables']: "<p>Direct API update</p>",
            attrs['hasInstructions']: True
        }
    }
}

console.print(f"URL: {update_url}")
console.print(f"Payload: {json.dumps(payload, indent=2)}\n")

try:
    response = requests.post(update_url, headers=headers, json=payload)
    console.print(f"Status: {response.status_code}")

    if response.status_code in [200, 201, 204]:
        console.print("[green]✓ Update successful[/green]")
        if response.text:
            result = response.json()
            if 'entity' in result and 'businessAttributes' in result['entity']:
                console.print("Business attributes in response:")
                console.print(json.dumps(result['entity']['businessAttributes'], indent=2))
    else:
        console.print(f"[yellow]Response: {response.text[:500]}[/yellow]")
except Exception as e:
    console.print(f"[red]Error: {e}[/red]")

# Approach 2: Try PUT to entity endpoint
console.print("\n[cyan]Approach 2: PUT to entity endpoint[/cyan]")

try:
    response = requests.put(update_url, headers=headers, json=payload)
    console.print(f"Status: {response.status_code}")

    if response.status_code in [200, 201, 204]:
        console.print("[green]✓ PUT successful[/green]")
    else:
        console.print(f"[yellow]Response: {response.text[:200]}[/yellow]")
except Exception as e:
    console.print(f"[red]Error: {e}[/red]")

# Approach 3: Try bulk entity endpoint
console.print("\n[cyan]Approach 3: Bulk entity endpoint[/cyan]")

bulk_url = f"{base_url}/api/meta/entity/bulk"
bulk_payload = {
    "entities": [{
        "guid": guid,
        "businessAttributes": {
            BM_NAME: {
                attrs['spaceId']: "BULK_API_2024",
                attrs['warehouseId']: "bulk_warehouse",
                attrs['tableCount']: 20,
                attrs['tables']: "<p>Bulk API update</p>",
                attrs['hasInstructions']: True
            }
        }
    }]
}

try:
    response = requests.post(bulk_url, headers=headers, json=bulk_payload)
    console.print(f"Status: {response.status_code}")

    if response.status_code in [200, 201, 204]:
        console.print("[green]✓ Bulk update successful[/green]")
        if response.text:
            result = response.json()
            console.print(f"Response: {json.dumps(result, indent=2)[:500]}")
    else:
        console.print(f"[yellow]Response: {response.text[:200]}[/yellow]")
except Exception as e:
    console.print(f"[red]Error: {e}[/red]")

# Approach 4: Try business metadata specific endpoint
console.print("\n[cyan]Approach 4: Business metadata specific endpoint[/cyan]")

bm_url = f"{base_url}/api/meta/entity/guid/{guid}/businessmetadata"
bm_payload = {
    BM_NAME: {
        attrs['spaceId']: "BM_ENDPOINT_2024",
        attrs['warehouseId']: "bm_warehouse",
        attrs['tableCount']: 25,
        attrs['tables']: "<p>Business metadata endpoint</p>",
        attrs['hasInstructions']: True
    }
}

try:
    # Try POST
    response = requests.post(bm_url, headers=headers, json=bm_payload)
    console.print(f"POST Status: {response.status_code}")

    if response.status_code not in [200, 201, 204]:
        # Try PUT
        response = requests.put(bm_url, headers=headers, json=bm_payload)
        console.print(f"PUT Status: {response.status_code}")

        if response.status_code not in [200, 201, 204]:
            console.print(f"[yellow]Response: {response.text[:200]}[/yellow]")
        else:
            console.print("[green]✓ Business metadata updated[/green]")
    else:
        console.print("[green]✓ Business metadata updated[/green]")

except Exception as e:
    console.print(f"[red]Error: {e}[/red]")

console.print("\n" + "="*60)
console.print("[bold cyan]CHECK THE UI NOW![/bold cyan]")
console.print("One of these approaches should have worked.")
console.print("Look for values like 'API_DIRECT_2024', 'BULK_API_2024', or 'BM_ENDPOINT_2024'")