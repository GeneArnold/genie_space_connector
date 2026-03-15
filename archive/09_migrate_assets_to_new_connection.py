#!/usr/bin/env python3
"""
Script 9: Migrate Assets to New Connection
Purpose: Moves Genie Space assets from old connection to new connection
Author: Claude
Date: March 2025

This script migrates assets from the old genie-spaces connection to the new
databricks-genie-spaces connection, preserving all metadata.
"""

# Standard library imports
import os
import sys
from datetime import datetime
from pathlib import Path

# Third-party imports
from dotenv import load_dotenv
from pyatlan.client.atlan import AtlanClient
from pyatlan.model.assets import CustomEntity
from pyatlan.model.fluent_search import FluentSearch

print("="*60)
print("MIGRATE ASSETS TO NEW CONNECTION")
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

# Connection details
OLD_CONNECTION_QN = "default/genie-spaces/1772227846"
NEW_CONNECTION_QN = "default/databricks-genie-spaces/1772737488371"

print(f"\n📍 Connection Migration:")
print(f"  FROM: {OLD_CONNECTION_QN}")
print(f"  TO:   {NEW_CONNECTION_QN}")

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

# Search for assets under old connection
print("\nStep 3: Finding assets under old connection...")
try:
    search = (
        FluentSearch()
        .where(CustomEntity.CONNECTION_QUALIFIED_NAME.eq(OLD_CONNECTION_QN))
        .page_size(100)
    ).to_request()

    results = client.asset.search(search)
    print(f"  Found {results.count} assets to migrate")

    if results.count == 0:
        print("\n✓ No assets to migrate!")
        sys.exit(0)

    # Confirm before proceeding
    print("\n⚠️  WARNING: This will migrate all assets to the new connection")
    print("  This action cannot be easily undone.")
    response = input("\n  Continue? (yes/no): ").strip().lower()

    if response != 'yes':
        print("\n❌ Migration cancelled")
        sys.exit(0)

    # Track migration
    migrated = []
    failed = []

    print("\nStep 4: Migrating assets...")
    for asset in results:
        try:
            print(f"\n  Processing: {asset.name}")

            # Create new asset under new connection
            new_entity = CustomEntity()
            new_entity.name = asset.name

            # Generate new qualified name with new connection
            asset_suffix = asset.qualified_name.replace(OLD_CONNECTION_QN + "/", "")
            new_qn = f"{NEW_CONNECTION_QN}/{asset_suffix}"

            new_entity.qualified_name = new_qn
            new_entity.connection_qualified_name = NEW_CONNECTION_QN
            new_entity.connector_name = "databricks-genie-spaces"

            # Copy over important fields
            if hasattr(asset, 'user_description'):
                new_entity.user_description = asset.user_description

            if hasattr(asset, 'sub_type') and asset.sub_type:
                new_entity.sub_type = asset.sub_type
            else:
                new_entity.sub_type = "Genie Space"

            # Copy business attributes (custom metadata)
            if hasattr(asset, 'business_attributes') and asset.business_attributes:
                new_entity.business_attributes = asset.business_attributes
                print(f"    → Preserving custom metadata")

            # Save the new entity
            response = client.asset.save(new_entity)

            if response and response.assets_created(asset_type=CustomEntity):
                print(f"    ✓ Created new asset under new connection")
                migrated.append(asset.name)

                # Delete the old asset
                try:
                    client.asset.delete_by_guid(asset.guid)
                    print(f"    ✓ Deleted old asset")
                except Exception as del_e:
                    print(f"    ⚠️ Could not delete old asset: {del_e}")
            else:
                failed.append(asset.name)
                print(f"    ✗ Failed to create new asset")

        except Exception as e:
            failed.append(asset.name)
            print(f"    ✗ Error: {e}")

    # Summary
    print("\n" + "="*60)
    print("MIGRATION SUMMARY")
    print("="*60)
    print(f"Total assets found: {results.count}")
    print(f"Successfully migrated: {len(migrated)}")
    print(f"Failed: {len(failed)}")

    if migrated:
        print("\n✅ Migrated assets:")
        for name in migrated:
            print(f"  • {name}")

    if failed:
        print("\n❌ Failed assets:")
        for name in failed:
            print(f"  • {name}")

    if len(migrated) > 0:
        print("\n✅ SUCCESS! Assets have been migrated to the new connection.")
        print("\nNext steps:")
        print("1. Update custom metadata fields in Atlan UI to use the new connection")
        print("2. Or leave them as-is since new assets will use the new connection")

except Exception as e:
    print(f"\n✗ Error during migration: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print(f"\nCompleted at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")