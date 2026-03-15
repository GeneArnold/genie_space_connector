#!/usr/bin/env python3
"""
Final Genie Spaces to Atlan sync with WORKING business metadata
Uses cached Genie Spaces data and correct hashed attribute names
"""

import os
import json
import time
import requests
from dotenv import load_dotenv
from rich.console import Console
from rich.table import Table

load_dotenv()
console = Console()

# Load environment variables
ATLAN_BASE_URL = os.getenv("ATLAN_BASE_URL")
ATLAN_API_KEY = os.getenv("ATLAN_API_KEY")

# Load the hashed names mapping
with open('hashed_names_mapping.json', 'r') as f:
    mapping_data = json.load(f)

BM_NAME = mapping_data['business_metadata_name']  # nTLJOfek3qpCsHpuEtucDI
ATTR_MAPPING = mapping_data['attribute_mapping']

# Headers for Atlan API
atlan_headers = {
    "Authorization": f"Bearer {ATLAN_API_KEY}",
    "Content-Type": "application/json"
}

console.print("[bold cyan]FINAL Genie Spaces → Atlan Sync (from cached data)[/bold cyan]")
console.print("[yellow]Using hashed attribute names for business metadata[/yellow]\n")

# Load cached Genie Spaces data
console.print("[cyan]Loading cached Genie Spaces data...[/cyan]")
try:
    with open('genie_spaces_detailed_analysis.json', 'r') as f:
        spaces = json.load(f)
    console.print(f"✓ Loaded {len(spaces)} Genie Spaces\n")
except Exception as e:
    console.print(f"[red]Error loading cached data: {e}[/red]")
    exit(1)

# Process each space
results = []

for idx, space in enumerate(spaces, 1):
    space_id = space.get("space_id")
    title = space.get("title", "Untitled Space")
    warehouse_id = space.get("warehouse_id", "")
    description = space.get("description", "")

    console.print(f"[{idx}/{len(spaces)}] Processing: {title}")

    # Get metadata from cached data
    tables = space.get("tables", [])
    sample_questions = space.get("sample_questions", [])
    business_instructions = space.get("business_instructions", "")
    has_instructions = bool(business_instructions)

    # Format tables as HTML for rich text field
    tables_html = ""
    if tables:
        tables_html = "<ul>" + "".join([f"<li>{t}</li>" for t in tables]) + "</ul>"

    # Get the qualified name for this entity
    qn = f"default/genie-spaces/1772227846/{space_id}"

    # Check if entity exists via API
    check_url = f"{ATLAN_BASE_URL}/api/meta/search/basic"
    check_payload = {
        "dsl": {
            "query": f"qualifiedName:\"{qn}\"",
            "size": 1,
            "from": 0
        },
        "suppressLogs": True,
        "showSearchScore": False,
        "excludeMeanings": False,
        "excludeClassifications": False
    }

    entity_guid = None
    try:
        check_response = requests.post(check_url, headers=atlan_headers, json=check_payload)
        if check_response.status_code == 200:
            check_data = check_response.json()
            entities = check_data.get("entities", [])
            if entities:
                entity_guid = entities[0].get("guid")
                console.print(f"  ✓ Found existing entity: {entity_guid}")
    except Exception as e:
        console.print(f"  [yellow]Could not check for existing entity: {e}[/yellow]")

    if entity_guid:
        # Update business metadata for existing entity
        bm_url = f"{ATLAN_BASE_URL}/api/meta/entity/guid/{entity_guid}/businessmetadata"
        bm_payload = {
            BM_NAME: {
                ATTR_MAPPING['spaceId']: space_id,
                ATTR_MAPPING['warehouseId']: warehouse_id,
                ATTR_MAPPING['tableCount']: len(tables),
                ATTR_MAPPING['tables']: tables_html or "<p>No tables found</p>",
                ATTR_MAPPING['hasInstructions']: has_instructions
            }
        }

        try:
            bm_response = requests.post(bm_url, headers=atlan_headers, json=bm_payload)

            if bm_response.status_code in [200, 201, 204]:
                console.print(f"  ✓ Updated business metadata")
                console.print(f"    - Space ID: {space_id}")
                console.print(f"    - Tables: {len(tables)}")
                console.print(f"    - Has Instructions: {has_instructions}")
                results.append({
                    "space": title,
                    "guid": entity_guid,
                    "status": "✓ updated",
                    "tables": len(tables),
                    "has_instructions": has_instructions
                })
            else:
                console.print(f"  [yellow]Failed to update business metadata: {bm_response.status_code}[/yellow]")
                results.append({
                    "space": title,
                    "guid": entity_guid,
                    "status": "⚠ metadata failed",
                    "tables": len(tables),
                    "has_instructions": has_instructions
                })
        except Exception as e:
            console.print(f"  [yellow]Error updating business metadata: {e}[/yellow]")
            results.append({
                "space": title,
                "guid": entity_guid,
                "status": "✗ error",
                "tables": len(tables),
                "has_instructions": has_instructions
            })
    else:
        console.print(f"  [yellow]Entity not found, would need to create it first[/yellow]")
        results.append({
            "space": title,
            "guid": None,
            "status": "⚠ not found",
            "tables": len(tables),
            "has_instructions": has_instructions
        })

    # Small delay to avoid rate limiting
    time.sleep(0.5)

# Display summary
console.print("\n" + "="*60)
console.print("[bold green]SYNC COMPLETE![/bold green]\n")

# Create summary table
table = Table(title="Sync Results")
table.add_column("Genie Space", style="cyan")
table.add_column("Status", style="green")
table.add_column("Tables", style="yellow")
table.add_column("Has Instructions", style="magenta")
table.add_column("GUID", style="dim")

for result in results:
    status_color = "green" if "✓" in result["status"] else "yellow" if "⚠" in result["status"] else "red"
    table.add_row(
        result["space"],
        f"[{status_color}]{result['status']}[/{status_color}]",
        str(result["tables"]),
        "✓" if result["has_instructions"] else "✗",
        result["guid"][:12] + "..." if result["guid"] else "N/A"
    )

console.print(table)

# Final instructions
console.print("\n[bold cyan]✨ SUCCESS! Check the Atlan UI now![/bold cyan]")
console.print("\n[yellow]What to look for:[/yellow]")
console.print("1. Navigate to each Genie Space in Atlan")
console.print("2. Check the Overview tab")
console.print("3. Look for the 'Gene Spaces Details' section")
console.print("4. Verify the following fields are populated:")
console.print("   - Space ID (should match the Databricks space ID)")
console.print("   - Warehouse ID")
console.print("   - Table Count")
console.print("   - Tables (formatted as a list)")
console.print("   - Has Instructions (yes/no)")

console.print(f"\n[yellow]Atlan URL:[/yellow] {ATLAN_BASE_URL}")

# Show one example link
if results and results[0]["guid"]:
    console.print(f"\n[cyan]Example - Check FinServ Compliance Demo:[/cyan]")
    console.print(f"{ATLAN_BASE_URL}/assets/{results[0]['guid']}/overview")

console.print("\n[bold green]🎉 The custom metadata should now be visible in the UI![/bold green]")