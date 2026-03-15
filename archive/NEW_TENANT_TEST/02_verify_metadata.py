#!/usr/bin/env python3
"""
VERIFY METADATA IN NEW TENANT
Purpose: Quick check if metadata is working in the new tenant
"""

import os
import json
from pathlib import Path
from dotenv import load_dotenv
from pyatlan.client.atlan import AtlanClient

print("="*60)
print("VERIFY METADATA IN NEW TENANT")
print("="*60)

load_dotenv()
client = AtlanClient(
    base_url=os.getenv("ATLAN_BASE_URL"),
    api_key=os.getenv("ATLAN_API_KEY")
)

# Load test results
results_file = Path("new_tenant_test_results.json")
if not results_file.exists():
    print("✗ Run 01_complete_setup.py first!")
    exit(1)

with open(results_file, 'r') as f:
    test_config = json.load(f)

asset_guid = test_config["created"]["test_asset_guid"]

if not asset_guid:
    print("✗ No test asset found in results")
    exit(1)

print(f"Checking asset: {asset_guid}")
print()

# Fetch the asset
asset = client.asset.get_by_guid(asset_guid)

print("Asset Properties:")
print(f"  Name: {asset.name}")
print(f"  Type: {asset.type_name}")
print(f"  Sub Type: {getattr(asset, 'sub_type', 'None')}")
print(f"  Connection: {asset.connection_qualified_name}")

print("\nMetadata Check:")
if hasattr(asset, 'business_attributes') and asset.business_attributes:
    print("✅ METADATA EXISTS IN BACKEND:")
    for set_name, fields in asset.business_attributes.items():
        print(f"\n  Metadata Set: {set_name}")
        if isinstance(fields, dict):
            for field, value in fields.items():
                # Try to map back to friendly name
                friendly_name = field
                for fname, fhash in test_config.get("field_mapping", {}).items():
                    if fhash == field:
                        friendly_name = fname
                        break
                print(f"    • {friendly_name}: {value}")
else:
    print("❌ NO METADATA FOUND")

print("\n" + "="*60)
print("UI CHECK REQUIRED")
print("="*60)

print(f"\nGo to: {os.getenv('ATLAN_BASE_URL')}/assets/{asset_guid}/overview")
print("\n📋 Checklist:")
print("[ ] Asset shows as 'Genie Space' (not 'Custom')")
print("[ ] 'Test Genie Metadata' appears in the right sidebar")
print("[ ] Metadata fields are visible with values:")
print("    [ ] testField1 = 'Test Value 123'")
print("    [ ] testField2 = 42")
print("    [ ] testField3 = true")

print("\n🔍 Results Interpretation:")
print("\nIf metadata SHOWS in UI:")
print("  → The original tenant has an issue")
print("  → Could be configuration, permissions, or corruption")
print("\nIf metadata DOESN'T show in UI:")
print("  → Platform-wide CustomEntity limitation")
print("  → Need to use different asset type or contact Atlan support")