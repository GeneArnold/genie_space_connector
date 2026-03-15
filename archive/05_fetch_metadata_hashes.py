#!/usr/bin/env python3
"""
Script 5: Fetch Custom Metadata Field Hashes
Purpose: Retrieves the hashed attribute names for custom metadata fields from Atlan
Author: Gene
Date: March 2024

This script fetches the typedef for the Genie Spaces custom metadata and extracts
the hashed attribute names. These hashes are required when setting custom metadata
values via the API.

PREREQUISITES:
1. Custom metadata fields must be created in Atlan UI first
2. The custom metadata set should be named something like "GenieSpaceMetadata"
3. Fields should match our agreed names (spaceId, warehouseId, etc.)

OUTPUT:
Creates metadata_field_mapping.json with field name to hash mappings
"""

# Standard library imports
import os
import sys
import json
from datetime import datetime
from pathlib import Path

# Third-party imports
from dotenv import load_dotenv
from pyatlan.client.atlan import AtlanClient
import requests

print("="*60)
print("DATABRICKS GENIE SPACES - FETCH METADATA HASHES")
print("="*60)
print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print()

# Load environment variables
print("Step 1: Loading environment configuration...")
load_dotenv()

ATLAN_BASE_URL = os.getenv("ATLAN_BASE_URL")
ATLAN_API_KEY = os.getenv("ATLAN_API_KEY")

if not ATLAN_BASE_URL or not ATLAN_API_KEY:
    print("✗ Missing required environment variables!")
    print("  Please ensure .env file contains:")
    print("  - ATLAN_BASE_URL")
    print("  - ATLAN_API_KEY")
    sys.exit(1)

print(f"✓ Environment loaded")
print(f"  Atlan Instance: {ATLAN_BASE_URL}")

# Configuration for the custom metadata set name
# Update this to match what you create in Atlan UI
CUSTOM_METADATA_SET_NAME = "Genie Spaces Details"  # Matches what you created in UI

# Expected field names (what you'll create in Atlan UI)
EXPECTED_FIELDS = [
    "spaceId",
    "warehouseId",
    "category",
    "tableCount",
    "tables",  # Added as Rich Text field
    "hasInstructions",
    "createdBy",
    "totalQueries",
    "uniqueUsers",
    "lastAccessed",
    "avgResponseTime"
]

print(f"\nStep 2: Looking for custom metadata set: {CUSTOM_METADATA_SET_NAME}")
print(f"  Expected fields: {', '.join(EXPECTED_FIELDS)}")

# Initialize Atlan client
print("\nStep 3: Connecting to Atlan...")
try:
    client = AtlanClient(
        base_url=ATLAN_BASE_URL,
        api_key=ATLAN_API_KEY
    )
    print("✓ Connected to Atlan successfully")
except Exception as e:
    print(f"✗ Failed to connect to Atlan: {e}")
    sys.exit(1)

# Fetch typedef for custom metadata
print("\nStep 4: Fetching custom metadata typedef...")

# We need to make a direct API call to get the typedef
headers = {
    "Authorization": f"Bearer {ATLAN_API_KEY}",
    "Content-Type": "application/json"
}

# API endpoint for typedefs
typedef_url = f"{ATLAN_BASE_URL}/api/meta/types/typedefs?type=businessMetadataDef"

try:
    response = requests.get(typedef_url, headers=headers)
    response.raise_for_status()

    typedef_data = response.json()

    # Debug: Show what we got back
    print(f"  Response has {len(typedef_data.get('businessMetadataDefs', []))} business metadata definitions")

    # Debug: Save response for inspection
    with open("typedef_debug.json", "w") as f:
        json.dump(typedef_data, f, indent=2)
    print("  Debug: Full response saved to typedef_debug.json")

    # Find our custom metadata set
    found_metadata = None
    for business_metadata in typedef_data.get('businessMetadataDefs', []):
        # Check both displayName and name
        if (business_metadata.get('displayName') == CUSTOM_METADATA_SET_NAME or
            business_metadata.get('name') == CUSTOM_METADATA_SET_NAME):
            found_metadata = business_metadata
            break

    if not found_metadata:
        print(f"\n✗ Custom metadata set '{CUSTOM_METADATA_SET_NAME}' not found!")
        print("\nAvailable custom metadata sets:")
        for bm in typedef_data.get('businessMetadataDefs', []):
            display = bm.get('displayName', 'No display name')
            name = bm.get('name', 'No name')
            print(f"  • Display: '{display}' | Internal: '{name}'")

        # Try to find a close match
        print("\nLooking for partial matches...")
        for bm in typedef_data.get('businessMetadataDefs', []):
            display = bm.get('displayName', '')
            name = bm.get('name', '')
            if 'genie' in display.lower() or 'genie' in name.lower() or 'space' in display.lower() or 'space' in name.lower():
                print(f"  ➜ Possible match: Display='{display}' | Internal='{name}'")
                found_metadata = bm
                print(f"\n✓ Using closest match: {display}")
                break

        if not found_metadata:
            print("\nPlease:")
            print("1. Create the custom metadata set in Atlan UI first")
            print("2. Update CUSTOM_METADATA_SET_NAME in this script to match")
            sys.exit(1)

    print(f"✓ Found custom metadata set: {found_metadata.get('displayName')}")

    # Extract attribute definitions
    print("\nStep 5: Extracting field mappings...")

    field_mapping = {}
    missing_fields = []

    # Map display names to attribute names (hashed)
    for attr_def in found_metadata.get('attributeDefs', []):
        display_name = attr_def.get('displayName', '')
        attr_name = attr_def.get('name', '')  # This is the hashed name
        attr_type = attr_def.get('typeName', '')

        # Check if this is one of our expected fields
        if display_name in EXPECTED_FIELDS:
            field_mapping[display_name] = {
                "hash": attr_name,
                "type": attr_type,
                "displayName": display_name
            }
            print(f"  ✓ {display_name}: {attr_name} ({attr_type})")

    # Check for missing fields
    for expected_field in EXPECTED_FIELDS:
        if expected_field not in field_mapping:
            missing_fields.append(expected_field)

    if missing_fields:
        print(f"\n⚠ Warning: Some expected fields were not found:")
        for field in missing_fields:
            print(f"  • {field}")
        print("\nThese fields need to be created in Atlan UI")

    # Save the mapping to file
    output_file = Path("metadata_field_mapping.json")

    # Create a simplified mapping for the sync script
    simple_mapping = {
        field_name: info["hash"]
        for field_name, info in field_mapping.items()
    }

    # Save both full and simple mappings
    full_output = {
        "metadata_set_name": found_metadata.get('name'),
        "metadata_set_display_name": found_metadata.get('displayName'),
        "fields": field_mapping,
        "simple_mapping": simple_mapping,
        "fetched_at": datetime.now().isoformat()
    }

    with open(output_file, 'w') as f:
        json.dump(full_output, f, indent=2)

    print(f"\n✓ Saved mapping to {output_file}")

    # Display summary
    print("\n" + "="*60)
    print("FIELD MAPPING SUMMARY")
    print("="*60)
    print(f"Custom Metadata Set: {found_metadata.get('displayName')}")
    print(f"Internal Name: {found_metadata.get('name')}")
    print(f"Fields Mapped: {len(field_mapping)}")
    print(f"Missing Fields: {len(missing_fields)}")
    print(f"Output File: {output_file}")

    if len(field_mapping) > 0:
        print("\n✅ SUCCESS! Field mappings retrieved and saved.")
        print("\nNext steps:")
        print("1. If there are missing fields, create them in Atlan UI")
        print("2. Re-run this script if you add new fields")
        print("3. Run 03_sync_genie_spaces.py to sync with custom metadata")
    else:
        print("\n⚠ No fields were mapped. Please create the custom metadata fields in Atlan UI first.")

except requests.exceptions.HTTPError as e:
    print(f"\n✗ HTTP Error: {e}")
    print(f"  Status Code: {response.status_code}")
    print(f"  Response: {response.text}")
    print("\nTroubleshooting:")
    print("  • Verify your API token has permission to read typedefs")
    print("  • Check that custom metadata has been created in Atlan")
    sys.exit(1)

except Exception as e:
    print(f"\n✗ Unexpected error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print(f"\nCompleted at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")