#!/usr/bin/env python3
"""
Script 22: Export Genie Spaces to CSV for Atlan Import
Purpose: Creates CSV files for importing Genie Spaces via Atlan's Asset Import feature
Author: Claude
Date: March 2025

Based on: https://solutions.atlan.com/asset-import/
This approach may work better than API for custom metadata!
"""

import os
import csv
import json
from datetime import datetime
from pathlib import Path

print("="*60)
print("EXPORT GENIE SPACES TO CSV FOR IMPORT")
print("="*60)

# Create output directory
output_dir = Path("csv_import")
output_dir.mkdir(exist_ok=True)

# Load mock data
print("\nLoading Genie Spaces data...")

# Load the full mock data file
mock_file = Path("genie_spaces_full_mock_data.json")
if mock_file.exists():
    with open(mock_file, 'r') as f:
        genie_spaces = json.load(f)
    print(f"✓ Loaded {len(genie_spaces)} Genie Spaces")
else:
    print("✗ Mock data file not found, using sample data")
    genie_spaces = [
        {
            "title": "FinServ Compliance Demo",
            "space_id": "01f0f23ea57f1254b88479b429e6d774",
            "warehouse_id": "2b6f29859d604d29",
            "description": "Financial services compliance analytics with ML-powered risk scoring",
            "category": "Finance",
            "table_count": 5,
            "tables": ["transactions", "accounts", "customers", "risk_scores", "compliance_rules"],
            "has_instructions": True,
            "created_by": "compliance-team",
            "usage_metrics": {
                "total_queries": 1847,
                "unique_users": 23,
                "avg_response_time_ms": 450,
                "last_accessed": "2024-03-05"
            }
        }
    ]

# Create CONNECTION CSV
print("\n1. Creating connection.csv...")

connection_csv = output_dir / "connection.csv"
with open(connection_csv, 'w', newline='') as f:
    writer = csv.writer(f)

    # Headers for Connection
    writer.writerow([
        "typeName",
        "name",
        "connectorName",
        "qualifiedName",
        "description",
        "icon"
    ])

    # Connection row
    writer.writerow([
        "Connection",
        "Databricks Genie Spaces",
        "databricks-genie-spaces",
        "default/databricks-genie-spaces/1772737488371",
        "AI-powered analytics workspaces from Databricks",
        "https://unpkg.com/ionicons@7.1.0/dist/svg/sparkles-outline.svg"
    ])

print(f"✓ Created {connection_csv}")

# Create ASSETS CSV (CustomEntity)
print("\n2. Creating genie_spaces_assets.csv...")

assets_csv = output_dir / "genie_spaces_assets.csv"
with open(assets_csv, 'w', newline='') as f:
    writer = csv.writer(f)

    # Headers for CustomEntity assets
    # Including custom metadata columns with proper format
    headers = [
        "typeName",
        "name",
        "qualifiedName",
        "connectionQualifiedName",
        "connectorName",
        "subType",  # This makes it show as "Genie Space" instead of "Custom"
        "userDescription",
        "readme",
        # Custom metadata fields - using the format: customMetadata.{setName}.{fieldName}
        "customMetadata.Genie Spaces Details.spaceId",
        "customMetadata.Genie Spaces Details.warehouseId",
        "customMetadata.Genie Spaces Details.category",
        "customMetadata.Genie Spaces Details.tableCount",
        "customMetadata.Genie Spaces Details.tables",
        "customMetadata.Genie Spaces Details.hasInstructions",
        "customMetadata.Genie Spaces Details.createdBy",
        "customMetadata.Genie Spaces Details.totalQueries",
        "customMetadata.Genie Spaces Details.uniqueUsers",
        "customMetadata.Genie Spaces Details.lastAccessed",
        "customMetadata.Genie Spaces Details.avgResponseTime"
    ]
    writer.writerow(headers)

    # Write each Genie Space as a row
    connection_qn = "default/databricks-genie-spaces/1772737488371"

    for space in genie_spaces:
        space_id = space.get('space_id', '')
        title = space.get('title', 'Unknown Space')
        description = space.get('description', '')

        # Generate qualified name
        entity_qn = f"{connection_qn}/{space_id}"

        # Get usage metrics
        usage = space.get('usage_metrics', {})

        # Format tables as HTML list for rich text field
        tables_raw = space.get('tables', [])
        tables = []

        # Handle tables that might be dicts or strings
        for t in tables_raw:
            if isinstance(t, dict):
                tables.append(t.get('name', str(t)))
            else:
                tables.append(str(t))

        if tables:
            tables_html = "<ul>" + "".join([f"<li>{t}</li>" for t in tables[:10]]) + "</ul>"
        else:
            tables_html = ""

        # Generate README content
        readme = f"""# {title}

## Overview
{description}

**Space ID:** {space_id}
**Warehouse:** {space.get('warehouse_id', 'N/A')}
**Category:** {space.get('category', 'General')}

## Data Sources ({space.get('table_count', 0)} tables)
{', '.join(tables[:5])}{'...' if len(tables) > 5 else ''}

## Usage Metrics
- Total Queries: {usage.get('total_queries', 0)}
- Unique Users: {usage.get('unique_users', 0)}
- Avg Response Time: {usage.get('avg_response_time_ms', 0)}ms
- Last Accessed: {usage.get('last_accessed', 'N/A')}
"""

        # Write the row
        writer.writerow([
            "CustomEntity",  # typeName
            title,  # name
            entity_qn,  # qualifiedName
            connection_qn,  # connectionQualifiedName
            "databricks-genie-spaces",  # connectorName
            "Genie Space",  # subType - IMPORTANT!
            description,  # userDescription
            readme,  # readme
            # Custom metadata values
            space_id,  # spaceId
            space.get('warehouse_id', ''),  # warehouseId
            space.get('category', ''),  # category
            space.get('table_count', 0),  # tableCount
            tables_html,  # tables (as HTML)
            space.get('has_instructions', False),  # hasInstructions
            space.get('created_by', ''),  # createdBy
            usage.get('total_queries', 0),  # totalQueries
            usage.get('unique_users', 0),  # uniqueUsers
            usage.get('last_accessed', ''),  # lastAccessed
            usage.get('avg_response_time_ms', 0)  # avgResponseTime
        ])

print(f"✓ Created {assets_csv} with {len(genie_spaces)} assets")

# Create GLOSSARY example (optional - shows how to link glossary terms)
print("\n3. Creating genie_glossary.csv (optional)...")

glossary_csv = output_dir / "genie_glossary.csv"
with open(glossary_csv, 'w', newline='') as f:
    writer = csv.writer(f)

    # Glossary headers
    writer.writerow([
        "typeName",
        "name",
        "qualifiedName",
        "glossaryQualifiedName",
        "shortDescription",
        "longDescription"
    ])

    # Add some glossary terms related to Genie Spaces
    terms = [
        ("Genie Space", "A Databricks AI-powered analytics workspace",
         "Genie Spaces enable natural language queries across connected data sources using AI"),
        ("Warehouse", "SQL compute resource in Databricks",
         "A warehouse provides the compute power for executing SQL queries in Genie Spaces"),
        ("Natural Language Query", "Question asked in plain English",
         "Users can ask questions in plain language and Genie converts them to SQL")
    ]

    for term_name, short_desc, long_desc in terms:
        writer.writerow([
            "AtlasGlossaryTerm",
            term_name,
            f"default/glossary/genie-glossary/{term_name.lower().replace(' ', '-')}",
            "default/glossary/genie-glossary",
            short_desc,
            long_desc
        ])

print(f"✓ Created {glossary_csv}")

# Create import instructions
print("\n4. Creating import_instructions.md...")

instructions = output_dir / "IMPORT_INSTRUCTIONS.md"
with open(instructions, 'w') as f:
    f.write("""# CSV Import Instructions for Genie Spaces

## Files Created
1. `connection.csv` - The Databricks Genie Spaces connection
2. `genie_spaces_assets.csv` - All Genie Space assets with metadata
3. `genie_glossary.csv` - Optional glossary terms

## How to Import

### Method 1: Asset Import UI
1. Go to Atlan UI → **Discovery** → **Asset Import**
2. Click **"New Import"**
3. Upload the CSV files in this order:
   - First: `connection.csv`
   - Then: `genie_spaces_assets.csv`
4. Review the preview
5. Click **Import**

### Method 2: Bulk Import
1. Combine all CSVs into a ZIP file
2. Go to **Asset Import**
3. Upload the ZIP file
4. Review and import

## Important Notes

- The `subType` field is set to "Genie Space" so assets display correctly
- Custom metadata fields use the format: `customMetadata.{SetName}.{FieldName}`
- The connection must exist before importing assets
- READMEs are included in Markdown format
- HTML is supported in the tables field

## Advantages of CSV Import

1. **Bypasses API limitations** with CustomEntity metadata
2. **Bulk operations** are faster
3. **Easy to modify** - just edit the CSV
4. **Version control** - track changes in Git
5. **Shareable** - send CSVs to other teams

## Troubleshooting

If metadata doesn't show:
1. Check that "Genie Spaces Details" metadata exists in Governance
2. Ensure field names match exactly (case-sensitive)
3. Verify the connection QN matches

## Re-importing

To update existing assets:
1. Use the same `qualifiedName` values
2. Atlan will update instead of creating duplicates
3. Only include changed fields to speed up import
""")

print(f"✓ Created {instructions}")

print("\n" + "="*60)
print("✅ CSV EXPORT COMPLETE!")
print("="*60)

print(f"\nFiles created in: {output_dir}/")
print("\n1. connection.csv - Import this FIRST")
print("2. genie_spaces_assets.csv - Import this SECOND")
print("3. genie_glossary.csv - Optional glossary terms")
print("4. IMPORT_INSTRUCTIONS.md - Step-by-step guide")

print("\n🚀 NEXT STEPS:")
print("1. Go to Atlan UI → Discovery → Asset Import")
print("2. Click 'New Import'")
print("3. Upload the CSV files")
print("4. Review and import")

print("\n💡 Why CSV might work better:")
print("• Bypasses potential API issues with CustomEntity")
print("• Atlan's importer handles metadata differently")
print("• Proven method for bulk asset creation")
print("• Easier to troubleshoot and modify")

print(f"\nCompleted at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")