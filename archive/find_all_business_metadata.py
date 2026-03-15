#!/usr/bin/env python3
"""
Find ALL business metadata definitions and their hashed names
"""

import os
import json
import requests
from dotenv import load_dotenv
from rich.console import Console
from rich.table import Table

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

console.print("[bold]Getting ALL business metadata definitions...[/bold]\n")

try:
    response = requests.get(url, headers=headers)
    console.print(f"Status: {response.status_code}\n")

    if response.status_code == 200:
        data = response.json()

        # Save raw response for debugging
        with open('typedef_response.json', 'w') as f:
            json.dump(data, f, indent=2)
        console.print("[yellow]Saved raw response to typedef_response.json[/yellow]\n")

        # Look for business metadata definitions
        if 'businessMetadataDefs' in data:
            console.print(f"[green]Found {len(data['businessMetadataDefs'])} business metadata definitions:[/green]\n")

            # Create a table to show all definitions
            table = Table(title="Business Metadata Definitions")
            table.add_column("Display Name", style="cyan")
            table.add_column("Internal Name", style="yellow")
            table.add_column("GUID", style="magenta")
            table.add_column("# Attributes", style="green")

            found_gene_spaces = None

            for idx, bm_def in enumerate(data['businessMetadataDefs']):
                name = bm_def.get('name', '')
                display_name = bm_def.get('displayName', '')
                guid = bm_def.get('guid', '')
                num_attrs = len(bm_def.get('attributeDefs', []))

                table.add_row(display_name, name, guid, str(num_attrs))

                # Check various possible names for Gene Spaces
                if any(keyword in display_name.lower() for keyword in ['gene', 'space', 'genie']):
                    found_gene_spaces = bm_def
                elif any(keyword in name.lower() for keyword in ['gene', 'space', 'genie']):
                    found_gene_spaces = bm_def
                # Also check for exact match without case sensitivity
                elif display_name.lower() == "gene spaces details":
                    found_gene_spaces = bm_def
                elif name.lower() == "genespacesdetails":
                    found_gene_spaces = bm_def

            console.print(table)

            if found_gene_spaces:
                console.print("\n[bold green]FOUND Gene Spaces Details![/bold green]")
                console.print(f"Display name: {found_gene_spaces.get('displayName')}")
                console.print(f"Internal name: {found_gene_spaces.get('name')}")
                console.print(f"GUID: {found_gene_spaces.get('guid')}\n")

                # Get the attribute definitions with HASHED NAMES
                console.print("[cyan]ATTRIBUTE MAPPING (Display → Hashed):[/cyan]")
                mapping = {}

                if 'attributeDefs' in found_gene_spaces:
                    for attr in found_gene_spaces['attributeDefs']:
                        display = attr.get('displayName', '')
                        hashed = attr.get('name', '')
                        attr_type = attr.get('typeName', '')
                        is_multi = attr.get('cardinality', '') == 'SET'

                        console.print(f"\n  '{display}' → '{hashed}'")
                        console.print(f"    Type: {attr_type}, Multi: {is_multi}")

                        mapping[display] = hashed

                # Save the mapping
                output_data = {
                    'business_metadata_name': found_gene_spaces.get('name'),
                    'display_name': found_gene_spaces.get('displayName'),
                    'guid': found_gene_spaces.get('guid'),
                    'attribute_mapping': mapping
                }

                with open('hashed_names_mapping.json', 'w') as f:
                    json.dump(output_data, f, indent=2)

                console.print("\n[green]✓ Saved mapping to hashed_names_mapping.json[/green]")
                console.print("\n[bold yellow]KEY INSIGHT:[/bold yellow]")
                console.print("Use the HASHED names (right side) in your API calls,")
                console.print("NOT the display names (left side)!")
            else:
                console.print("\n[red]Gene Spaces Details not found![/red]")
                console.print("This might mean:")
                console.print("1. The custom metadata hasn't been created yet")
                console.print("2. It has a different name than expected")
                console.print("3. You don't have permission to view it")
                console.print("\nCheck the table above for the correct name.")
        else:
            console.print("[red]No businessMetadataDefs in response[/red]")
            console.print(f"Response keys: {list(data.keys())}")
    else:
        console.print(f"[red]Failed: {response.status_code}[/red]")
        console.print(response.text[:500])

except Exception as e:
    console.print(f"[red]Error: {e}[/red]")
    import traceback
    traceback.print_exc()