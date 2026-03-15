#!/usr/bin/env python3
"""
Create Genie Spaces Details v2 Metadata Set
Creates properly restricted custom metadata for our Genie Spaces

This script creates:
1. Custom metadata set "Genie Spaces Details v2"
2. All 11 fields with correct types
3. Proper restrictions to our v2 connection and CustomEntity assets

Author: Gene & Claude
Date: March 2025
"""

import os
import sys
import json
import time
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv
from pyatlan.client.atlan import AtlanClient
from pyatlan.model.typedef import AttributeDef, CustomMetadataDef
from pyatlan.model.enums import AtlanCustomAttributePrimitiveType

# Load environment
load_dotenv()

ATLAN_BASE_URL = os.getenv("ATLAN_BASE_URL", "https://partner-sandbox.atlan.com")
ATLAN_API_KEY = os.getenv("ATLAN_API_KEY")

if not ATLAN_API_KEY:
    print("❌ Missing ATLAN_API_KEY in .env file")
    sys.exit(1)

# Our v2 connection details
CONNECTION_QN = "default/databricks-genie-spaces-v2/1772758406"
METADATA_SET_NAME = "Genie Spaces Details v2"

print("="*70)
print("CREATE GENIE SPACES DETAILS V2 METADATA")
print("="*70)
print(f"Target: {ATLAN_BASE_URL}")
print(f"Connection: {CONNECTION_QN}")
print()

# Initialize client
print("🔌 Connecting to Atlan...")
client = AtlanClient(
    base_url=ATLAN_BASE_URL,
    api_key=ATLAN_API_KEY
)
print("✅ Connected\n")

# ============================================================================
# CREATE METADATA STRUCTURE WITH ALL 11 FIELDS
# ============================================================================
print(f"📋 Creating metadata set: {METADATA_SET_NAME}")
print("This will include all 11 fields with proper restrictions\n")

# Create the metadata definition
cm_def = CustomMetadataDef.create(display_name=METADATA_SET_NAME)

# Define common options for ALL fields
# CRITICAL: These restrictions ensure metadata ONLY appears on our Genie Spaces!
common_options = {
    "applicableConnections": f'["{CONNECTION_QN}"]',  # ONLY our v2 connection
    "applicableAssetTypes": '["CustomEntity"]',       # ONLY CustomEntity type
    "customMetadataVersion": "v2",
    "allowSearch": "false",
    "allowFiltering": "true",
    "showInOverview": "true",
    "maxStrLength": "100000000"  # For string fields
}

# Define all 11 fields with proper types
print("Adding field definitions:")

# 1. Space ID - The unique identifier
print("  1. spaceId (STRING)")
attr1 = AttributeDef.create(
    display_name="spaceId",
    attribute_type=AtlanCustomAttributePrimitiveType.STRING,
    multi_valued=False
)
attr1.description = "Unique Genie Space identifier"
attr1.options = common_options.copy()

# 2. Warehouse ID - The compute warehouse
print("  2. warehouseId (STRING)")
attr2 = AttributeDef.create(
    display_name="warehouseId",
    attribute_type=AtlanCustomAttributePrimitiveType.STRING,
    multi_valued=False
)
attr2.description = "SQL Warehouse ID"
attr2.options = common_options.copy()

# 3. Table Count - Number of tables
print("  3. tableCount (INTEGER)")
attr3 = AttributeDef.create(
    display_name="tableCount",
    attribute_type=AtlanCustomAttributePrimitiveType.INTEGER,
    multi_valued=False
)
attr3.description = "Number of tables used"
attr3.options = {k: v for k, v in common_options.items() if k != "maxStrLength"}

# 4. Tables - JSON list of table names
print("  4. tables (STRING - JSON)")
attr4 = AttributeDef.create(
    display_name="tables",
    attribute_type=AtlanCustomAttributePrimitiveType.STRING,
    multi_valued=False
)
attr4.description = "List of table names (JSON)"
attr4.options = common_options.copy()

# 5. Has Instructions - Boolean flag
print("  5. hasInstructions (BOOLEAN)")
attr5 = AttributeDef.create(
    display_name="hasInstructions",
    attribute_type=AtlanCustomAttributePrimitiveType.BOOLEAN,
    multi_valued=False
)
attr5.description = "Has business rules configured"
attr5.options = {k: v for k, v in common_options.items() if k != "maxStrLength"}

# 6. Category - Classification
print("  6. category (STRING)")
attr6 = AttributeDef.create(
    display_name="category",
    attribute_type=AtlanCustomAttributePrimitiveType.STRING,
    multi_valued=False
)
attr6.description = "Business category"
attr6.options = common_options.copy()

# 7. Created By - Owner/creator
print("  7. createdBy (STRING)")
attr7 = AttributeDef.create(
    display_name="createdBy",
    attribute_type=AtlanCustomAttributePrimitiveType.STRING,
    multi_valued=False
)
attr7.description = "Space creator"
attr7.options = common_options.copy()

# 8. Total Queries - Usage metric
print("  8. totalQueries (INTEGER)")
attr8 = AttributeDef.create(
    display_name="totalQueries",
    attribute_type=AtlanCustomAttributePrimitiveType.INTEGER,
    multi_valued=False
)
attr8.description = "Total query count"
attr8.options = {k: v for k, v in common_options.items() if k != "maxStrLength"}

# 9. Unique Users - Usage metric
print("  9. uniqueUsers (INTEGER)")
attr9 = AttributeDef.create(
    display_name="uniqueUsers",
    attribute_type=AtlanCustomAttributePrimitiveType.INTEGER,
    multi_valued=False
)
attr9.description = "Unique user count"
attr9.options = {k: v for k, v in common_options.items() if k != "maxStrLength"}

# 10. Last Accessed - Date field
print("  10. lastAccessed (DATE)")
attr10 = AttributeDef.create(
    display_name="lastAccessed",
    attribute_type=AtlanCustomAttributePrimitiveType.DATE,
    multi_valued=False
)
attr10.description = "Last access timestamp"
attr10.options = {k: v for k, v in common_options.items() if k != "maxStrLength"}

# 11. Average Response Time - Performance metric
print("  11. avgResponseTime (INTEGER)")
attr11 = AttributeDef.create(
    display_name="avgResponseTime",
    attribute_type=AtlanCustomAttributePrimitiveType.INTEGER,
    multi_valued=False
)
attr11.description = "Average response time (ms)"
attr11.options = {k: v for k, v in common_options.items() if k != "maxStrLength"}

# Add all fields to the metadata definition
cm_def.attribute_defs = [
    attr1, attr2, attr3, attr4, attr5, attr6,
    attr7, attr8, attr9, attr10, attr11
]

# Set icon for the metadata set
cm_def.options = CustomMetadataDef.Options.with_logo_as_emoji(
    emoji="✨",
    locked=False
)

# ============================================================================
# CREATE THE METADATA IN ATLAN
# ============================================================================
print("\n🚀 Creating metadata structure in Atlan...")

try:
    response = client.typedef.create(cm_def)
    print(f"✅ SUCCESS! Created '{METADATA_SET_NAME}' with 11 fields!")

    # Get the created metadata info
    if response.custom_metadata_defs:
        created_def = response.custom_metadata_defs[0]
        internal_name = created_def.name

        print(f"\n📊 Metadata Details:")
        print(f"  Display Name: {METADATA_SET_NAME}")
        print(f"  Internal Name: {internal_name}")
        print(f"  Restricted to Connection: {CONNECTION_QN}")
        print(f"  Restricted to Asset Type: CustomEntity")

        # Save field mappings for the sync script
        field_mapping = {
            "metadata_set_name": internal_name,
            "metadata_set_display_name": METADATA_SET_NAME,
            "connection_qn": CONNECTION_QN,
            "simple_mapping": {}
        }

        print(f"\n📝 Field Mappings:")
        for attr in created_def.attribute_defs:
            display = attr.display_name
            internal = attr.name
            field_mapping["simple_mapping"][display] = internal
            print(f"  {display} → {internal}")

        # Save to file
        mapping_file = "metadata_v2_field_mapping.json"
        with open(mapping_file, "w") as f:
            json.dump(field_mapping, f, indent=2)

        print(f"\n💾 Saved field mappings to {mapping_file}")

        # Update sync script config
        print("\n🔧 Next Steps:")
        print("1. Update sync_genie_spaces_production.py to use:")
        print(f'   METADATA_SET_NAME = "{METADATA_SET_NAME}"')
        print(f"2. Update field mapping file path to: {mapping_file}")
        print("3. Run the sync again")

except Exception as e:
    print(f"❌ Error creating metadata: {e}")

    # Check if it already exists
    print("\n🔍 Checking if metadata already exists...")
    typedef_response = client.typedef.get_all()

    for cm_def in typedef_response.custom_metadata_defs:
        if cm_def.display_name == METADATA_SET_NAME:
            print(f"✓ Found existing metadata: {cm_def.name}")

            # Save the mapping anyway
            field_mapping = {
                "metadata_set_name": cm_def.name,
                "metadata_set_display_name": METADATA_SET_NAME,
                "connection_qn": CONNECTION_QN,
                "simple_mapping": {}
            }

            for attr in cm_def.attribute_defs:
                field_mapping["simple_mapping"][attr.display_name] = attr.name

            with open("metadata_v2_field_mapping.json", "w") as f:
                json.dump(field_mapping, f, indent=2)

            print(f"💾 Saved existing field mappings")
            break

print("\n" + "="*70)
print("COMPLETE")
print("="*70)

print("\n⚠️ IMPORTANT:")
print("The metadata is now restricted to:")
print(f"  • Connection: {CONNECTION_QN}")
print("  • Asset Type: CustomEntity")
print("\nIt will ONLY appear on Genie Space assets under our v2 connection!")
print("No more IoT device confusion!\n")