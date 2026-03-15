#!/usr/bin/env python3
"""
DIAGNOSE METADATA ATTACHMENT ISSUE
"""

import os
import json
from pathlib import Path
from dotenv import load_dotenv
from pyatlan.client.atlan import AtlanClient

# Load environment
script_dir = Path(__file__).parent
env_path = script_dir / ".env"
load_dotenv(env_path, override=True)

print("="*60)
print("METADATA DIAGNOSTIC")
print("="*60)

client = AtlanClient(
    base_url=os.getenv("ATLAN_BASE_URL"),
    api_key=os.getenv("ATLAN_API_KEY")
)

# Get the asset
asset_guid = "a51ef0b5-970a-4219-994a-fa9d27e3ee2a"
asset = client.asset.get_by_guid(asset_guid)

print(f"\nAsset: {asset.name}")
print(f"Type: {asset.type_name}")
print(f"Sub Type: {getattr(asset, 'sub_type', 'None')}")
print(f"Connection QN: {asset.connection_qualified_name}")

# List all metadata sets on the asset
print(f"\n📊 METADATA SETS ON ASSET: {len(asset.business_attributes) if hasattr(asset, 'business_attributes') and asset.business_attributes else 0}")

if hasattr(asset, 'business_attributes') and asset.business_attributes:
    for set_name in asset.business_attributes.keys():
        print(f"  • {set_name}")

# Get ALL custom metadata definitions
print("\n🔍 ALL CUSTOM METADATA DEFINITIONS IN TENANT:")
typedef_response = client.typedef.get_all()

our_metadata = None
for cm_def in typedef_response.custom_metadata_defs:
    if cm_def.display_name == "Test Genie Metadata":
        our_metadata = cm_def
        print(f"\n✓ FOUND OUR METADATA SET:")
        print(f"  Display Name: {cm_def.display_name}")
        print(f"  Internal Name: {cm_def.name}")

        # Check the applicable asset types
        if cm_def.attribute_defs:
            attr = cm_def.attribute_defs[0]
            if hasattr(attr, 'options') and attr.options:
                print(f"\n  Options from first field:")
                for key, value in attr.options.items():
                    if "applicable" in key.lower():
                        print(f"    {key}: {value}")

# Check if our metadata set CAN be applied to CustomEntity
if our_metadata:
    print("\n🔬 CHECKING COMPATIBILITY:")

    # Get the connection qualified name
    with open("new_tenant_test_results.json", "r") as f:
        test_config = json.load(f)
        connection_qn = test_config["created"]["connection_qn"]

    print(f"  Asset connection: {asset.connection_qualified_name}")
    print(f"  Expected connection: {connection_qn}")
    print(f"  Connections match: {asset.connection_qualified_name == connection_qn}")

    # Check attribute definitions
    for attr in our_metadata.attribute_defs:
        print(f"\n  Field: {attr.display_name}")
        if hasattr(attr, 'options') and attr.options:
            asset_types = attr.options.get('applicableAssetTypes', 'NOT SET')
            connections = attr.options.get('applicableConnections', 'NOT SET')
            print(f"    Applicable to: {asset_types}")
            print(f"    Connections: {connections}")

print("\n" + "="*60)
print("THEORY: CustomEntity might not support custom metadata in UI")
print("even though the API accepts the updates.")
print("="*60)
print("\nDone!")