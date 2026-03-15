#!/usr/bin/env python3
"""
Script 19: Verify Which Connection Assets Are Under
Purpose: Check if assets are on OLD or NEW connection
Author: Claude
Date: March 2025

The metadata IS configured correctly for NEW connection.
We need to check if the assets are on the right connection.
"""

import os
from datetime import datetime
from dotenv import load_dotenv
from pyatlan.client.atlan import AtlanClient
from pyatlan.model.assets import CustomEntity
from pyatlan.model.fluent_search import FluentSearch

print("="*60)
print("VERIFY ASSET CONNECTIONS")
print("="*60)

load_dotenv()
client = AtlanClient(
    base_url=os.getenv("ATLAN_BASE_URL"),
    api_key=os.getenv("ATLAN_API_KEY")
)

# The two connections
OLD_CONNECTION = "default/genie-spaces/1772227846"
NEW_CONNECTION = "default/databricks-genie-spaces/1772737488371"

print("\n🔍 Checking asset locations...\n")

# Check OLD connection
print(f"OLD Connection (genie-spaces):")
print(f"  QN: {OLD_CONNECTION}")

old_search = (
    FluentSearch()
    .where(CustomEntity.CONNECTION_QUALIFIED_NAME.eq(OLD_CONNECTION))
    .page_size(100)
).to_request()

old_results = client.asset.search(old_search)
old_assets = old_results.current_page()

print(f"  Assets: {len(old_assets)}")
if old_assets:
    print("  Examples:")
    for asset in old_assets[:3]:
        has_metadata = bool(hasattr(asset, 'business_attributes') and asset.business_attributes)
        print(f"    • {asset.name} (Has metadata: {has_metadata})")

# Check NEW connection
print(f"\nNEW Connection (databricks-genie-spaces with sparkle icon):")
print(f"  QN: {NEW_CONNECTION}")

new_search = (
    FluentSearch()
    .where(CustomEntity.CONNECTION_QUALIFIED_NAME.eq(NEW_CONNECTION))
    .page_size(100)
).to_request()

new_results = client.asset.search(new_search)
new_assets = new_results.current_page()

print(f"  Assets: {len(new_assets)}")
if new_assets:
    print("  Examples:")
    for asset in new_assets[:3]:
        has_metadata = bool(hasattr(asset, 'business_attributes') and asset.business_attributes)
        print(f"    • {asset.name} (Has metadata: {has_metadata})")

# Check specific asset from screenshot
test_guid = "d242c102-8103-426b-b68e-8df8b1d905ff"
print(f"\n📍 Checking specific asset: {test_guid}")

test_asset = client.asset.get_by_guid(test_guid)
print(f"  Name: {test_asset.name}")
print(f"  Connection QN: {test_asset.connection_qualified_name}")

if OLD_CONNECTION in test_asset.connection_qualified_name:
    print("  ❌ This asset is on the OLD connection!")
elif NEW_CONNECTION in test_asset.connection_qualified_name:
    print("  ✅ This asset is on the NEW connection!")

# Check metadata configuration
if hasattr(test_asset, 'business_attributes') and test_asset.business_attributes:
    print(f"  Has metadata: Yes ({len(test_asset.business_attributes)} set)")
    for key in test_asset.business_attributes:
        field_count = len(test_asset.business_attributes[key]) if isinstance(test_asset.business_attributes[key], dict) else 1
        print(f"    • {key}: {field_count} fields")
else:
    print("  Has metadata: No")

print("\n" + "="*60)
print("DIAGNOSIS")
print("="*60)

if len(old_assets) > 0 and len(new_assets) == 0:
    print("\n❌ ALL assets are on the OLD connection!")
    print("✅ Metadata is configured for NEW connection")
    print("\n➡️ SOLUTION: Move assets to the NEW connection")
elif len(old_assets) > 0 and len(new_assets) > 0:
    print("\n⚠️ Assets are SPLIT between connections!")
    print(f"  • {len(old_assets)} on OLD connection")
    print(f"  • {len(new_assets)} on NEW connection")
    print("\n➡️ SOLUTION: Consolidate all assets to NEW connection")
elif len(new_assets) > 0 and len(old_assets) == 0:
    print("\n✅ All assets are on the NEW connection!")
    print("✅ Metadata is configured for NEW connection")
    print("\n🤔 If metadata still not showing, it's a different issue")

print("\n" + "="*60)
print("NEXT STEPS")
print("="*60)

if len(old_assets) > 0:
    print("\n📋 To move assets from OLD to NEW connection:")
    print("   Run: python 09_migrate_assets_to_new_connection.py")
    print("\nOR manually in Atlan UI:")
    print("1. Delete assets from OLD connection")
    print("2. Re-run sync script to create them under NEW connection")

print(f"\nCompleted at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")