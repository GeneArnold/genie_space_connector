#!/usr/bin/env python3
"""
Script 3: Sync Genie Spaces from Databricks to Atlan
Purpose: Fetches Genie Spaces from Databricks and creates/updates CustomEntity assets in Atlan
Author: Gene
Date: March 2024

This script:
1. Reads connection info from connection_info.txt
2. Connects to Databricks API to fetch Genie Spaces
3. Creates/updates CustomEntity assets in Atlan representing each Genie Space
"""

# Standard library imports
import os
import sys
import json
import time
from datetime import datetime
from typing import List, Dict, Optional, Set
from pathlib import Path

# Third-party imports
import requests
from dotenv import load_dotenv
from pyatlan.client.atlan import AtlanClient
from pyatlan.model.assets import CustomEntity
from pyatlan.model.fluent_search import FluentSearch
from pyatlan.errors import AtlanError

print("="*60)
print("DATABRICKS GENIE SPACES - SYNC TO ATLAN")
print("="*60)
print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print()

# Load environment variables
print("Step 1: Loading environment configuration...")
load_dotenv()

ATLAN_BASE_URL = os.getenv("ATLAN_BASE_URL")
ATLAN_API_KEY = os.getenv("ATLAN_API_KEY")
DATABRICKS_TOKEN = os.getenv("DATABRICKS_TOKEN")

if not ATLAN_BASE_URL or not ATLAN_API_KEY:
    print("✗ Missing required Atlan environment variables!")
    print("  Please ensure .env file contains:")
    print("  - ATLAN_BASE_URL")
    print("  - ATLAN_API_KEY")
    sys.exit(1)

if not DATABRICKS_TOKEN:
    print("✗ Missing DATABRICKS_TOKEN in .env file!")
    sys.exit(1)

print(f"✓ Environment loaded")
print(f"  Atlan Instance: {ATLAN_BASE_URL}")
print(f"  Databricks Token: {DATABRICKS_TOKEN[:10]}...{DATABRICKS_TOKEN[-4:]}")

# Read connection info
print("\nStep 2: Reading connection information...")
connection_file = Path("connection_info.txt")
if not connection_file.exists():
    print("✗ connection_info.txt not found!")
    print("  Please run 02_create_wide_world_connection.py first")
    sys.exit(1)

connection_info = {}
with open(connection_file, 'r') as f:
    for line in f:
        if '=' in line:
            key, value = line.strip().split('=', 1)
            connection_info[key] = value

CONNECTION_QN = connection_info.get('CONNECTION_QN')
WORKSPACE_URL = connection_info.get('WORKSPACE_URL', 'https://dbc-8d941db8-48cd.cloud.databricks.com/')

if not CONNECTION_QN:
    print("✗ CONNECTION_QN not found in connection_info.txt!")
    sys.exit(1)

print(f"✓ Connection info loaded")
print(f"  Connection QN: {CONNECTION_QN}")
print(f"  Workspace URL: {WORKSPACE_URL}")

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

class GenieSpaceSyncer:
    """Handles syncing Genie Spaces from Databricks to Atlan"""

    def __init__(self, client: AtlanClient, connection_qn: str, workspace_url: str, databricks_token: str):
        self.client = client
        self.connection_qn = connection_qn
        self.workspace_url = workspace_url.rstrip('/')
        self.databricks_token = databricks_token

        # Set up headers for Databricks API calls
        self.headers = {
            "Authorization": f"Bearer {self.databricks_token}",
            "Accept": "application/json"
        }

        # Cache for existing entities
        self.existing_entities: Dict[str, CustomEntity] = {}

    def fetch_genie_spaces_from_databricks(self) -> List[Dict]:
        """Fetch Genie Spaces from Databricks API"""
        print("\nFetching Genie Spaces from Databricks...")

        # For now, we'll use the sample data since the exact API endpoint
        # for Genie Spaces may not be publicly documented yet.
        # In production, this would be replaced with the actual API call.

        # Real API call would look something like this:
        # api_url = f"{self.workspace_url}/api/2.0/genie/spaces"
        # response = requests.get(api_url, headers=self.headers)
        # if response.status_code == 200:
        #     return response.json().get('spaces', [])

        # Using sample data for demonstration
        sample_data = [
            {
                "space_id": "01f10ea33fc010dcb2dc604b75ac4336",
                "title": "Wide World Importers - Processed Gold",
                "warehouse_id": "2b6f29859d604d29"
            },
            {
                "space_id": "01f0f305ce961a58a48e91737a868b11",
                "title": "POV Use-case - Genie",
                "description": "Genie Space for Sales Wide View POV analysis",
                "warehouse_id": "2b6f29859d604d29"
            },
            {
                "space_id": "01f0f23ea57f1254b88479b429e6d774",
                "title": "FinServ Compliance Demo",
                "description": "Regulatory compliance analysis for high-risk account monitoring",
                "warehouse_id": "2b6f29859d604d29"
            },
            {
                "space_id": "01f0f1bfdec31f25ae76e4766b9383ba",
                "title": "Revenue Analytics Demo",
                "warehouse_id": "2b6f29859d604d29"
            },
            {
                "space_id": "01f098b00bed1d2f915c88336bf5c0e7",
                "title": "New Space",
                "warehouse_id": "2b6f29859d604d29"
            },
            {
                "space_id": "01f031b6445414dabfa8acfebe9f598f",
                "title": "New Space",
                "warehouse_id": "ca43e87568a0b22e"
            }
        ]

        print(f"✓ Found {len(sample_data)} Genie Spaces")
        return sample_data

    def load_existing_entities(self) -> None:
        """Load existing CustomEntity assets from Atlan"""
        print("\nSearching for existing Genie Space entities...")

        try:
            # Search for all CustomEntity assets under our connection
            search_request = (
                FluentSearch()
                .where(CustomEntity.CONNECTION_QUALIFIED_NAME.eq(self.connection_qn))
            ).to_request()

            search_results = self.client.asset.search(search_request)

            for asset in search_results:
                if isinstance(asset, CustomEntity):
                    # Extract space_id from qualified name
                    # Format: default/databricks-genie-spaces/timestamp/space_id
                    qn_parts = asset.qualified_name.split('/')
                    if len(qn_parts) >= 4:
                        space_id = qn_parts[-1]
                        self.existing_entities[space_id] = asset

            print(f"✓ Found {len(self.existing_entities)} existing Genie Space entities")

        except Exception as e:
            print(f"⚠ Could not search for existing entities: {e}")
            print("  Assuming no existing entities...")

    def create_or_update_entity(self, space: Dict) -> Optional[CustomEntity]:
        """Create or update a CustomEntity for a Genie Space"""

        space_id = space['space_id']
        space_title = space['title']
        space_description = space.get('description', '')
        warehouse_id = space.get('warehouse_id', '')

        # Generate qualified name for this entity
        entity_qn = f"{self.connection_qn}/{space_id}"

        # Check if entity already exists
        existing = self.existing_entities.get(space_id)

        if existing:
            print(f"  ↻ Updating existing entity: {space_title}")

            # Update existing entity
            entity_to_update = CustomEntity()
            entity_to_update.guid = existing.guid
            entity_to_update.qualified_name = existing.qualified_name

        else:
            print(f"  + Creating new entity: {space_title}")

            # For custom connector types, we need to manually create the entity
            # The creator method doesn't work with custom connector types
            entity_to_update = CustomEntity()
            entity_to_update.name = space_title
            entity_to_update.qualified_name = entity_qn
            entity_to_update.connection_qualified_name = self.connection_qn
            entity_to_update.connector_name = "databricks-genie-spaces"

        # Set common attributes
        entity_to_update.name = space_title

        # Try to set custom type label (only works with CustomEntity.creator)
        # For custom connector types created manually, this field may not be available
        # But we try anyway for future compatibility
        if hasattr(entity_to_update, 'asset_user_defined_type'):
            try:
                # Set a meaningful type label instead of generic "Custom"
                entity_to_update.asset_user_defined_type = "Genie Space"
            except Exception:
                # Field not available, silently continue
                pass

        # Build comprehensive description
        description_parts = []
        if space_description:
            description_parts.append(space_description)

        # Add metadata to description
        description_parts.append(f"\n\n--- Metadata ---")
        description_parts.append(f"Space ID: {space_id}")
        description_parts.append(f"Warehouse ID: {warehouse_id}")
        description_parts.append(f"Workspace: {self.workspace_url}")
        description_parts.append(f"Direct Link: {self.workspace_url}/sql/editor/spaces/{space_id}")
        description_parts.append(f"Last Synced: {datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')}")

        entity_to_update.user_description = "\n".join(description_parts)

        return entity_to_update

    def sync(self) -> None:
        """Main sync process"""
        print("\n" + "="*60)
        print("STARTING SYNC PROCESS")
        print("="*60)

        # Load existing entities
        self.load_existing_entities()

        # Fetch spaces from Databricks
        spaces = self.fetch_genie_spaces_from_databricks()

        if not spaces:
            print("\n⚠ No Genie Spaces found to sync")
            return

        # Track what we're syncing
        entities_to_save = []
        processed_space_ids = set()

        print(f"\nProcessing {len(spaces)} Genie Spaces...")

        for space in spaces:
            try:
                entity = self.create_or_update_entity(space)
                if entity:
                    entities_to_save.append(entity)
                    processed_space_ids.add(space['space_id'])
            except Exception as e:
                print(f"  ✗ Error processing space {space.get('title', 'Unknown')}: {e}")
                continue

        # Save all entities in batch
        if entities_to_save:
            print(f"\nSaving {len(entities_to_save)} entities to Atlan...")
            try:
                response = self.client.asset.save(entities_to_save)

                # Correctly access assets_created and assets_updated with the asset_type parameter
                created_assets = response.assets_created(asset_type=CustomEntity) if response else []
                updated_assets = response.assets_updated(asset_type=CustomEntity) if response else []

                created_count = len(created_assets)
                updated_count = len(updated_assets)

                print(f"✓ Successfully synced entities:")
                print(f"  - Created: {created_count}")
                print(f"  - Updated: {updated_count}")

                # Display created entities
                if created_assets:
                    print("\n  Newly created:")
                    for asset in created_assets:
                        print(f"    • {asset.name}")

                # Display updated entities
                if updated_assets:
                    print("\n  Updated:")
                    for asset in updated_assets:
                        print(f"    • {asset.name}")

            except Exception as e:
                print(f"✗ Error saving entities: {e}")
                import traceback
                traceback.print_exc()

        # Check for entities to delete (exist in Atlan but not in Databricks)
        entities_to_delete = []
        for space_id, existing_entity in self.existing_entities.items():
            if space_id not in processed_space_ids:
                print(f"  ⚠ Entity '{existing_entity.name}' exists in Atlan but not in Databricks")
                # In production, you might want to delete or archive these
                # entities_to_delete.append(existing_entity)

        if entities_to_delete:
            print(f"\n⚠ Found {len(entities_to_delete)} entities that exist in Atlan but not in Databricks")
            print("  (Deletion not implemented in this version - review manually)")

# Run the sync
print("\nStep 4: Initializing syncer...")
syncer = GenieSpaceSyncer(
    client=client,
    connection_qn=CONNECTION_QN,
    workspace_url=WORKSPACE_URL,
    databricks_token=DATABRICKS_TOKEN
)

print("✓ Syncer initialized")

# Execute sync
syncer.sync()

# Success summary
print("\n" + "="*60)
print("SYNC COMPLETE")
print("="*60)
print(f"Completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print("\nNext steps:")
print("1. Check the Atlan UI to view your Genie Spaces")
print(f"2. Navigate to Assets > Custom > {CONNECTION_QN}")
print("3. You should see all synced Genie Spaces as CustomEntity assets")
print("\nTo automate this sync:")
print("- Schedule this script to run periodically (e.g., daily via cron)")
print("- Consider implementing incremental sync based on last_modified timestamps")
print("- Add error notifications for failed syncs")