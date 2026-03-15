#!/usr/bin/env python3
"""
Script 15: Verify Metadata Setting Method
Purpose: Test if we're setting custom metadata correctly for CustomEntity
Author: Claude
Date: March 2025
"""

import os
import sys
from datetime import datetime
from dotenv import load_dotenv
from pyatlan.client.atlan import AtlanClient
from pyatlan.model.assets import CustomEntity

print("="*60)
print("VERIFY METADATA SETTING METHOD")
print("="*60)

load_dotenv()
ATLAN_BASE_URL = os.getenv("ATLAN_BASE_URL")
ATLAN_API_KEY = os.getenv("ATLAN_API_KEY")

client = AtlanClient(
    base_url=ATLAN_BASE_URL,
    api_key=ATLAN_API_KEY
)

# Test asset GUID (one of your Genie Spaces)
TEST_GUID = "d242c102-8103-426b-b68e-8df8b1d905ff"

print(f"\nFetching asset: {TEST_GUID}")
asset = client.asset.get_by_guid(TEST_GUID)

print(f"\nAsset: {asset.name}")
print(f"Type: {asset.type_name}")
print(f"Sub Type: {getattr(asset, 'sub_type', 'None')}")

# Check business_attributes structure
if hasattr(asset, 'business_attributes') and asset.business_attributes:
    print(f"\nCurrent business_attributes structure:")
    for key, value in asset.business_attributes.items():
        print(f"\n  Metadata Set: {key}")
        if isinstance(value, dict):
            for field, field_value in value.items():
                print(f"    • {field}: {field_value}")
        else:
            print(f"    Value: {value}")

    # Check if our metadata set is there
    if "nTLJOfek3qpCsHpuEtucDI" in asset.business_attributes:
        print("\n✓ 'Genie Spaces Details' metadata IS attached to the asset")
        metadata = asset.business_attributes["nTLJOfek3qpCsHpuEtucDI"]

        # Map hashes back to names
        hash_to_name = {
            "KX63mpjT0Zo8ZuIeXSgOMK": "spaceId",
            "c38PoVlGTlAOfsGJIt63wd": "warehouseId",
            "ZEzMwGWo1VDJ7ecUvyZwcN": "tableCount",
            "Ha3TtFxyPaqNpD6m27ylLJ": "tables",
            "dV10Fsqy7yslHyHdzgJnQF": "hasInstructions"
        }

        print("\nMapped field values:")
        for hash_val, name in hash_to_name.items():
            if hash_val in metadata:
                print(f"  {name}: {metadata[hash_val]}")
    else:
        print("\n✗ 'Genie Spaces Details' metadata NOT found")
else:
    print("\n✗ No business_attributes on this asset")

# Now test setting metadata
print("\n" + "="*60)
print("TESTING METADATA UPDATE")
print("="*60)

# Create a minimal test metadata set
test_metadata = {
    "KX63mpjT0Zo8ZuIeXSgOMK": "TEST123",  # spaceId
    "c38PoVlGTlAOfsGJIt63wd": "TEST456"   # warehouseId
}

print("\nAttempting to update with test values...")

update_entity = CustomEntity()
update_entity.guid = asset.guid
update_entity.qualified_name = asset.qualified_name
update_entity.name = asset.name

# Set sub_type
update_entity.sub_type = "Genie Space"

# Set the metadata using the internal name
update_entity.business_attributes = {
    "nTLJOfek3qpCsHpuEtucDI": test_metadata
}

try:
    response = client.asset.save(update_entity)
    print("✓ Save completed")

    # Re-fetch to verify
    updated = client.asset.get_by_guid(TEST_GUID)

    if hasattr(updated, 'business_attributes'):
        if "nTLJOfek3qpCsHpuEtucDI" in updated.business_attributes:
            new_metadata = updated.business_attributes["nTLJOfek3qpCsHpuEtucDI"]
            print("\n✓ Metadata was saved!")
            print("  New values:")
            for key, val in new_metadata.items():
                print(f"    • {key}: {val}")

            # Check if it's visible in UI
            print("\n⚠️ IMPORTANT: Check the Atlan UI now!")
            print(f"  URL: {ATLAN_BASE_URL}/assets/{TEST_GUID}/overview")
            print("  Look for the 'Genie Spaces Details' tab")
            print("  If metadata is there but not showing, it's a UI issue")
        else:
            print("\n✗ Metadata was NOT saved properly")
    else:
        print("\n✗ No business_attributes after update")

except Exception as e:
    print(f"✗ Error: {e}")

print(f"\nCompleted at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")