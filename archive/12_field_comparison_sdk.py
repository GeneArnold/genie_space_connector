#!/usr/bin/env python3
"""
Script 12: Field Comparison using SDK
Purpose: Compare all fields including working 'tables' field
Author: Claude
Date: March 2025
"""

# Standard library imports
import os
import sys
import json
import re
from datetime import datetime

# Third-party imports
from dotenv import load_dotenv
from pyatlan.client.atlan import AtlanClient
from pyatlan.model.assets import CustomEntity
from pyatlan.model.fluent_search import FluentSearch

print("="*60)
print("FIELD CONFIGURATION COMPARISON")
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

# Initialize Atlan client
client = AtlanClient(
    base_url=ATLAN_BASE_URL,
    api_key=ATLAN_API_KEY
)
print("✓ Connected to Atlan")

# Known connections
OLD_CONNECTION = "default/genie-spaces/1772227846"
NEW_CONNECTION = "default/databricks-genie-spaces/1772737488371"

# Fields to check
FIELDS_TO_CHECK = {
    'spaceId': 'KX63mpjT0Zo8ZuIeXSgOMK',
    'warehouseId': 'c38PoVlGTlAOfsGJIt63wd',
    'tableCount': 'ZEzMwGWo1VDJ7ecUvyZwcN',
    'tables': 'Ha3TtFxyPaqNpD6m27ylLJ',  # The WORKING field
    'hasInstructions': 'dV10Fsqy7yslHyHdzgJnQF',
    'category': 'TgYF35QzgVSb1j5zMgu4qK',
    'createdBy': 'Wd9wBbtQ5c04xJsQn8Awlw',
    'totalQueries': 'SIB5idymXQ6OT8fjMAfg7M',
    'uniqueUsers': 'mGi1Nw9gCILDFNlculWwbD',
    'lastAccessed': 'K7YB8N8GFWLqF5gd3iU9sY',
    'avgResponseTime': 'J1iAvfX8DAmmwHRLku7ZES'
}

print("\nStep 1: Fetching metadata configuration via SDK...")

try:
    # Get all typedefs
    typedef_response = client.typedef.get_all()

    # Find our custom metadata set
    found_metadata = None
    for cm_def in typedef_response.custom_metadata_defs:
        if cm_def.display_name == "Genie Spaces Details":
            found_metadata = cm_def
            break

    if not found_metadata:
        print("✗ Custom metadata set not found!")
        sys.exit(1)

    print(f"✓ Found metadata: {found_metadata.display_name}")
    print(f"  Internal Name: {found_metadata.name}")
    print(f"  Version: {found_metadata.version}")

    # First, check which connection has assets
    print("\nStep 2: Checking which connections have assets...")

    # Check old connection
    try:
        old_search = (
            FluentSearch()
            .where(CustomEntity.CONNECTION_QUALIFIED_NAME.eq(OLD_CONNECTION))
            .page_size(1)
        ).to_request()
        old_results = client.asset.search(old_search)
        old_count = old_results.count
    except:
        old_count = 0

    # Check new connection
    try:
        new_search = (
            FluentSearch()
            .where(CustomEntity.CONNECTION_QUALIFIED_NAME.eq(NEW_CONNECTION))
            .page_size(1)
        ).to_request()
        new_results = client.asset.search(new_search)
        new_count = new_results.count
    except:
        new_count = 0

    print(f"\n  OLD Connection ({OLD_CONNECTION}):")
    print(f"    Assets: {old_count}")
    print(f"\n  NEW Connection ({NEW_CONNECTION}):")
    print(f"    Assets: {new_count}")

    # Now analyze field configurations
    print("\n" + "="*60)
    print("FIELD CONFIGURATION ANALYSIS")
    print("="*60)

    field_configs = {}

    for field_name, field_hash in FIELDS_TO_CHECK.items():
        # Find this field in the attribute definitions
        for attr_def in found_metadata.attribute_defs:
            if attr_def.name == field_hash:
                # Extract connections from options string
                connections = []
                asset_types = []

                if hasattr(attr_def, 'options') and attr_def.options:
                    options_str = str(attr_def.options)

                    # Extract applicable_connections
                    conn_match = re.search(r"applicable_connections='(\[.*?\])'", options_str)
                    if conn_match:
                        try:
                            connections = json.loads(conn_match.group(1))
                        except:
                            connections = []

                    # Extract applicable_asset_types
                    types_match = re.search(r"applicable_asset_types='(\[.*?\])'", options_str)
                    if types_match:
                        try:
                            asset_types = json.loads(types_match.group(1))
                        except:
                            asset_types = []

                field_configs[field_name] = {
                    'connections': connections,
                    'asset_types': asset_types
                }
                break

    # Display comparison table
    print("\n📊 Field Configuration Table:")
    print("-" * 80)
    print(f"{'Field':<20} {'Connection':<40} {'Status':<15}")
    print("-" * 80)

    for field_name in FIELDS_TO_CHECK:
        config = field_configs.get(field_name, {})
        conns = config.get('connections', [])

        # Determine connection type
        if OLD_CONNECTION in conns:
            conn_type = "OLD (has assets)"
            status = "✓ Should work"
        elif NEW_CONNECTION in conns:
            conn_type = "NEW (no assets)"
            status = "✗ Won't work"
        elif len(conns) == 0:
            conn_type = "NONE"
            status = "? Unknown"
        else:
            conn_type = "OTHER"
            status = "? Check"

        # Special marking for tables field
        if field_name == 'tables':
            field_display = f"{field_name} (WORKS)"
        else:
            field_display = field_name

        print(f"{field_display:<20} {conn_type:<40} {status:<15}")

    print("-" * 80)

    # Analyze the pattern
    print("\n" + "="*60)
    print("DIAGNOSIS")
    print("="*60)

    # Check if tables is different
    tables_conns = field_configs.get('tables', {}).get('connections', [])
    other_conns = field_configs.get('spaceId', {}).get('connections', [])

    if OLD_CONNECTION in tables_conns and NEW_CONNECTION in other_conns:
        print("\n✅ ROOT CAUSE CONFIRMED:")
        print("\n1. The 'tables' field works because it's bound to the OLD connection")
        print(f"   Connection: {OLD_CONNECTION}")
        print(f"   This connection has {old_count} assets")

        print("\n2. All other fields are bound to the NEW connection")
        print(f"   Connection: {NEW_CONNECTION}")
        print(f"   This connection has {new_count} assets")

        print("\n3. Your assets are under the OLD connection")
        print("   That's why only 'tables' field shows metadata!")

    elif all(NEW_CONNECTION in field_configs.get(f, {}).get('connections', []) for f in FIELDS_TO_CHECK):
        print("\n⚠️ ALL fields now point to NEW connection")
        print("This means the UI might have updated them.")
        print("But your assets are still under the OLD connection!")

    else:
        print("\n🔍 Mixed configuration detected")
        print("Fields have different connection bindings")

    # Solutions
    print("\n" + "="*60)
    print("SOLUTIONS")
    print("="*60)

    print("\n Option 1: Update all fields to use OLD connection")
    print("   In Atlan UI, for each field:")
    print(f"   • Change from: {NEW_CONNECTION}")
    print(f"   • Change to: {OLD_CONNECTION}")

    print("\n Option 2: Move assets to NEW connection")
    print("   Run: python 09_migrate_assets_to_new_connection.py")

    print("\n Option 3: Make fields work with BOTH connections")
    print("   In Atlan UI, for each field:")
    print("   • Add both connections to 'Applicable Connections'")

except Exception as e:
    print(f"\n✗ Error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print(f"\nCompleted at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")