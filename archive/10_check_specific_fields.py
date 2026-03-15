#!/usr/bin/env python3
"""
Script 10: Check Specific Field Configurations
Purpose: Investigate backend configuration for specific metadata fields
Author: Claude
Date: March 2025

This script checks the actual backend configuration for spaceId, warehouseId,
and tableCount fields to determine their true binding state.
"""

# Standard library imports
import os
import sys
import json
from datetime import datetime
from pprint import pprint

# Third-party imports
from dotenv import load_dotenv
from pyatlan.client.atlan import AtlanClient
import requests

print("="*60)
print("CHECK SPECIFIC FIELD CONFIGURATIONS")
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

# Fields to investigate
TARGET_FIELDS = {
    'spaceId': 'KX63mpjT0Zo8ZuIeXSgOMK',
    'warehouseId': 'c38PoVlGTlAOfsGJIt63wd',
    'tableCount': 'ZEzMwGWo1VDJ7ecUvyZwcN'
}

CUSTOM_METADATA_SET_NAME = "Genie Spaces Details"

print(f"\nStep 3: Fetching metadata definition via SDK...")

try:
    # Get all typedefs via SDK
    typedef_response = client.typedef.get_all()

    # Find our custom metadata set
    found_metadata = None
    for cm_def in typedef_response.custom_metadata_defs:
        if cm_def.display_name == CUSTOM_METADATA_SET_NAME:
            found_metadata = cm_def
            break

    if not found_metadata:
        print(f"✗ Custom metadata set '{CUSTOM_METADATA_SET_NAME}' not found!")
        sys.exit(1)

    print(f"✓ Found custom metadata set: {found_metadata.display_name}")
    print(f"  Internal Name: {found_metadata.name}")
    print(f"  Version: {found_metadata.version}")

    # Check specific fields via SDK
    print("\n" + "="*60)
    print("FIELD CONFIGURATION FROM SDK")
    print("="*60)

    for field_name, field_hash in TARGET_FIELDS.items():
        print(f"\n📝 Field: {field_name} (Hash: {field_hash})")

        # Find this field in the attribute definitions
        field_found = False
        for attr_def in found_metadata.attribute_defs:
            if attr_def.name == field_hash or attr_def.display_name == field_name:
                field_found = True
                print(f"  ✓ Found in SDK typedef")
                print(f"  Display Name: {attr_def.display_name}")
                print(f"  Type: {attr_def.type_name}")

                if hasattr(attr_def, 'options') and attr_def.options:
                    options = attr_def.options

                    # Parse the options string
                    print("\n  Configuration from SDK:")

                    # Extract key configurations
                    if 'applicable_connections' in str(options):
                        # Find the applicable_connections value
                        import re
                        conn_match = re.search(r"applicable_connections='(\[.*?\])'", str(options))
                        if conn_match:
                            connections = json.loads(conn_match.group(1))
                            print(f"  Applicable Connections: {len(connections)} connection(s)")
                            for conn in connections:
                                print(f"    • {conn}")

                    if 'applicable_asset_types' in str(options):
                        # Find the applicable_asset_types value
                        import re
                        types_match = re.search(r"applicable_asset_types='(\[.*?\])'", str(options))
                        if types_match:
                            asset_types = json.loads(types_match.group(1))
                            print(f"  Applicable Asset Types: {len(asset_types)} type(s)")
                            for at in asset_types:
                                print(f"    • {at}")

                    if 'applicable_entity_types' in str(options):
                        # Find the applicable_entity_types value
                        import re
                        entity_match = re.search(r"applicable_entity_types='(\[.*?\])'", str(options))
                        if entity_match:
                            entity_types = json.loads(entity_match.group(1))
                            print(f"  Applicable Entity Types: {entity_types}")

                break

        if not field_found:
            print(f"  ✗ Field not found in SDK typedef!")

    # Now fetch via direct API for comparison
    print("\n" + "="*60)
    print("FIELD CONFIGURATION FROM API")
    print("="*60)

    headers = {
        "Authorization": f"Bearer {ATLAN_API_KEY}",
        "Content-Type": "application/json"
    }

    typedef_url = f"{ATLAN_BASE_URL}/api/meta/types/typedefs?type=businessMetadataDef"

    response = requests.get(typedef_url, headers=headers)
    response.raise_for_status()

    typedef_data = response.json()

    # Find our metadata in the response
    for bm_def in typedef_data.get('businessMetadataDefs', []):
        if bm_def.get('name') == found_metadata.name:
            print(f"\n✓ Found metadata set in API: {bm_def.get('displayName')}")

            # Check each target field
            for field_name, field_hash in TARGET_FIELDS.items():
                print(f"\n📝 Field: {field_name}")

                field_found = False
                for attr in bm_def.get('attributeDefs', []):
                    if attr.get('name') == field_hash or attr.get('displayName') == field_name:
                        field_found = True
                        print(f"  ✓ Found in API response")

                        # Get all options
                        options = attr.get('options', {})

                        print("\n  Raw Configuration from API:")

                        # Key configurations
                        if 'applicableConnections' in options:
                            conns = options['applicableConnections']
                            if conns:
                                conn_list = json.loads(conns) if isinstance(conns, str) else conns
                                print(f"  Applicable Connections: {len(conn_list) if conn_list else 0} connection(s)")
                                for conn in (conn_list or []):
                                    print(f"    • {conn}")
                            else:
                                print("  Applicable Connections: None/Empty")

                        if 'applicableAssetTypes' in options:
                            types = options['applicableAssetTypes']
                            if types:
                                type_list = json.loads(types) if isinstance(types, str) else types
                                print(f"  Applicable Asset Types: {len(type_list) if type_list else 0} type(s)")
                                for t in (type_list or []):
                                    print(f"    • {t}")
                            else:
                                print("  Applicable Asset Types: None/Empty")

                        if 'applicableEntityTypes' in options:
                            entities = options['applicableEntityTypes']
                            print(f"  Applicable Entity Types: {entities}")

                        # Show other important options
                        print("\n  Other Settings:")
                        print(f"    Show in Overview: {options.get('showInOverview', 'Not set')}")
                        print(f"    Allow Filtering: {options.get('allowFiltering', 'Not set')}")
                        print(f"    Allow Search: {options.get('allowSearch', 'Not set')}")
                        print(f"    Is Optional: {attr.get('isOptional', 'Not set')}")

                        break

                if not field_found:
                    print(f"  ✗ Field not found in API response!")

            break

    # Save the full typedef for analysis
    print("\n" + "="*60)
    print("SAVING COMPLETE TYPEDEF DATA")
    print("="*60)

    output_file = "field_configuration_debug.json"

    # Save the full business metadata def
    for bm_def in typedef_data.get('businessMetadataDefs', []):
        if bm_def.get('name') == found_metadata.name:
            with open(output_file, 'w') as f:
                json.dump(bm_def, f, indent=2)
            print(f"✓ Full typedef saved to {output_file}")
            break

    # Analysis and recommendations
    print("\n" + "="*60)
    print("ANALYSIS & RECOMMENDATIONS")
    print("="*60)

    print("\n🔍 Configuration Status:")
    print("\n1. If fields show different connections:")
    print("   • The UI might not be saving changes properly")
    print("   • Try updating via API instead of UI")

    print("\n2. If fields show empty/no asset types:")
    print("   • The UI might be clearing settings on save")
    print("   • This is a known Atlan UI bug")

    print("\n3. If configurations look correct but metadata doesn't show:")
    print("   • Assets might need re-indexing")
    print("   • Try updating one asset to trigger re-index")

except Exception as e:
    print(f"\n✗ Error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print(f"\nCompleted at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")