#!/usr/bin/env python3
"""
UPDATE TEST ASSET WITH METADATA
Purpose: Add the custom metadata to the existing test asset
"""

import os
import json
from pathlib import Path
from dotenv import load_dotenv
from pyatlan.client.atlan import AtlanClient
from pyatlan.model.assets import CustomEntity

print("="*60)
print("UPDATE ASSET WITH METADATA")
print("="*60)

# Load environment
script_dir = Path(__file__).parent
env_path = script_dir / ".env"
load_dotenv(env_path, override=True)

client = AtlanClient(
    base_url=os.getenv("ATLAN_BASE_URL"),
    api_key=os.getenv("ATLAN_API_KEY")
)

# Load configurations
try:
    with open("new_tenant_test_results.json", "r") as f:
        test_config = json.load(f)
        asset_guid = test_config["created"]["test_asset_guid"]
        print(f"✓ Asset GUID: {asset_guid}")
except:
    print("✗ No test asset found!")
    exit(1)

try:
    with open("metadata_config.json", "r") as f:
        metadata_config = json.load(f)
        metadata_name = metadata_config["metadata_set_name"]
        field_mapping = metadata_config["field_mapping"]
        print(f"✓ Metadata set: {metadata_name}")
except:
    print("✗ Run 02_create_metadata_only.py first!")
    exit(1)

# Fetch the asset
print("\nFetching test asset...")
asset = client.asset.get_by_guid(asset_guid)
print(f"  Name: {asset.name}")
print(f"  Type: {asset.type_name}")
print(f"  Sub Type: {getattr(asset, 'sub_type', 'None')}")

# Build metadata values
print("\nSetting metadata values...")
metadata_values = {}

# Use the hashed field names
if "Test Field 1" in field_mapping:
    metadata_values[field_mapping["Test Field 1"]] = "Test Value 123"
    print(f"  • Test Field 1 = 'Test Value 123'")

if "Test Field 2" in field_mapping:
    metadata_values[field_mapping["Test Field 2"]] = "42"
    print(f"  • Test Field 2 = 42")

if "Test Field 3" in field_mapping:
    metadata_values[field_mapping["Test Field 3"]] = "true"
    print(f"  • Test Field 3 = true")

# Update the asset
print("\nUpdating asset with metadata...")
update = CustomEntity()
update.guid = asset.guid
update.qualified_name = asset.qualified_name
update.name = asset.name

# Set the metadata
update.business_attributes = {
    metadata_name: metadata_values
}

try:
    response = client.asset.save(update)
    print("✅ Asset updated with metadata!")

    # Verify it saved
    print("\nVerifying metadata was saved...")
    updated = client.asset.get_by_guid(asset_guid)

    if hasattr(updated, 'business_attributes') and updated.business_attributes:
        print("✅ Metadata confirmed in backend:")
        for set_name, fields in updated.business_attributes.items():
            if set_name == metadata_name:
                print(f"\n  Set: {set_name}")
                for field, value in fields.items():
                    # Map back to friendly name
                    friendly = field
                    for fname, fhash in field_mapping.items():
                        if fhash == field:
                            friendly = fname
                            break
                    print(f"    • {friendly}: {value}")

    print("\n" + "="*60)
    print("🎯 FINAL TEST!")
    print("="*60)

    print(f"\n🌐 GO TO THE UI NOW:")
    print(f"  {os.getenv('ATLAN_BASE_URL')}/assets/{asset_guid}/overview")

    print("\n📋 CHECK:")
    print("[ ] Asset shows as 'Genie Space' (not 'Custom')")
    print("[ ] 'Test Genie Metadata' appears in the right sidebar")
    print("[ ] You can see these fields:")
    print("    [ ] Test Field 1 = 'Test Value 123'")
    print("    [ ] Test Field 2 = 42")
    print("    [ ] Test Field 3 = true")

    print("\n🔍 RESULTS:")
    print("\nIf metadata SHOWS in UI (fs3.atlan.com):")
    print("  → Partner-sandbox has a tenant-specific issue!")
    print("  → Contact Atlan support about partner-sandbox")

    print("\nIf metadata DOESN'T show in UI (fs3.atlan.com):")
    print("  → Platform-wide CustomEntity limitation!")
    print("  → CustomEntity doesn't support metadata display in UI")
    print("  → Need to use different asset type or CSV import")

except Exception as e:
    print(f"✗ Error: {e}")

print("\nDone!")