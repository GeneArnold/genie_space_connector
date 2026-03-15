#!/usr/bin/env python3
"""
Script 5 (v2): Fetch Custom Metadata Field Hashes using PyAtlan
Purpose: Retrieves the hashed attribute names for custom metadata fields from Atlan
Author: Gene
Date: March 2024

This version uses the pyatlan SDK's typedef methods instead of raw API calls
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
from pyatlan.client.typedef import TypeDefClient

print("="*60)
print("DATABRICKS GENIE SPACES - FETCH METADATA HASHES (v2)")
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
    sys.exit(1)

print(f"✓ Environment loaded")
print(f"  Atlan Instance: {ATLAN_BASE_URL}")

# Configuration for the custom metadata set name
CUSTOM_METADATA_SET_NAME = "Genie Spaces Details"  # Matches what you created in UI

# Expected field names
EXPECTED_FIELDS = [
    "spaceId",
    "warehouseId",
    "category",
    "tableCount",
    "tables",
    "hasInstructions",
    "createdBy",
    "totalQueries",
    "uniqueUsers",
    "lastAccessed",
    "avgResponseTime"
]

print(f"\nStep 2: Looking for custom metadata set: {CUSTOM_METADATA_SET_NAME}")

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

# Fetch typedefs using the SDK
print("\nStep 4: Fetching custom metadata typedef via SDK...")

try:
    # Get all typedefs
    typedef_response = client.typedef.get_all()

    # Debug: Show what we got
    print(f"  Found {len(typedef_response.custom_metadata_defs)} custom metadata definitions")

    # Find our custom metadata set
    found_metadata = None

    print("\nAvailable custom metadata sets:")
    for cm_def in typedef_response.custom_metadata_defs:
        display_name = cm_def.display_name
        internal_name = cm_def.name
        print(f"  • Display: '{display_name}' | Internal: '{internal_name}'")

        # Check for match
        if display_name == CUSTOM_METADATA_SET_NAME or internal_name == CUSTOM_METADATA_SET_NAME:
            found_metadata = cm_def
            print(f"    ✓ This is our target!")

    # If not found by exact match, try partial match
    if not found_metadata:
        print("\nTrying partial matches...")
        for cm_def in typedef_response.custom_metadata_defs:
            display_name = cm_def.display_name or ""
            internal_name = cm_def.name or ""
            if ('genie' in display_name.lower() or 'genie' in internal_name.lower() or
                'space' in display_name.lower() or 'space' in internal_name.lower()):
                print(f"  ➜ Possible match: '{display_name}' / '{internal_name}'")
                found_metadata = cm_def
                break

    if not found_metadata:
        print(f"\n✗ Custom metadata set '{CUSTOM_METADATA_SET_NAME}' not found!")
        print("\nPlease create the custom metadata set in Atlan UI first")
        sys.exit(1)

    print(f"\n✓ Found custom metadata set: {found_metadata.display_name}")
    print(f"  Internal name: {found_metadata.name}")

    # Extract attribute definitions
    print("\nStep 5: Extracting field mappings...")

    field_mapping = {}
    missing_fields = []

    # Map display names to attribute names (hashed)
    for attr_def in found_metadata.attribute_defs:
        display_name = attr_def.display_name
        attr_name = attr_def.name  # This is the hashed name
        attr_type = attr_def.type_name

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
        "metadata_set_name": found_metadata.name,
        "metadata_set_display_name": found_metadata.display_name,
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
    print(f"Custom Metadata Set: {found_metadata.display_name}")
    print(f"Internal Name: {found_metadata.name}")
    print(f"Fields Mapped: {len(field_mapping)}")
    print(f"Missing Fields: {len(missing_fields)}")
    print(f"Output File: {output_file}")

    if len(field_mapping) > 0:
        print("\n✅ SUCCESS! Field mappings retrieved and saved.")
        print("\nNext steps:")
        print("1. If there are missing fields, create them in Atlan UI")
        print("2. Re-run this script if you add new fields")
        print("3. Run 03_sync_genie_spaces_v2.py to sync with custom metadata")
    else:
        print("\n⚠ No fields were mapped. Please check the custom metadata fields in Atlan UI.")

except Exception as e:
    print(f"\n✗ Error fetching typedefs: {e}")
    import traceback
    traceback.print_exc()

    # Try alternate method
    print("\n Trying alternate approach...")
    try:
        # Sometimes the typedef client needs to be accessed differently
        all_defs = client.typedef.get()
        print(f"  Got typedef response with {len(all_defs.custom_metadata_defs) if hasattr(all_defs, 'custom_metadata_defs') else 0} custom metadata defs")

        # Save for debugging
        with open("typedef_debug_v2.json", "w") as f:
            json.dump(all_defs.to_dict() if hasattr(all_defs, 'to_dict') else str(all_defs), f, indent=2, default=str)
        print("  Debug data saved to typedef_debug_v2.json")
    except Exception as e2:
        print(f"  Alternate approach also failed: {e2}")

    sys.exit(1)

print(f"\nCompleted at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")