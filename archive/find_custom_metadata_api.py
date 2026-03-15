#!/usr/bin/env python3
"""
Try to find the correct custom metadata API endpoint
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

guid = "36b5b240-29d9-4d1b-a8ec-6a560809c5ad"

console.print("[bold]Searching for custom metadata API endpoints...[/bold]\n")

# Try various possible endpoints
endpoints_to_try = [
    f"/api/meta/entity/guid/{guid}/business-metadata",
    f"/api/meta/entity/guid/{guid}/custom-metadata",
    f"/api/meta/business-metadata/guid/{guid}",
    f"/api/meta/custom-metadata/guid/{guid}",
    f"/api/meta/entity/bulk/business-metadata",
    f"/api/meta/types/businessmetadatadef",
]

for endpoint in endpoints_to_try:
    url = base_url + endpoint
    console.print(f"\n[cyan]Trying: {endpoint}[/cyan]")

    try:
        response = requests.get(url, headers=headers)
        console.print(f"  Status: {response.status_code}")

        if response.status_code == 200:
            console.print("[green]  ✓ Success![/green]")
            data = response.json()

            # Look for "1234" in response
            data_str = json.dumps(data)
            if "1234" in data_str:
                console.print("[bold green]  🎯 FOUND '1234' in this endpoint![/bold green]")
                console.print(json.dumps(data, indent=2)[:500])
            else:
                console.print("  No '1234' found in response")

            # Check for Gene Spaces
            if "Gene" in data_str or "gene" in data_str:
                console.print("[yellow]  Found 'Gene' reference[/yellow]")

    except Exception as e:
        console.print(f"  Failed: {e}")

# Also try POST to update business metadata
console.print("\n[bold]Trying to POST business metadata update...[/bold]")

update_payload = {
    "entity": {
        "guid": guid,
        "businessAttributes": {
            "Gene Spaces Details": {
                "spaceid": "API_TEST_789",
                "warehouseid": "test_wh"
            }
        }
    }
}

update_url = f"{base_url}/api/meta/entity/guid/{guid}"
console.print(f"[cyan]POST to {update_url}[/cyan]")
console.print(f"Payload: {json.dumps(update_payload, indent=2)}")

try:
    response = requests.post(update_url, headers=headers, json=update_payload)
    console.print(f"Status: {response.status_code}")
    if response.status_code in [200, 201]:
        console.print("[green]✓ Update successful[/green]")
        console.print("CHECK THE UI - Does spaceid show 'API_TEST_789'?")
    else:
        console.print(f"Response: {response.text[:500]}")
except Exception as e:
    console.print(f"[red]Error: {e}[/red]")