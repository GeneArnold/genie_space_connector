#!/usr/bin/env python3
"""
Delete and recreate Genie Spaces Details v2 with proper restrictions
"""

import os
import sys
import json
import time
from dotenv import load_dotenv
from pyatlan.client.atlan import AtlanClient
from pyatlan.model.typedef import AttributeDef, CustomMetadataDef
from pyatlan.model.enums import AtlanCustomAttributePrimitiveType

load_dotenv()

ATLAN_BASE_URL = os.getenv("ATLAN_BASE_URL", "https://partner-sandbox.atlan.com")
ATLAN_API_KEY = os.getenv("ATLAN_API_KEY")

if not ATLAN_API_KEY:
    print("❌ Missing ATLAN_API_KEY")
    sys.exit(1)

CONNECTION_QN = "default/databricks-genie-spaces-v2/1772758406"
METADATA_SET_NAME = "Genie Spaces Details v3"  # Creating v3 since we can't delete v2

print("="*70)
print("DELETE AND RECREATE METADATA V2")
print("="*70)

client = AtlanClient(
    base_url=ATLAN_BASE_URL,
    api_key=ATLAN_API_KEY
)

# Step 1: Find and delete existing v2 metadata
print("\n🔍 Finding existing v2 metadata...")
typedef_response = client.typedef.get_all()

old_internal_name = None
for cm_def in typedef_response.custom_metadata_defs:
    if cm_def.display_name == METADATA_SET_NAME:
        old_internal_name = cm_def.name
        print(f"✅ Found existing: {old_internal_name}")

        print("  ⚠️ Cannot delete via API - will create new version")
        print("  Note: You may need to manually delete the old one in UI")
        break

# Wait a bit for deletion to propagate
print("\n⏳ Waiting 3 seconds...")
time.sleep(3)

# Step 2: Create new metadata with proper restrictions
print(f"\n📋 Creating new '{METADATA_SET_NAME}' with restrictions...")

# Create the metadata definition
cm_def = CustomMetadataDef.create(display_name=METADATA_SET_NAME)

# CRITICAL: Set options at the CustomMetadataDef level for applicability
cm_def.options = {
    "applicableEntityTypes": '["CustomEntity"]',  # Only CustomEntity assets
    "logoType": "emoji",
    "emoji": "✨",
    "locked": "false"
}

print("  Adding 11 field definitions with restrictions...")

# Define fields with proper types and restrictions
fields = [
    ("spaceId", "STRING", "Unique Genie Space identifier"),
    ("warehouseId", "STRING", "SQL Warehouse ID"),
    ("tableCount", "INTEGER", "Number of tables used"),
    ("tables", "STRING", "List of table names (JSON)"),
    ("hasInstructions", "BOOLEAN", "Has business rules configured"),
    ("category", "STRING", "Business category"),
    ("createdBy", "STRING", "Space creator"),
    ("totalQueries", "INTEGER", "Total query count"),
    ("uniqueUsers", "INTEGER", "Unique user count"),
    ("lastAccessed", "DATE", "Last access timestamp"),
    ("avgResponseTime", "INTEGER", "Average response time (ms)")
]

attribute_defs = []
for field_name, field_type, description in fields:
    print(f"    {field_name} ({field_type})")

    if field_type == "STRING":
        attr_type = AtlanCustomAttributePrimitiveType.STRING
    elif field_type == "INTEGER":
        attr_type = AtlanCustomAttributePrimitiveType.INTEGER
    elif field_type == "BOOLEAN":
        attr_type = AtlanCustomAttributePrimitiveType.BOOLEAN
    elif field_type == "DATE":
        attr_type = AtlanCustomAttributePrimitiveType.DATE
    else:
        attr_type = AtlanCustomAttributePrimitiveType.STRING

    # AttributeDef needs client parameter in newer API version
    try:
        # Try with client first
        attr = AttributeDef.create(
            client=client,
            display_name=field_name,
            attribute_type=attr_type,
            multi_valued=False
        )
    except TypeError:
        # Fall back to without client
        attr = AttributeDef.create(
            display_name=field_name,
            attribute_type=attr_type,
            multi_valued=False
        )
    attr.description = description

    # Add field-level options (but main restriction is at metadata level)
    attr.options = {
        "customMetadataVersion": "v2",
        "allowSearch": "false",
        "allowFiltering": "true",
        "showInOverview": "true"
    }

    # Add maxStrLength for string fields
    if field_type == "STRING":
        attr.options["maxStrLength"] = "100000000"

    attribute_defs.append(attr)

cm_def.attribute_defs = attribute_defs

# Step 3: Create the metadata
print("\n🚀 Creating metadata in Atlan...")
try:
    response = client.typedef.create(cm_def)
    print("✅ SUCCESS! Metadata created!")

    if response.custom_metadata_defs:
        created_def = response.custom_metadata_defs[0]
        new_internal_name = created_def.name

        print(f"\n📊 New Metadata Details:")
        print(f"  Display Name: {METADATA_SET_NAME}")
        print(f"  Internal Name: {new_internal_name}")
        print(f"  Applicable to: CustomEntity only")

        # Save new mapping
        field_mapping = {
            "metadata_set_name": new_internal_name,
            "metadata_set_display_name": METADATA_SET_NAME,
            "connection_qn": CONNECTION_QN,
            "simple_mapping": {}
        }

        for attr in created_def.attribute_defs:
            field_mapping["simple_mapping"][attr.display_name] = attr.name

        with open("metadata_v3_field_mapping.json", "w") as f:
            json.dump(field_mapping, f, indent=2)

        print(f"\n💾 Saved field mappings to metadata_v3_field_mapping.json")
        print(f"  Old internal name: {old_internal_name}")
        print(f"  New internal name: {new_internal_name}")

        if old_internal_name != new_internal_name:
            print("\n⚠️ IMPORTANT: Internal name has changed!")
            print("  The sync script will use the new name from the mapping file")

except Exception as e:
    print(f"❌ Error creating metadata: {e}")

print("\n" + "="*70)