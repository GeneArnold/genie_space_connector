#!/usr/bin/env python3
"""
Script 8: Check Bound Asset Details
Purpose: Investigate the asset that has custom metadata successfully bound
Author: Claude
Date: March 2025

This script examines a specific asset to understand its type and metadata configuration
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
from pyatlan.model.assets import Asset

print("="*60)
print("CHECK BOUND ASSET DETAILS")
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

# The asset GUID from the URL you provided
ASSET_GUID = "d242c102-8103-426b-b68e-8df8b1d905ff"

print(f"\nStep 3: Fetching asset with GUID: {ASSET_GUID}")

try:
    # Get the asset by GUID
    asset = client.asset.get_by_guid(ASSET_GUID)

    if not asset:
        print(f"✗ Asset not found with GUID: {ASSET_GUID}")
        sys.exit(1)

    print("✓ Asset found!")
    print()
    print("="*60)
    print("ASSET DETAILS")
    print("="*60)

    # Basic information
    print("\n📋 BASIC INFORMATION:")
    print(f"  Name: {asset.name}")
    print(f"  Type: {type(asset).__name__}")
    print(f"  Type Name: {asset.type_name}")
    print(f"  GUID: {asset.guid}")
    print(f"  Qualified Name: {asset.qualified_name}")

    # Check for sub_type
    if hasattr(asset, 'sub_type'):
        print(f"  Sub Type: {asset.sub_type}")

    # Check for asset_user_defined_type
    if hasattr(asset, 'asset_user_defined_type'):
        print(f"  User Defined Type: {asset.asset_user_defined_type}")

    # Connection details
    if hasattr(asset, 'connection_qualified_name'):
        print(f"\n🔌 CONNECTION:")
        print(f"  Connection QN: {asset.connection_qualified_name}")

    if hasattr(asset, 'connector_name'):
        print(f"  Connector Name: {asset.connector_name}")

    # Check for business attributes (custom metadata)
    print("\n📊 CUSTOM METADATA (business_attributes):")
    if hasattr(asset, 'business_attributes') and asset.business_attributes:
        print(f"  Found {len(asset.business_attributes)} metadata set(s):")

        for metadata_key, metadata_values in asset.business_attributes.items():
            print(f"\n  Metadata Set ID: {metadata_key}")

            if isinstance(metadata_values, dict):
                print(f"    Fields ({len(metadata_values)}):")
                for field_key, field_value in metadata_values.items():
                    # Try to truncate long values
                    display_value = str(field_value)
                    if len(display_value) > 100:
                        display_value = display_value[:100] + "..."
                    print(f"      • {field_key}: {display_value}")
            else:
                print(f"    Value: {metadata_values}")
    else:
        print("  ⚠️ No custom metadata found")

    # Check attributes
    print("\n🔍 ADDITIONAL ATTRIBUTES:")
    if hasattr(asset, 'attributes') and asset.attributes:
        attrs_dict = asset.attributes.__dict__
        # Filter out None values and private attributes
        relevant_attrs = {k: v for k, v in attrs_dict.items()
                         if v is not None and not k.startswith('_')}

        if relevant_attrs:
            print(f"  Found {len(relevant_attrs)} populated attributes:")
            for key, value in list(relevant_attrs.items())[:10]:  # Show first 10
                print(f"    • {key}: {value}")
            if len(relevant_attrs) > 10:
                print(f"    ... and {len(relevant_attrs) - 10} more")
        else:
            print("  No additional attributes")

    # Save full asset details for analysis
    print("\n💾 SAVING FULL ASSET DETAILS...")

    # Convert to dict for saving
    asset_dict = asset.to_dict() if hasattr(asset, 'to_dict') else asset.__dict__

    output_file = f"bound_asset_{ASSET_GUID}.json"
    with open(output_file, 'w') as f:
        json.dump(asset_dict, f, indent=2, default=str)

    print(f"  ✓ Full asset details saved to {output_file}")

    print("\n" + "="*60)
    print("ANALYSIS")
    print("="*60)

    # Determine why metadata might be bound to this asset
    print("\n🎯 Why metadata is bound to this asset:")

    asset_type = type(asset).__name__

    if asset_type == "CustomEntity":
        if hasattr(asset, 'sub_type') and asset.sub_type:
            print(f"  • This is a CustomEntity with sub_type: {asset.sub_type}")
        else:
            print(f"  • This is a CustomEntity (generic)")
    else:
        print(f"  • This is a {asset_type} asset")

    if hasattr(asset, 'connection_qualified_name'):
        conn_qn = asset.connection_qualified_name
        if 'databricks-genie-spaces' in conn_qn:
            print("  • It's under a databricks-genie-spaces connection ✓")
        else:
            print(f"  • It's under a different connection: {conn_qn}")

    # Check if it has the custom metadata we expect
    if hasattr(asset, 'business_attributes') and asset.business_attributes:
        if 'nTLJOfek3qpCsHpuEtucDI' in asset.business_attributes:
            print("  • It has 'Genie Spaces Details' metadata attached ✓")

            # Show a few field values
            metadata = asset.business_attributes['nTLJOfek3qpCsHpuEtucDI']
            print("\n  Sample metadata values:")
            for key, value in list(metadata.items())[:5]:
                print(f"    • {key}: {value}")

except Exception as e:
    print(f"\n✗ Error fetching asset: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print(f"\nCompleted at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")