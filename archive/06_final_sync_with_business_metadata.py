#!/usr/bin/env python3
"""
Final Genie Spaces to Atlan sync with WORKING business metadata
Uses the correct hashed attribute names and direct API calls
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
DATABRICKS_HOST = os.getenv("DATABRICKS_HOST")
DATABRICKS_TOKEN = os.getenv("DATABRICKS_TOKEN")
ATLAN_BASE_URL = os.getenv("ATLAN_BASE_URL")
ATLAN_API_KEY = os.getenv("ATLAN_API_KEY")

# Load the hashed names mapping
with open('hashed_names_mapping.json', 'r') as f:
    mapping_data = json.load(f)

BM_NAME = mapping_data['business_metadata_name']  # nTLJOfek3qpCsHpuEtucDI
ATTR_MAPPING = mapping_data['attribute_mapping']

# Headers for both APIs
databricks_headers = {
    "Authorization": f"Bearer {DATABRICKS_TOKEN}",
    "Content-Type": "application/json"
}

atlan_headers = {
    "Authorization": f"Bearer {ATLAN_API_KEY}",
    "Content-Type": "application/json"
}

console.print("[bold cyan]FINAL Genie Spaces → Atlan Sync[/bold cyan]")
console.print("[yellow]Using hashed attribute names for business metadata[/yellow]\n")

# Step 1: Fetch Genie Spaces from Databricks
console.print("[cyan]Fetching Genie Spaces from Databricks...[/cyan]")
spaces_url = f"{DATABRICKS_HOST}/api/2.0/genie/spaces"

try:
    response = requests.get(spaces_url, headers=databricks_headers)
    response.raise_for_status()
    spaces_data = response.json()
    spaces = spaces_data.get("spaces", [])
    console.print(f"✓ Found {len(spaces)} Genie Spaces\n")
except Exception as e:
    console.print(f"[red]Error fetching spaces: {e}[/red]")
    exit(1)

# Process each space
results = []

for idx, space in enumerate(spaces, 1):
    space_id = space.get("id")
    title = space.get("title", "Untitled Space")
    warehouse_id = space.get("warehouse_id", "")
    description = space.get("description", "")

    console.print(f"[{idx}/{len(spaces)}] Processing: {title}")

    # Parse the detailed metadata
    tables = []
    sample_questions = []
    business_instructions = ""
    has_instructions = False

    serialized = space.get("serialized_space", {})
    if isinstance(serialized, str):
        try:
            serialized = json.loads(serialized)
        except:
            serialized = {}

    # Extract tables
    datasets = serialized.get("datasets", [])
    for dataset in datasets:
        dataset_data = dataset.get("dataset", {})
        if dataset_data:
            # Try multiple possible keys for table name
            table_name = (dataset_data.get('identifier') or
                         dataset_data.get('name') or
                         dataset_data.get('table') or
                         dataset_data.get('table_name'))
            if table_name:
                tables.append(table_name)

    # Extract sample questions
    start_examples = serialized.get("genie_config", {}).get("start_examples", [])
    if start_examples:
        sample_questions = [q.get("question", "") for q in start_examples if q.get("question")]

    # Extract business instructions
    instructions = serialized.get("genie_config", {}).get("instructions", {})
    if instructions:
        business_instructions = (instructions.get("business_instructions") or
                                instructions.get("instructions") or "")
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
                results.append({
                    "space": title,
                    "guid": entity_guid,
                    "status": "updated",
                    "tables": len(tables),
                    "has_instructions": has_instructions
                })
            else:
                console.print(f"  [yellow]Failed to update business metadata: {bm_response.status_code}[/yellow]")
                results.append({
                    "space": title,
                    "guid": entity_guid,
                    "status": "metadata_failed",
                    "tables": len(tables),
                    "has_instructions": has_instructions
                })
        except Exception as e:
            console.print(f"  [yellow]Error updating business metadata: {e}[/yellow]")
            results.append({
                "space": title,
                "guid": entity_guid,
                "status": "error",
                "tables": len(tables),
                "has_instructions": has_instructions
            })
    else:
        console.print(f"  [yellow]Entity not found, would need to create it first[/yellow]")
        results.append({
            "space": title,
            "guid": None,
            "status": "not_found",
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
    status_style = "green" if result["status"] == "updated" else "yellow"
    table.add_row(
        result["space"],
        f"[{status_style}]{result['status']}[/{status_style}]",
        str(result["tables"]),
        "✓" if result["has_instructions"] else "✗",
        result["guid"][:12] + "..." if result["guid"] else "N/A"
    )

console.print(table)

# Final instructions
console.print("\n[bold cyan]NEXT STEPS:[/bold cyan]")
console.print("1. Check the Atlan UI to verify the custom metadata is visible")
console.print("2. Look for 'Gene Spaces Details' section in each entity's Overview tab")
console.print("3. Verify the spaceId, warehouseId, tableCount, and tables fields")
console.print(f"\n[yellow]Atlan URL:[/yellow] {ATLAN_BASE_URL}")
console.print("\n[green]The custom metadata should now be visible in the UI![/green]")