#!/usr/bin/env python3
"""
Try updating custom metadata directly via typedef API
"""

import os
import json
import requests
from dotenv import load_dotenv
from rich.console import Console

load_dotenv()
console = Console()

# Use direct API call
base_url = os.getenv("ATLAN_BASE_URL")
api_key = os.getenv("ATLAN_API_KEY")

guid = "36b5b240-29d9-4d1b-a8ec-6a560809c5ad"  # FinServ entity

console.print("[bold]Trying direct API call for business metadata...[/bold]\n")

# First, let's GET the entity with business metadata
get_url = f"{base_url}/api/meta/entity/guid/{guid}"
headers = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json"
}

console.print(f"[cyan]GET {get_url}[/cyan]")

try:
    # Get current state
    response = requests.get(get_url, headers=headers, params={"minExtInfo": True})

    if response.status_code == 200:
        entity_data = response.json()
        console.print("[green]✓ Got entity[/green]")

        # Check for businessAttributes
        if 'entity' in entity_data:
            entity = entity_data['entity']
            console.print(f"\nEntity attributes in API response:")
            console.print(f"  typeName: {entity.get('typeName')}")
            console.print(f"  guid: {entity.get('guid')}")

            if 'businessAttributes' in entity:
                console.print(f"\n[cyan]businessAttributes found:[/cyan]")
                console.print(json.dumps(entity['businessAttributes'], indent=2))
            else:
                console.print(f"\n[yellow]No businessAttributes in response[/yellow]")

            if 'attributes' in entity:
                # Check if custom metadata is in attributes
                attrs = entity['attributes']
                for key in attrs:
                    if 'gene' in key.lower() or 'space' in key.lower() or 'custom' in key.lower():
                        console.print(f"\n[cyan]Found potential custom field: {key}[/cyan]")
                        console.print(f"  Value: {attrs[key]}")

            if 'customAttributes' in entity:
                console.print(f"\n[cyan]customAttributes found:[/cyan]")
                console.print(json.dumps(entity['customAttributes'], indent=2))
    else:
        console.print(f"[red]Failed to get entity: {response.status_code}[/red]")
        console.print(response.text)

except Exception as e:
    console.print(f"[red]Error: {e}[/red]")

# Also try the business metadata specific endpoint
console.print("\n[bold]Checking business metadata endpoint...[/bold]")

bm_url = f"{base_url}/api/meta/entity/guid/{guid}/businessmetadata"
console.print(f"[cyan]GET {bm_url}[/cyan]")

try:
    response = requests.get(bm_url, headers=headers)

    if response.status_code == 200:
        bm_data = response.json()
        console.print("[green]✓ Got business metadata[/green]")
        console.print(json.dumps(bm_data, indent=2))
    else:
        console.print(f"[yellow]Business metadata endpoint returned: {response.status_code}[/yellow]")

except Exception as e:
    console.print(f"[red]Error: {e}[/red]")

console.print("\n" + "="*60)
console.print("[bold]KEY FINDING:[/bold]")
console.print("Look for where '1234' appears in the API responses above.")
console.print("That will show us the correct field/structure the UI uses.")