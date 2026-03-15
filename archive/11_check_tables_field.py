#!/usr/bin/env python3
"""
Script 11: Compare Tables Field with Others
Purpose: Check why tables field works but others don't
Author: Claude
Date: March 2025
"""

# Standard library imports
import os
import sys
import json
from datetime import datetime

# Third-party imports
from dotenv import load_dotenv
from pyatlan.client.atlan import AtlanClient
import requests

print("="*60)
print("COMPARE TABLES FIELD CONFIGURATION")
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

# ALL fields for comparison
ALL_FIELDS = {
    'spaceId': 'KX63mpjT0Zo8ZuIeXSgOMK',
    'warehouseId': 'c38PoVlGTlAOfsGJIt63wd',
    'tableCount': 'ZEzMwGWo1VDJ7ecUvyZwcN',
    'tables': 'Ha3TtFxyPaqNpD6m27ylLJ',  # The WORKING field
    'hasInstructions': 'dV10Fsqy7yslHyHdzgJnQF',
    'category': 'TgYF35QzgVSb1j5zMgu4qK',
}

# Get typedef via API
headers = {
    "Authorization": f"Bearer {ATLAN_API_KEY}",
    "Content-Type": "application/json"
}

typedef_url = f"{ATLAN_BASE_URL}/api/meta/types/typedefs?type=businessMetadataDef"
response = requests.get(typedef_url, headers=headers)
typedef_data = response.json()

print(f"\nFound {len(typedef_data.get('businessMetadataDefs', []))} custom metadata definitions")

print("\n📊 FIELD COMPARISON")
print("="*60)

# Find our metadata
found = False
for bm_def in typedef_data.get('businessMetadataDefs', []):
    # Debug: print all metadata names
    print(f"Checking: {bm_def.get('name')} - {bm_def.get('displayName')}")

    if bm_def.get('name') == 'nTLJOfek3qpCsHpuEtucDI' or bm_def.get('displayName') == 'Genie Spaces Details':
        found = True
        print(f"\n✓ Found our metadata: {bm_def.get('displayName')}")

        print("\nChecking all fields:\n")

        # Create comparison table
        field_configs = {}

        for field_name, field_hash in ALL_FIELDS.items():
            for attr in bm_def.get('attributeDefs', []):
                if attr.get('name') == field_hash:
                    options = attr.get('options', {})

                    # Extract connections
                    connections = []
                    if 'applicableConnections' in options:
                        conn_str = options['applicableConnections']
                        if conn_str:
                            connections = json.loads(conn_str) if isinstance(conn_str, str) else conn_str

                    # Extract asset types
                    asset_types = []
                    if 'applicableAssetTypes' in options:
                        types_str = options['applicableAssetTypes']
                        if types_str:
                            asset_types = json.loads(types_str) if isinstance(types_str, str) else types_str

                    field_configs[field_name] = {
                        'connections': connections,
                        'asset_types': asset_types
                    }
                    break

        # Display comparison
        for field_name in ALL_FIELDS:
            config = field_configs.get(field_name, {})
            conns = config.get('connections', [])
            types = config.get('asset_types', [])

            status = "✓ WORKS" if field_name == "tables" else "✗ BROKEN"
            print(f"{status} {field_name}:")

            if conns:
                for conn in conns:
                    if 'genie-spaces/1772227846' in conn:
                        print(f"  Connection: {conn} [OLD - Has Assets]")
                    elif 'databricks-genie-spaces/1772737488371' in conn:
                        print(f"  Connection: {conn} [NEW - No Assets]")
                    else:
                        print(f"  Connection: {conn}")
            else:
                print(f"  Connection: [NONE]")

            if types:
                print(f"  Asset Types: {', '.join(types)}")
            else:
                print(f"  Asset Types: [NONE]")
            print()

        # Summary
        print("\n" + "="*60)
        print("DIAGNOSIS")
        print("="*60)

        # Check if tables is different
        tables_config = field_configs.get('tables', {})
        other_config = field_configs.get('spaceId', {})

        if tables_config.get('connections') != other_config.get('connections'):
            print("\n✅ CONFIRMED: 'tables' field has DIFFERENT connection!")
            print("\nTables field connection:")
            for conn in tables_config.get('connections', []):
                print(f"  • {conn}")
            print("\nOther fields connection:")
            for conn in other_config.get('connections', []):
                print(f"  • {conn}")
        else:
            print("\n⚠️ UNEXPECTED: All fields show same connection")
            print("This suggests the issue might be:")
            print("  1. Assets were moved but metadata not updated")
            print("  2. UI is caching old configuration")
            print("  3. Backend sync issue")
        break

if not found:
    print("\n✗ Metadata definition not found!")
    print("Available metadata sets:")
    for bm_def in typedef_data.get('businessMetadataDefs', []):
        print(f"  • {bm_def.get('displayName')} ({bm_def.get('name')})")

print(f"\nCompleted at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")