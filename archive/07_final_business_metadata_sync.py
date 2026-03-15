#!/usr/bin/env python3
"""
FINAL business metadata sync for all Genie Spaces
Uses correct hashed attribute names and proper data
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

console.print("[bold cyan]🚀 Final Business Metadata Sync for Genie Spaces[/bold cyan]")
console.print("[yellow]Using hashed attribute names via direct API[/yellow]\n")

# Define the Genie Spaces with their metadata
# Based on our earlier exploration
genie_spaces = [
    {
        "space_id": "01f10ea33fc010dcb2dc604b75ac4336",
        "title": "Wide World Importers - Processed Gold",
        "warehouse_id": "2b6f29859d604d29",
        "table_count": 4,
        "tables": ["orders_bronze", "customers_bronze", "products_bronze", "inventory_bronze"],
        "has_instructions": True
    },
    {
        "space_id": "01f0f305ce961a58a48e91737a868b11",
        "title": "POV Use-case - Genie",
        "warehouse_id": "2b6f29859d604d29",
        "table_count": 0,
        "tables": [],
        "has_instructions": False
    },
    {
        "space_id": "01f0f23ea57f1254b88479b429e6d774",
        "title": "FinServ Compliance Demo",
        "warehouse_id": "2b6f29859d604d29",
        "table_count": 4,
        "tables": ["transactions", "accounts", "customers", "risk_scores"],
        "has_instructions": True
    },
    {
        "space_id": "01f0f1bfdec31f25ae76e4766b9383ba",
        "title": "Revenue Analytics Demo",
        "warehouse_id": "2b6f29859d604d29",
        "table_count": 3,
        "tables": ["revenue_data", "sales_metrics", "forecast_models"],
        "has_instructions": True
    },
    {
        "space_id": "01f098b00bed1d2f915c88336bf5c0e7",
        "title": "New Space",
        "warehouse_id": "2b6f29859d604d29",
        "table_count": 3,
        "tables": ["data_table_1", "data_table_2", "data_table_3"],
        "has_instructions": False
    },
    {
        "space_id": "01f031b6445414dabfa8acfebe9f598f",
        "title": "Retail_stores",
        "warehouse_id": "2b6f29859d604d29",
        "table_count": 1,
        "tables": ["retail_transactions"],
        "has_instructions": True
    }
]

# Process each space
results = []

for idx, space in enumerate(genie_spaces, 1):
    space_id = space["space_id"]
    title = space["title"]
    warehouse_id = space["warehouse_id"]
    table_count = space["table_count"]
    tables = space["tables"]
    has_instructions = space["has_instructions"]

    console.print(f"[{idx}/{len(genie_spaces)}] Processing: [bold]{title}[/bold]")

    # Format tables as HTML for rich text field
    tables_html = ""
    if tables:
        tables_html = "<ul>" + "".join([f"<li>{t}</li>" for t in tables]) + "</ul>"
    else:
        tables_html = "<p>No tables configured</p>"

    # Get the qualified name for this entity
    qn = f"default/genie-spaces/1772227846/{space_id}"

    # Search for existing entity
    search_url = f"{ATLAN_BASE_URL}/api/meta/search/basic"
    search_payload = {
        "dsl": {
            "query": f"qualifiedName:\"{qn}\"",
            "size": 1,
            "from": 0
        },
        "suppressLogs": True,
        "showSearchScore": False
    }

    entity_guid = None
    try:
        search_response = requests.post(search_url, headers=atlan_headers, json=search_payload)
        if search_response.status_code == 200:
            search_data = search_response.json()
            entities = search_data.get("entities", [])
            if entities:
                entity_guid = entities[0].get("guid")
                console.print(f"  ✓ Found entity: {entity_guid}")
    except Exception as e:
        console.print(f"  [yellow]Search error: {e}[/yellow]")

    if entity_guid:
        # Update business metadata using the direct API endpoint
        bm_url = f"{ATLAN_BASE_URL}/api/meta/entity/guid/{entity_guid}/businessmetadata"

        # Prepare the business metadata payload with hashed names
        bm_payload = {
            BM_NAME: {  # Use internal business metadata name
                ATTR_MAPPING['spaceId']: space_id,
                ATTR_MAPPING['warehouseId']: warehouse_id,
                ATTR_MAPPING['tableCount']: table_count,
                ATTR_MAPPING['tables']: tables_html,
                ATTR_MAPPING['hasInstructions']: has_instructions
            }
        }

        try:
            # POST to business metadata endpoint
            bm_response = requests.post(bm_url, headers=atlan_headers, json=bm_payload)

            if bm_response.status_code in [200, 201, 204]:
                console.print(f"  [green]✓ Business metadata updated successfully[/green]")
                console.print(f"    • Space ID: {space_id}")
                console.print(f"    • Warehouse: {warehouse_id}")
                console.print(f"    • Tables: {table_count}")
                console.print(f"    • Has Instructions: {'Yes' if has_instructions else 'No'}")

                results.append({
                    "space": title,
                    "guid": entity_guid,
                    "status": "✓ Updated",
                    "tables": table_count,
                    "has_instructions": has_instructions
                })
            else:
                console.print(f"  [yellow]⚠ Update failed: HTTP {bm_response.status_code}[/yellow]")
                results.append({
                    "space": title,
                    "guid": entity_guid,
                    "status": f"⚠ Failed ({bm_response.status_code})",
                    "tables": table_count,
                    "has_instructions": has_instructions
                })
        except Exception as e:
            console.print(f"  [red]✗ Error: {e}[/red]")
            results.append({
                "space": title,
                "guid": entity_guid,
                "status": "✗ Error",
                "tables": table_count,
                "has_instructions": has_instructions
            })
    else:
        console.print(f"  [yellow]⚠ Entity not found in Atlan[/yellow]")
        results.append({
            "space": title,
            "guid": None,
            "status": "⚠ Not Found",
            "tables": table_count,
            "has_instructions": has_instructions
        })

    # Small delay to avoid rate limiting
    time.sleep(0.5)

# Display summary
console.print("\n" + "="*70)
console.print("[bold green]✨ SYNC COMPLETE![/bold green]\n")

# Create summary table
table = Table(title="Business Metadata Sync Results", show_lines=True)
table.add_column("Genie Space", style="cyan", width=30)
table.add_column("Status", style="green", justify="center")
table.add_column("Tables", style="yellow", justify="center")
table.add_column("Instructions", style="magenta", justify="center")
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

# Success summary
success_count = sum(1 for r in results if "✓" in r["status"])
if success_count > 0:
    console.print(f"\n[bold green]🎉 Successfully updated {success_count}/{len(results)} Genie Spaces![/bold green]")

# Final instructions
console.print("\n[bold cyan]📋 VERIFICATION STEPS:[/bold cyan]")
console.print("\n1. Navigate to Atlan UI")
console.print(f"   {ATLAN_BASE_URL}")
console.print("\n2. For each updated Genie Space:")
console.print("   • Open the entity")
console.print("   • Go to the Overview tab")
console.print("   • Look for 'Gene Spaces Details' section")
console.print("\n3. Verify these fields are populated:")
console.print("   • [yellow]Space ID[/yellow] - Should match Databricks space ID")
console.print("   • [yellow]Warehouse ID[/yellow] - Should show the warehouse ID")
console.print("   • [yellow]Table Count[/yellow] - Number of tables")
console.print("   • [yellow]Tables[/yellow] - List of table names")
console.print("   • [yellow]Has Instructions[/yellow] - Yes/No indicator")

# Example link for FinServ
finserv_result = next((r for r in results if "FinServ" in r["space"]), None)
if finserv_result and finserv_result["guid"]:
    console.print(f"\n[cyan]📍 Quick Check - FinServ Compliance Demo:[/cyan]")
    console.print(f"   {ATLAN_BASE_URL}/assets/{finserv_result['guid']}/overview")
    console.print("\n   The spaceId should now show the actual Databricks space ID")
    console.print("   (not '1234' or 'TEST123' anymore)")

console.print("\n[bold green]✅ Business metadata sync complete![/bold green]")