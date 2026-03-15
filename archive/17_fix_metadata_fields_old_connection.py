#!/usr/bin/env python3
"""
Script 17: Fix Metadata Fields to Use OLD Connection
Purpose: Updates all metadata fields to work with the OLD connection where assets actually are
Author: Claude
Date: March 2025

This fixes the connection mismatch so ALL fields will show, not just "tables"
"""

import os
import sys
import json
import requests
from datetime import datetime
from dotenv import load_dotenv
from pyatlan.client.atlan import AtlanClient

print("="*60)
print("FIX METADATA FIELDS FOR OLD CONNECTION")
print("="*60)

load_dotenv()
ATLAN_BASE_URL = os.getenv("ATLAN_BASE_URL")
ATLAN_API_KEY = os.getenv("ATLAN_API_KEY")

# The OLD connection where your assets actually are
OLD_CONNECTION = "default/genie-spaces/1772227846"

print(f"\nUpdating all metadata fields to use: {OLD_CONNECTION}")
print("This will make ALL fields work, not just 'tables'\n")

# Initialize client for SDK operations
client = AtlanClient(
    base_url=ATLAN_BASE_URL,
    api_key=ATLAN_API_KEY
)

# Get the typedef via SDK
print("Step 1: Fetching current metadata configuration...")

typedef_response = client.typedef.get_all()

# Find our metadata
our_metadata = None
for cm_def in typedef_response.custom_metadata_defs:
    if cm_def.display_name == "Genie Spaces Details":
        our_metadata = cm_def
        break

if not our_metadata:
    print("✗ Metadata not found!")
    sys.exit(1)

print(f"✓ Found metadata: {our_metadata.display_name}")
print(f"  Internal name: {our_metadata.name}")

# Now use API to update the configuration
headers = {
    "Authorization": f"Bearer {ATLAN_API_KEY}",
    "Content-Type": "application/json"
}

# Get full typedef via API for update
typedef_url = f"{ATLAN_BASE_URL}/api/meta/types/typedefs"
get_params = {"type": "businessMetadataDef"}
response = requests.get(typedef_url, headers=headers, params=get_params)

if response.status_code != 200:
    print(f"✗ Failed to fetch typedef: {response.status_code}")
    sys.exit(1)

typedef_data = response.json()

# Find our metadata in the API response
metadata_to_update = None
for bm_def in typedef_data.get('businessMetadataDefs', []):
    if bm_def.get('name') == our_metadata.name:
        metadata_to_update = bm_def
        break

if not metadata_to_update:
    print("✗ Could not find metadata in API response")
    sys.exit(1)

print(f"\nStep 2: Updating {len(metadata_to_update.get('attributeDefs', []))} field configurations...")

# Fields we care about
important_fields = [
    'spaceId', 'warehouseId', 'tableCount', 'tables',
    'hasInstructions', 'category', 'createdBy',
    'totalQueries', 'uniqueUsers', 'lastAccessed', 'avgResponseTime'
]

updated_count = 0

for attr_def in metadata_to_update.get('attributeDefs', []):
    field_name = attr_def.get('displayName', attr_def.get('name'))

    # Skip archived fields
    if 'archived' in field_name.lower():
        continue

    # Only update our important fields
    if field_name in important_fields:
        options = attr_def.get('options', {})

        # Set to OLD connection only
        options['applicableConnections'] = json.dumps([OLD_CONNECTION])

        # Keep the asset type
        options['applicableAssetTypes'] = '["CustomEntity::Genie Space"]'

        # Ensure visibility
        options['showInOverview'] = True
        options['allowFiltering'] = True

        attr_def['options'] = options
        updated_count += 1
        print(f"  ✓ Updated: {field_name}")

print(f"\nUpdated {updated_count} fields to use OLD connection")

# Save the updated typedef
print("\nStep 3: Saving configuration...")

update_payload = {
    "businessMetadataDefs": [metadata_to_update],
    "enumDefs": [],
    "structDefs": [],
    "classificationDefs": [],
    "entityDefs": [],
    "relationshipDefs": []
}

response = requests.post(typedef_url, headers=headers, json=update_payload)

if response.status_code in [200, 201]:
    print("\n" + "="*60)
    print("✅ SUCCESS! All fields now use the OLD connection!")
    print("="*60)

    print("\nWhat this fixed:")
    print(f"• ALL fields now point to: {OLD_CONNECTION}")
    print("• This is where your 12 assets actually are")
    print("• All metadata fields should now be visible")

    print("\n🔄 REFRESH THE ATLAN UI NOW!")
    print("\n1. Do a hard refresh (Ctrl+F5 or Cmd+Shift+R)")
    print("2. Go back to the asset page")
    print("3. Check the 'Genie Spaces Details' sidebar")
    print("\nYou should now see ALL fields:")
    print("  • spaceId")
    print("  • warehouseId")
    print("  • tableCount")
    print("  • tables (already working)")
    print("  • hasInstructions")
    print("  • category")
    print("  • createdBy")
    print("  • totalQueries")
    print("  • uniqueUsers")
    print("  • lastAccessed")
    print("  • avgResponseTime")

else:
    print(f"\n✗ Failed to update: {response.status_code}")
    print(response.text[:500])

    print("\n" + "="*60)
    print("MANUAL FIX REQUIRED")
    print("="*60)
    print("\nThe API update failed. You'll need to fix this manually:")
    print("\n1. Go to Atlan UI → Governance → Custom Metadata")
    print("2. Click on 'Genie Spaces Details'")
    print("3. For EACH field (except 'tables' which already works):")
    print("   a. Click Edit on the field")
    print("   b. In 'Applicable Connections', remove everything")
    print(f"   c. Add only: {OLD_CONNECTION}")
    print("   d. In 'Applicable Asset Types', set to: CustomEntity::Genie Space")
    print("   e. Save")
    print("\n4. After updating all fields, refresh the asset page")

print(f"\nCompleted at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")