#!/usr/bin/env python3
"""
RETRY METADATA UPDATE WITH DEBUGGING
"""

import os
import json
from pathlib import Path
from dotenv import load_dotenv
from pyatlan.client.atlan import AtlanClient
from pyatlan.model.assets import CustomEntity

# Load environment
script_dir = Path(__file__).parent
env_path = script_dir / ".env"
load_dotenv(env_path, override=True)

print("="*60)
print("RETRY METADATA UPDATE")
print("="*60)

client = AtlanClient(
    base_url=os.getenv("ATLAN_BASE_URL"),
    api_key=os.getenv("ATLAN_API_KEY")
)

# Load metadata config
with open("metadata_config.json", "r") as f:
    metadata_config = json.load(f)
    metadata_name = metadata_config["metadata_set_name"]
    field_mapping = metadata_config["field_mapping"]

print(f"Metadata set name: {metadata_name}")
print(f"Field mappings: {field_mapping}")

# Get the asset
asset_guid = "a51ef0b5-970a-4219-994a-fa9d27e3ee2a"
print(f"\nFetching asset: {asset_guid}")

asset = client.asset.get_by_guid(asset_guid)
print(f"  Name: {asset.name}")
print(f"  Current metadata sets: {len(asset.business_attributes) if hasattr(asset, 'business_attributes') and asset.business_attributes else 0}")

# Try different approaches
print("\n" + "="*60)
print("ATTEMPT 1: Update with pyatlan")
print("="*60)

try:
    update = CustomEntity()
    update.guid = asset.guid
    update.qualified_name = asset.qualified_name
    update.name = asset.name
    update.sub_type = "Genie Space"

    # Build metadata
    test_metadata = {
        field_mapping["Test Field 1"]: "Test Value ABC",
        field_mapping["Test Field 2"]: "99",
        field_mapping["Test Field 3"]: "true"
    }

    # Keep existing metadata and add ours
    existing = asset.business_attributes if hasattr(asset, 'business_attributes') and asset.business_attributes else {}
    existing[metadata_name] = test_metadata

    update.business_attributes = existing

    print(f"Setting metadata on key: {metadata_name}")
    print(f"With values: {test_metadata}")

    response = client.asset.save(update)

    # Check if it worked
    updated = client.asset.get_by_guid(asset_guid)
    if hasattr(updated, 'business_attributes') and metadata_name in updated.business_attributes:
        print("✅ SUCCESS! Metadata was saved!")
        print(f"Values: {updated.business_attributes[metadata_name]}")
    else:
        print("❌ Metadata not saved via pyatlan")
        print("Available keys:", list(updated.business_attributes.keys()) if hasattr(updated, 'business_attributes') else [])

except Exception as e:
    print(f"❌ Error: {e}")

# Try raw API if pyatlan failed
print("\n" + "="*60)
print("ATTEMPT 2: Update via raw API")
print("="*60)

import requests

headers = {
    "Authorization": f"Bearer {os.getenv('ATLAN_API_KEY')}",
    "Content-Type": "application/json"
}

# Build the update payload
update_payload = {
    "entities": [{
        "typeName": "CustomEntity",
        "guid": asset_guid,
        "attributes": {
            "name": asset.name,
            "qualifiedName": asset.qualified_name,
            "subType": "Genie Space",
            "businessAttributes": {
                metadata_name: {
                    field_mapping["Test Field 1"]: "Test from API",
                    field_mapping["Test Field 2"]: 777,
                    field_mapping["Test Field 3"]: True
                }
            }
        }
    }]
}

api_url = f"{os.getenv('ATLAN_BASE_URL')}/api/meta/entity/bulk"

print("Sending update via API...")
response = requests.post(api_url, headers=headers, json=update_payload)

if response.status_code in [200, 201]:
    print("✅ API call succeeded")

    # Verify
    updated = client.asset.get_by_guid(asset_guid)
    if hasattr(updated, 'business_attributes') and metadata_name in updated.business_attributes:
        print("✅ METADATA SAVED VIA API!")
        print(f"Values: {updated.business_attributes[metadata_name]}")
    else:
        print("❌ API succeeded but metadata not visible")
else:
    print(f"❌ API failed: {response.status_code}")
    print(response.text[:500])

print("\n" + "="*60)
print("FINAL CHECK")
print("="*60)

final_asset = client.asset.get_by_guid(asset_guid)

if hasattr(final_asset, 'business_attributes'):
    if metadata_name in final_asset.business_attributes:
        print(f"✅ METADATA IS SAVED!")
        print(f"\nGo check the UI: {os.getenv('ATLAN_BASE_URL')}/assets/{asset_guid}/overview")
        print("\nLook for 'Test Genie Metadata' in the sidebar")
    else:
        print(f"❌ Metadata set '{metadata_name}' not found")
        print(f"Available sets: {list(final_asset.business_attributes.keys())}")
else:
    print("❌ No business_attributes at all")

print("\nDone!")