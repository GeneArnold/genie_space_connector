#!/usr/bin/env python3
"""
Script 6: Fix Asset Types for Existing Genie Spaces
Purpose: Updates existing CustomEntity assets to have the correct asset_user_defined_type
Author: Claude
Date: March 2025

This script fixes assets that were created without the asset_user_defined_type field,
which causes them to display as "Custom" instead of "Genie Space" in the UI.
"""

# Standard library imports
import os
import sys
import json
from datetime import datetime
from pathlib import Path

# Third-party imports
from dotenv import load_dotenv
from pyatlan.client.atlan import AtlanClient
from pyatlan.model.assets import CustomEntity
from pyatlan.model.fluent_search import FluentSearch

print("="*60)
print("FIX ASSET TYPES FOR GENIE SPACES")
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

# Load connection info
print("\nStep 2: Loading connection information...")
connection_file = Path("connection_info.txt")

if not connection_file.exists():
    print("✗ connection_info.txt not found!")
    print("  Please run 02_create_wide_world_connection.py first")
    sys.exit(1)

with open(connection_file, 'r') as f:
    lines = f.readlines()
    connection_qn = None
    for line in lines:
        if line.startswith("CONNECTION_QN="):
            connection_qn = line.split("=", 1)[1].strip()
            break

if not connection_qn:
    print("✗ Could not find CONNECTION_QN in connection_info.txt")
    sys.exit(1)

print(f"✓ Connection QN: {connection_qn}")

# Initialize Atlan client
print("\nStep 3: Connecting to Atlan...")
try:
    client = AtlanClient(
        base_url=ATLAN_BASE_URL,
        api_key=ATLAN_API_KEY
    )
    print("✓ Connected to Atlan successfully")
except Exception as e:
    print(f"✗ Failed to connect to Atlan: {e}")
    sys.exit(1)

# Search for existing CustomEntity assets
print("\nStep 4: Finding existing Genie Space assets...")
try:
    # Search for all CustomEntity assets under our connection
    search = (
        FluentSearch()
        .where(CustomEntity.CONNECTION_QUALIFIED_NAME.eq(connection_qn))
        .page_size(100)
    ).to_request()

    results = client.asset.search(search)

    print(f"  Found {results.count} existing assets")

    # Track updates
    updated_count = 0
    already_correct = 0
    failed_updates = []

    print("\nStep 5: Updating asset types...")
    for asset in results:
        try:
            # Check current state - for CustomEntity we use sub_type
            current_type = getattr(asset, 'sub_type', None)

            if current_type == "Genie Space":
                already_correct += 1
                print(f"  ✓ {asset.name} - already correct")
                continue

            # Create update object
            entity_to_update = CustomEntity()
            entity_to_update.guid = asset.guid
            entity_to_update.qualified_name = asset.qualified_name
            entity_to_update.name = asset.name  # Name is mandatory for updates

            # Set the correct sub_type for CustomEntity
            # This is what controls the display label in the UI
            entity_to_update.sub_type = "Genie Space"

            # Save the update
            response = client.asset.save(entity_to_update)

            if response and response.assets_updated(asset_type=CustomEntity):
                updated_count += 1
                print(f"  ✓ Updated: {asset.name}")
            else:
                failed_updates.append(asset.name)
                print(f"  ✗ Failed to update: {asset.name}")

        except Exception as e:
            failed_updates.append(asset.name)
            print(f"  ✗ Error updating {asset.name}: {e}")

    # Summary
    print("\n" + "="*60)
    print("UPDATE SUMMARY")
    print("="*60)
    print(f"Total assets found: {results.count}")
    print(f"Already correct: {already_correct}")
    print(f"Successfully updated: {updated_count}")
    print(f"Failed updates: {len(failed_updates)}")

    if failed_updates:
        print("\nFailed assets:")
        for name in failed_updates:
            print(f"  • {name}")

    if updated_count > 0:
        print("\n✅ SUCCESS! Asset types have been fixed.")
        print("\nCustom metadata should now be visible in the Atlan UI.")
        print("Refresh the asset pages to see the changes.")
    elif already_correct == results.count:
        print("\n✅ All assets already have the correct type!")
    else:
        print("\n⚠ Some assets could not be updated. Check the errors above.")

except Exception as e:
    print(f"\n✗ Error during search/update: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print(f"\nCompleted at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")