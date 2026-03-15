#!/usr/bin/env python3
"""
Script 7: Debug Custom Metadata Binding
Purpose: Investigate the Genie Spaces Details metadata binding and configuration
Author: Claude
Date: March 2025

This script examines the custom metadata definition to understand:
- Which asset types it's bound to
- Connection restrictions
- Field configurations and options
"""

# Standard library imports
import os
import sys
import json
from datetime import datetime
from pathlib import Path
from pprint import pprint

# Third-party imports
from dotenv import load_dotenv
from pyatlan.client.atlan import AtlanClient
from pyatlan.client.typedef import TypeDefClient
import requests

print("="*60)
print("DEBUG CUSTOM METADATA BINDING")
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

# Initialize Atlan client
print("\nStep 2: Connecting to Atlan...")
try:
    client = AtlanClient(
        base_url=ATLAN_BASE_URL,
        api_key=ATLAN_API_KEY
    )
    print("✓ Connected to Atlan successfully")
except Exception as e:
    print(f"✗ Failed to connect to Atlan: {e}")
    sys.exit(1)

# Configuration
CUSTOM_METADATA_SET_NAME = "Genie Spaces Details"

print(f"\nStep 3: Fetching custom metadata definition for: {CUSTOM_METADATA_SET_NAME}")

try:
    # Get all typedefs
    typedef_response = client.typedef.get_all()

    # Find our custom metadata set
    found_metadata = None

    for cm_def in typedef_response.custom_metadata_defs:
        if cm_def.display_name == CUSTOM_METADATA_SET_NAME or cm_def.name == CUSTOM_METADATA_SET_NAME:
            found_metadata = cm_def
            break

    if not found_metadata:
        print(f"✗ Custom metadata set '{CUSTOM_METADATA_SET_NAME}' not found!")
        sys.exit(1)

    print(f"✓ Found custom metadata set")
    print()
    print("="*60)
    print("METADATA DEFINITION DETAILS")
    print("="*60)

    # Basic info
    print("\n📋 BASIC INFORMATION:")
    print(f"  Display Name: {found_metadata.display_name}")
    print(f"  Internal Name: {found_metadata.name}")
    print(f"  GUID: {found_metadata.guid}")
    print(f"  Category: {found_metadata.category}")
    print(f"  Version: {found_metadata.version}")

    # Type and options
    print("\n🔧 TYPE CONFIGURATION:")
    if hasattr(found_metadata, 'type_name'):
        print(f"  Type Name: {found_metadata.type_name}")
    if hasattr(found_metadata, 'type_version'):
        print(f"  Type Version: {found_metadata.type_version}")
    if hasattr(found_metadata, 'created_by'):
        print(f"  Created By: {found_metadata.created_by}")
    if hasattr(found_metadata, 'updated_by'):
        print(f"  Updated By: {found_metadata.updated_by}")
    if hasattr(found_metadata, 'options'):
        print(f"  Options: {found_metadata.options}")

    # Check for entity types (what asset types this applies to)
    print("\n🎯 APPLICABLE ASSET TYPES:")
    if hasattr(found_metadata, 'entity_types') and found_metadata.entity_types:
        print("  Bound to specific asset types:")
        for entity_type in found_metadata.entity_types:
            print(f"    • {entity_type}")
    else:
        print("  ⚠️ No specific asset types configured (may apply to all)")

    # Check for sub-types
    if hasattr(found_metadata, 'sub_types') and found_metadata.sub_types:
        print("\n  Bound to specific sub-types:")
        for sub_type in found_metadata.sub_types:
            print(f"    • {sub_type}")

    # Check for connection/connector restrictions
    print("\n🔌 CONNECTION/CONNECTOR RESTRICTIONS:")
    connection_restricted = False

    # Check various possible fields for connection restrictions
    for field in ['applicable_connections', 'applicable_entity_types', 'applicable_connections_qn']:
        if hasattr(found_metadata, field):
            value = getattr(found_metadata, field)
            if value:
                print(f"  {field}: {value}")
                connection_restricted = True

    if not connection_restricted:
        print("  ⚠️ No connection restrictions found")

    # Display field details
    print("\n📝 FIELD DEFINITIONS:")
    print(f"  Total fields: {len(found_metadata.attribute_defs)}")
    print()

    for idx, attr_def in enumerate(found_metadata.attribute_defs, 1):
        print(f"  Field #{idx}:")
        print(f"    Display Name: {attr_def.display_name}")
        print(f"    Internal Name (Hash): {attr_def.name}")
        print(f"    Type: {attr_def.type_name}")
        print(f"    Cardinality: {attr_def.cardinality}")
        print(f"    Is Optional: {attr_def.is_optional}")

        if hasattr(attr_def, 'options') and attr_def.options:
            print(f"    Options: {attr_def.options}")

        if hasattr(attr_def, 'applicable_entity_types') and attr_def.applicable_entity_types:
            print(f"    Applicable to: {attr_def.applicable_entity_types}")

        if hasattr(attr_def, 'custom_applicable_entity_types') and attr_def.custom_applicable_entity_types:
            print(f"    Custom applicable types: {attr_def.custom_applicable_entity_types}")

        print()

    # Try to get more details via direct API call
    print("\n" + "="*60)
    print("FETCHING ADDITIONAL DETAILS VIA API")
    print("="*60)

    headers = {
        "Authorization": f"Bearer {ATLAN_API_KEY}",
        "Content-Type": "application/json"
    }

    # Get the full typedef including any hidden properties
    typedef_url = f"{ATLAN_BASE_URL}/api/meta/types/typedefs?type=businessMetadataDef"

    response = requests.get(typedef_url, headers=headers)
    response.raise_for_status()

    typedef_data = response.json()

    # Find our metadata in the response
    for bm_def in typedef_data.get('businessMetadataDefs', []):
        if bm_def.get('name') == found_metadata.name:
            print("\n📊 RAW API RESPONSE DETAILS:")

            # Check for applicableEntityTypes
            if 'applicableEntityTypes' in bm_def:
                print("\n  Applicable Entity Types from API:")
                entity_types = bm_def['applicableEntityTypes']
                if isinstance(entity_types, list):
                    for et in entity_types:
                        print(f"    • {et}")
                elif entity_types:
                    print(f"    • {entity_types}")
                else:
                    print("    ⚠️ Empty or not configured")

            # Check for other relevant fields
            for key in ['maxStrLength', 'applicableEntityTypes', 'subTypes', 'superTypes']:
                if key in bm_def:
                    print(f"\n  {key}: {bm_def[key]}")

            # Save full definition for analysis
            output_file = Path("metadata_binding_debug.json")
            with open(output_file, 'w') as f:
                json.dump(bm_def, f, indent=2)
            print(f"\n✓ Full metadata definition saved to {output_file}")

            break

    # Now check if CustomEntity is in the applicable types
    print("\n" + "="*60)
    print("DIAGNOSIS")
    print("="*60)

    print("\n🔍 Checking compatibility with CustomEntity assets:")

    # Check if CustomEntity or any variation is in the applicable types
    applicable_types = []

    # Try to get from the typedef object
    if hasattr(found_metadata, 'entity_types'):
        applicable_types = found_metadata.entity_types or []

    # Also check from API response
    for bm_def in typedef_data.get('businessMetadataDefs', []):
        if bm_def.get('name') == found_metadata.name:
            api_types = bm_def.get('applicableEntityTypes', [])
            if api_types and isinstance(api_types, list):
                applicable_types.extend(api_types)
            break

    # Remove duplicates
    applicable_types = list(set(applicable_types)) if applicable_types else []

    if not applicable_types:
        print("  ✅ No restrictions - should apply to ALL asset types including CustomEntity")
    elif 'CustomEntity' in applicable_types:
        print("  ✅ CustomEntity is explicitly listed as applicable")
    elif 'Custom' in applicable_types:
        print("  ✅ Custom is listed (parent of CustomEntity)")
    elif 'Asset' in applicable_types:
        print("  ✅ Asset is listed (parent of all assets)")
    else:
        print("  ❌ CustomEntity is NOT in the applicable types list!")
        print("  Current applicable types:", applicable_types)
        print("\n  ⚠️ This is likely why the metadata isn't showing on your Genie Space assets!")
        print("\n  SOLUTION: You need to update the custom metadata in Atlan UI to include CustomEntity")

    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)

    if not applicable_types or 'CustomEntity' in applicable_types or 'Custom' in applicable_types:
        print("✅ Metadata should be compatible with CustomEntity assets")
        print("\nIf metadata still isn't showing, possible issues:")
        print("  1. Assets might need to be re-indexed")
        print("  2. UI cache might need clearing (try hard refresh)")
        print("  3. Permissions issue on the metadata")
    else:
        print("❌ Metadata is NOT configured for CustomEntity assets!")
        print("\nTo fix this:")
        print("  1. Go to Atlan UI → Governance → Custom Metadata")
        print("  2. Edit 'Genie Spaces Details'")
        print("  3. In 'Applicable Asset Types', add 'CustomEntity' or 'Custom'")
        print("  4. Save the changes")
        print("  5. Re-run the sync script")

except Exception as e:
    print(f"\n✗ Error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print(f"\nCompleted at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")