#!/usr/bin/env python3
"""
List all available custom metadata sets
"""

import os
from dotenv import load_dotenv
from pyatlan.client.atlan import AtlanClient
from pyatlan.cache.custom_metadata_cache import CustomMetadataCache
from rich.console import Console

load_dotenv()
console = Console()

client = AtlanClient()

console.print("[bold]Checking available custom metadata sets...[/bold]\n")

try:
    # Get the cache
    cache = CustomMetadataCache.get_cache()

    # Try to list all custom metadata
    if hasattr(cache, 'get_all_custom_metadata'):
        all_cm = cache.get_all_custom_metadata()
        console.print("Available custom metadata sets:")
        for name in all_cm:
            console.print(f"  - {name}")
    else:
        # Try another approach
        console.print("Trying to refresh cache...")
        CustomMetadataCache.refresh_cache()
        cache = CustomMetadataCache.get_cache()

        # Check the internal structure
        if hasattr(cache, 'cache_by_name'):
            console.print("Custom metadata by name:")
            for name, data in cache.cache_by_name.items():
                console.print(f"  - {name}")
        elif hasattr(cache, '_CustomMetadataCache__cache_by_name'):
            console.print("Custom metadata by name (private):")
            for name in cache._CustomMetadataCache__cache_by_name.keys():
                console.print(f"  - {name}")

    # Also try through typedef
    if hasattr(client, 'typedef'):
        console.print("\n[cyan]Checking via typedef API...[/cyan]")
        typedef_response = client.typedef.get_all()
        if hasattr(typedef_response, 'business_metadata_defs'):
            console.print("Business metadata definitions:")
            for bm_def in typedef_response.business_metadata_defs:
                console.print(f"  - Name: {bm_def.name}")
                if hasattr(bm_def, 'display_name'):
                    console.print(f"    Display: {bm_def.display_name}")

except Exception as e:
    console.print(f"[red]Error: {e}[/red]")
    import traceback
    traceback.print_exc()