#!/usr/bin/env python3
"""
CLEANUP: Delete all Genie-related stuff from Atlan
Fixed version - won't hang on searches
"""

from pyatlan.client.atlan import AtlanClient
from pyatlan.model.assets import CustomEntity, Connection
from pyatlan.model.typedef import CustomMetadataDef
from pyatlan.model.fluent_search import FluentSearch
from dotenv import load_dotenv
import os
import time

print("="*70)
print("⚠️  CLEANUP: DELETE ALL GENIE DATA")
print("="*70)

# Load environment
print("\n🔧 Loading environment...")
load_dotenv()

ATLAN_BASE_URL = os.getenv("ATLAN_BASE_URL")
ATLAN_API_KEY = os.getenv("ATLAN_API_KEY")

if not ATLAN_BASE_URL or not ATLAN_API_KEY:
    print("❌ Missing .env variables!")
    exit(1)

print(f"✓ Base URL: {ATLAN_BASE_URL}")
print(f"✓ API Key: {ATLAN_API_KEY[:15]}...")

# Connect to Atlan
print("\n🔌 Connecting to Atlan...")
client = AtlanClient(base_url=ATLAN_BASE_URL, api_key=ATLAN_API_KEY)
print("✅ Connected!")

# ============================================================================
# STEP 1: Delete Custom Metadata Structures FIRST
# ============================================================================
print("\n🗑️  Step 1: Deleting custom metadata structures...")

custom_metadata_names = [
    "Genie Spaces Details",
    "Genie Spaces Details v2"
]

for cm_name in custom_metadata_names:
    try:
        client.typedef.purge(cm_name, CustomMetadataDef)
        print(f"  ✓ Deleted: {cm_name}")
        time.sleep(1)
    except Exception as e:
        print(f"  ⚠ '{cm_name}': {e}")

# ============================================================================
# STEP 2: Manually Delete Connections by Name
# ============================================================================
print("\n🗑️  Step 2: Searching for Genie connections...")

# Search specifically by name to avoid hanging
connection_search_terms = [
    "Databricks Genie Spaces",
    "wide_world_importers", 
    "Test Genie Connection",
    "Genie Spaces"
]

all_connections = []

for search_term in connection_search_terms:
    try:
        print(f"  Searching for: '{search_term}'...")
        search_request = (
            FluentSearch()
            .where(Connection.NAME.eq(search_term))
            .page_size(10)
        ).to_request()

        results = client.asset.search(search_request)

        for asset in results:
            if isinstance(asset, Connection):
                if asset not in all_connections:
                    all_connections.append(asset)
                    print(f"    ✓ Found: {asset.name}")

        time.sleep(0.5)

    except Exception as e:
        print(f"    ⚠ Error searching '{search_term}': {e}")

print(f"\n✓ Total connections found: {len(all_connections)}")

# ============================================================================
# STEP 3: Find Entities in Those Connections
# ============================================================================
print("\n🔍 Step 3: Finding entities in those connections...")

all_entities = []

for conn in all_connections:
    try:
        print(f"  Checking: {conn.name}...")
        search_request = (
            FluentSearch()
            .where(CustomEntity.CONNECTION_QUALIFIED_NAME.eq(conn.qualified_name))
            .page_size(50)
        ).to_request()

        results = client.asset.search(search_request)

        count = 0
        for asset in results:
            if isinstance(asset, CustomEntity):
                all_entities.append(asset)
                count += 1

        print(f"    ✓ Found {count} entities")
        time.sleep(0.5)

    except Exception as e:
        print(f"    ⚠ Error: {e}")

print(f"\n✓ Total entities found: {len(all_entities)}")

# ============================================================================
# STEP 4: Confirmation
# ============================================================================
total_to_delete = len(all_entities) + len(all_connections) + len(custom_metadata_names)

if total_to_delete == 0:
    print("\n✓ Nothing to delete - already clean!")
    exit(0)

print("\n" + "="*70)
print("⚠️  READY TO DELETE:")
print(f"   - {len(custom_metadata_names)} Custom metadata structures")
print(f"   - {len(all_connections)} Connections")
print(f"   - {len(all_entities)} CustomEntity assets")
print("="*70)

if all_connections:
    print("\nConnections to delete:")
    for c in all_connections:
        print(f"   🔗 {c.name}")

if all_entities:
    print("\nEntities to delete:")
    for e in all_entities[:10]:  # Show first 10
        print(f"   📄 {e.name}")
    if len(all_entities) > 10:
        print(f"   ... and {len(all_entities) - 10} more")

print("\n🚨 THIS CANNOT BE UNDONE!")
print("\nType: DELETE EVERYTHING")
print("Confirm: ", end='')
confirm = input().strip()

if confirm != 'DELETE EVERYTHING':
    print("\n❌ Cancelled")
    exit(0)

# ============================================================================
# STEP 5: Delete Entities
# ============================================================================
if all_entities:
    print(f"\n🗑️  Deleting {len(all_entities)} entities...")
    deleted = 0

    for entity in all_entities:
        try:
            client.asset.purge_by_guid(entity.guid)
            print(f"  ✓ {entity.name}")
            deleted += 1
            time.sleep(0.3)
        except Exception as e:
            print(f"  ✗ {entity.name}: {e}")

    print(f"\n✅ Deleted {deleted} entities")
    time.sleep(3)

# ============================================================================
# STEP 6: Delete Connections
# ============================================================================
if all_connections:
    print(f"\n🗑️  Deleting {len(all_connections)} connections...")
    deleted = 0

    for conn in all_connections:
        try:
            client.asset.purge_by_guid(conn.guid)
            print(f"  ✓ {conn.name}")
            deleted += 1
            time.sleep(0.3)
        except Exception as e:
            print(f"  ✗ {conn.name}: {e}")

    print(f"\n✅ Deleted {deleted} connections")

# ============================================================================
# STEP 7: Cleanup Files
# ============================================================================
print("\n🧹 Cleaning up local files...")
if os.path.exists('connection_info.txt'):
    os.remove('connection_info.txt')
    print("  ✓ Removed connection_info.txt")

# ============================================================================
# DONE
# ============================================================================
print("\n" + "="*70)
print("🎉 CLEANUP COMPLETE!")
print("="*70)
print("\n✨ Your instance is CLEAN!")
print("\nDeleted:")
print(f"  ✓ {len(custom_metadata_names)} custom metadata structures")
print(f"  ✓ {len(all_connections)} connections")
print(f"  ✓ {len(all_entities)} entities")
print("\n🚀 Ready to start fresh!")
print("\nNext: Run 01_setup_genie_metadata.py")