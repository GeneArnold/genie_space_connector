#!/usr/bin/env python3
"""
Fresh query with cache refresh
"""

import os
import json
from dotenv import load_dotenv
from pyatlan.client.atlan import AtlanClient
from pyatlan.model.assets import CustomEntity
from pyatlan.cache.custom_metadata_cache import CustomMetadataCache
from rich.console import Console
import time

load_dotenv()
console = Console()

# Refresh the cache first
console.print("[cyan]Refreshing custom metadata cache...[/cyan]")
try:
    CustomMetadataCache.refresh_cache()
except:
    pass

# Create a new client instance
client = AtlanClient()

# Wait a moment
time.sleep(2)

qn = "default/genie-spaces/1772227846/finserv-compliance-demo"

console.print("[bold]Fresh query after cache refresh...[/bold]\n")

try:
    # Use get_by_guid if we have it
    guid = "36b5b240-29d9-4d1b-a8ec-6a560809c5ad"

    # Try by GUID first
    console.print(f"Fetching by GUID: {guid}\n")
    entity = client.asset.get_by_guid(guid, asset_type=CustomEntity)

    console.print(f"Entity: {entity.name}\n")

    # Check custom_attributes
    console.print("[cyan]custom_attributes:[/cyan]")
    if entity.custom_attributes:
        for key, value in entity.custom_attributes.items():
            console.print(f"  {key}:")
            if isinstance(value, str) and value.startswith('{'):
                data = json.loads(value)
                for k, v in data.items():
                    if k == 'spaceid':
                        console.print(f"    [bold]spaceid: {v}[/bold] <- Should be 1234 if UI saved")
                    else:
                        console.print(f"    {k}: {v if len(str(v)) < 50 else '...'}")

    # Check business_attributes
    console.print("\n[cyan]business_attributes:[/cyan]")
    console.print(f"  {entity.business_attributes}")

    # Also check via search to see if it's different
    console.print("\n[cyan]Checking via search API...[/cyan]")
    from pyatlan.model.search import IndexSearchRequest

    search_request = IndexSearchRequest(
        dsl={
            "from": 0,
            "size": 1,
            "query": {
                "term": {
                    "guid": guid
                }
            }
        },
        attributes=["name", "customAttributes", "businessAttributes"]
    )

    search_response = client.asset.search(search_request)
    if search_response.count > 0:
        searched_entity = search_response.current_page()[0]
        console.print(f"Search result custom_attributes: {searched_entity.custom_attributes}")

except Exception as e:
    console.print(f"[red]Error: {e}[/red]")

console.print("\n" + "="*60)
console.print("[yellow]If spaceid still shows TEST123, not 1234:[/yellow]")
console.print("1. Make sure you clicked Update/Save in the UI")
console.print("2. The UI might use a different API we need to discover")
console.print("3. There might be a propagation delay")