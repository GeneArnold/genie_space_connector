#!/usr/bin/env python3
"""
Script 13: Fix Metadata Field Bindings via API
Purpose: Updates all metadata fields to work with both connections
Author: Claude
Date: March 2025

This script bypasses the buggy UI and updates field configurations directly via API
"""

# Standard library imports
import os
import sys
import json
import requests
from datetime import datetime

# Third-party imports
from dotenv import load_dotenv

print("="*60)
print("FIX METADATA FIELD BINDINGS VIA API")
print("="*60)
print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print()

# Load environment variables
load_dotenv()

ATLAN_BASE_URL = os.getenv("ATLAN_BASE_URL")
ATLAN_API_KEY = os.getenv("ATLAN_API_KEY")

if not ATLAN_BASE_URL or not ATLAN_API_KEY:
    print("✗ Missing required environment variables!")
    sys.exit(1)

print(f"✓ Environment loaded")
print(f"  Atlan Instance: {ATLAN_BASE_URL}")

# Connections
OLD_CONNECTION = "default/genie-spaces/1772227846"
NEW_CONNECTION = "default/databricks-genie-spaces/1772737488371"

# The metadata set internal name
METADATA_SET_NAME = "nTLJOfek3qpCsHpuEtucDI"

print("\nObjective: Update all fields to support BOTH connections")
print(f"  OLD: {OLD_CONNECTION} (has 12 assets)")
print(f"  NEW: {NEW_CONNECTION} (has 6 assets)")

# Headers for API calls
headers = {
    "Authorization": f"Bearer {ATLAN_API_KEY}",
    "Content-Type": "application/json"
}

print("\nStep 1: Fetching current metadata configuration...")

# Get current typedef
typedef_url = f"{ATLAN_BASE_URL}/api/meta/types/typedefs"

# First, get the current typedef
get_params = {"type": "businessMetadataDef"}
response = requests.get(typedef_url, headers=headers, params=get_params)

if response.status_code != 200:
    print(f"✗ Failed to fetch typedef: {response.status_code}")
    print(response.text)
    sys.exit(1)

typedef_data = response.json()

# Find our metadata set
our_metadata = None
for bm_def in typedef_data.get('businessMetadataDefs', []):
    if bm_def.get('name') == METADATA_SET_NAME or bm_def.get('displayName') == 'Genie Spaces Details':
        our_metadata = bm_def
        break

if not our_metadata:
    print("✗ Could not find 'Genie Spaces Details' metadata!")
    sys.exit(1)

print(f"✓ Found metadata: {our_metadata.get('displayName')}")
print(f"  Fields to update: {len(our_metadata.get('attributeDefs', []))}")

# Update each field to include both connections
print("\nStep 2: Updating field configurations...")

updated_fields = 0
skipped_fields = 0

for attr_def in our_metadata.get('attributeDefs', []):
    field_name = attr_def.get('displayName', attr_def.get('name'))

    # Skip archived fields
    if 'archived' in field_name.lower():
        skipped_fields += 1
        continue

    # Get current options
    options = attr_def.get('options', {})

    # Update applicable connections to include both
    options['applicableConnections'] = json.dumps([OLD_CONNECTION, NEW_CONNECTION])

    # Keep the CustomEntity::Genie Space asset type
    if 'applicableAssetTypes' not in options or not options['applicableAssetTypes']:
        options['applicableAssetTypes'] = '["CustomEntity::Genie Space"]'

    # Ensure other important settings
    options['showInOverview'] = True
    options['allowFiltering'] = True

    print(f"  ✓ Updated: {field_name}")
    updated_fields += 1

print(f"\nUpdated {updated_fields} fields, skipped {skipped_fields} archived fields")

# Prepare the update payload
print("\nStep 3: Saving updated configuration...")

update_payload = {
    "businessMetadataDefs": [our_metadata],
    "enumDefs": [],
    "structDefs": [],
    "classificationDefs": [],
    "entityDefs": [],
    "relationshipDefs": []
}

# Update the typedef
response = requests.post(typedef_url, headers=headers, json=update_payload)

if response.status_code in [200, 201]:
    print("✅ SUCCESS! Metadata fields have been updated!")

    print("\n" + "="*60)
    print("WHAT THIS FIXED")
    print("="*60)
    print("\n✓ All fields now support BOTH connections:")
    print(f"  • {OLD_CONNECTION} (12 assets)")
    print(f"  • {NEW_CONNECTION} (6 assets)")

    print("\n✓ This means:")
    print("  • Metadata will show on ALL 18 assets")
    print("  • The UI configuration won't get confused")
    print("  • Both old and new assets will display metadata")

    print("\n" + "="*60)
    print("NEXT STEPS")
    print("="*60)
    print("\n1. Go to Atlan UI and refresh the page (Ctrl+F5)")
    print("2. Open any Genie Space asset")
    print("3. Check the 'Genie Spaces Details' tab")
    print("4. All fields should now be visible!")

    print("\nIf metadata still doesn't show immediately:")
    print("  • Wait 1-2 minutes for the changes to propagate")
    print("  • Try clearing browser cache")
    print("  • Re-run script 06 to ensure assets have correct sub_type")

else:
    print(f"✗ Failed to update typedef: {response.status_code}")
    print(response.text)

    # Save the response for debugging
    with open("api_error_response.json", "w") as f:
        json.dump(response.json() if response.text else {"error": "Empty response"}, f, indent=2)
    print("\nError details saved to api_error_response.json")

    print("\n" + "="*60)
    print("ALTERNATIVE SOLUTION")
    print("="*60)
    print("\nSince the API update failed, try this manual approach:")
    print("\n1. Go to Atlan UI → Governance → Custom Metadata")
    print("2. Click 'Genie Spaces Details'")
    print("3. For EACH field (one at a time):")
    print("   a. Click Edit")
    print("   b. Under 'Applicable Connections', clear all")
    print("   c. Add ONLY this connection:")
    print(f"      • {OLD_CONNECTION}")
    print("   d. Save and move to next field")
    print("\nThis will make all fields work with the 12 assets on the old connection.")

print(f"\nCompleted at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")