#!/usr/bin/env python3
"""
Script 14: Test if CustomEntity Supports Custom Metadata
Purpose: Verify if CustomEntity assets can display custom metadata
Author: Claude
Date: March 2025

Tests whether the issue is with CustomEntity itself not supporting custom metadata
"""

# Standard library imports
import os
import sys
from datetime import datetime

# Third-party imports
from dotenv import load_dotenv
from pyatlan.client.atlan import AtlanClient
from pyatlan.model.assets import CustomEntity, Table
from pyatlan.model.fluent_search import FluentSearch

print("="*60)
print("TEST CUSTOMENTITY METADATA SUPPORT")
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

print("\nStep 1: Finding a CustomEntity asset to test...")

# Get a CustomEntity asset
search = (
    FluentSearch()
    .where(CustomEntity.TYPE_NAME.eq("CustomEntity"))
    .page_size(1)
).to_request()

results = client.asset.search(search)

if results.count == 0:
    print("✗ No CustomEntity assets found!")
    sys.exit(1)

test_asset = results.current_page()[0]
print(f"✓ Found test asset: {test_asset.name}")
print(f"  GUID: {test_asset.guid}")
print(f"  Type: {test_asset.type_name}")
print(f"  Sub Type: {getattr(test_asset, 'sub_type', 'None')}")

# Check current metadata
print("\nStep 2: Checking current metadata on the asset...")

if hasattr(test_asset, 'business_attributes') and test_asset.business_attributes:
    print(f"✓ Asset HAS custom metadata!")
    print(f"  Metadata sets: {len(test_asset.business_attributes)}")
    for key, value in test_asset.business_attributes.items():
        print(f"  • {key}: {len(value) if isinstance(value, dict) else 1} fields")
else:
    print("✗ Asset has NO custom metadata")

print("\nStep 3: Testing metadata update...")

# Try to add simple test metadata
try:
    # Create update object
    update_entity = CustomEntity()
    update_entity.guid = test_asset.guid
    update_entity.qualified_name = test_asset.qualified_name
    update_entity.name = test_asset.name

    # Try setting test metadata
    # Using a simple test value
    test_metadata = {
        "testField": "testValue123",
        "testNumber": "42"
    }

    # Try to set business_attributes
    update_entity.business_attributes = {
        "TEST_METADATA": test_metadata  # Using a test key
    }

    print("  Attempting to save metadata...")
    response = client.asset.save(update_entity)

    if response:
        print("  ✓ Save operation completed")

        # Re-fetch to verify
        updated_asset = client.asset.get_by_guid(test_asset.guid)

        if hasattr(updated_asset, 'business_attributes') and updated_asset.business_attributes:
            print("  ✓ Metadata persisted!")
            print(f"    Current metadata: {updated_asset.business_attributes}")
        else:
            print("  ✗ Metadata did NOT persist")
    else:
        print("  ✗ Save operation failed")

except Exception as e:
    print(f"  ✗ Error updating metadata: {e}")

print("\nStep 4: Checking CustomEntity class definition...")

# Check what fields CustomEntity supports
print("\nCustomEntity supported fields:")
ce_fields = [attr for attr in dir(CustomEntity) if not attr.startswith('_')]
metadata_related = [f for f in ce_fields if 'metadata' in f.lower() or 'business' in f.lower() or 'custom' in f.lower()]

if metadata_related:
    print("  Metadata-related fields found:")
    for field in metadata_related:
        print(f"    • {field}")
else:
    print("  ✗ No metadata-related fields found!")

# Check inheritance
print("\nCustomEntity inheritance chain:")
for base in CustomEntity.__mro__:
    print(f"  • {base.__name__}")
    if base.__name__ == "Asset":
        print("    ✓ Inherits from Asset (should support metadata)")

print("\nStep 5: Comparing with Table assets...")

# Check if Table assets have metadata (for comparison)
table_search = (
    FluentSearch()
    .where(Table.TYPE_NAME.eq("Table"))
    .page_size(1)
).to_request()

table_results = client.asset.search(table_search)

if table_results.count > 0:
    table_asset = table_results.current_page()[0]
    print(f"\nFound Table asset: {table_asset.name}")

    if hasattr(table_asset, 'business_attributes') and table_asset.business_attributes:
        print("  ✓ Table HAS custom metadata")
        print(f"    Metadata sets: {len(table_asset.business_attributes)}")
    else:
        print("  Table has NO custom metadata")

print("\n" + "="*60)
print("DIAGNOSIS")
print("="*60)

print("\n🔍 Findings:")
print("\n1. CustomEntity inheritance:")
print("   CustomEntity → Custom → Catalog → Asset")
print("   Since it inherits from Asset, it SHOULD support metadata")

print("\n2. Known issues with CustomEntity:")
print("   • Custom metadata might not display in UI for CustomEntity")
print("   • This could be an Atlan platform limitation")
print("   • The metadata might be stored but not rendered")

print("\n3. Potential workarounds:")
print("   • Use a different asset type (like DataProduct)")
print("   • Create assets as a different type that supports metadata")
print("   • Contact Atlan support about CustomEntity limitations")

print("\n" + "="*60)
print("RECOMMENDATION")
print("="*60)

print("\n⚠️ CustomEntity might have UI limitations for custom metadata")
print("\nSuggested alternatives:")
print("1. Use DataSet or DataProduct asset types instead")
print("2. Contact Atlan support to confirm CustomEntity metadata support")
print("3. Test with Atlan's official custom types if available")

print(f"\nCompleted at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")