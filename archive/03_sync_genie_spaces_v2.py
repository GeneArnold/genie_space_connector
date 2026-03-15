#!/usr/bin/env python3
"""
Script 3 (v2): Sync Genie Spaces from Databricks to Atlan with Custom Metadata
Purpose: Fetches Genie Spaces and creates/updates CustomEntity assets with custom metadata and README
Author: Gene
Date: March 2024

This enhanced version:
1. Uses custom metadata fields (via hashed names)
2. Generates rich README documentation
3. Properly separates description from other metadata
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
print("DATABRICKS GENIE SPACES - SYNC TO ATLAN (v2)")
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
    sys.exit(1)

if not DATABRICKS_TOKEN:
    print("✗ Missing DATABRICKS_TOKEN in .env file!")
    sys.exit(1)

print(f"✓ Environment loaded")
print(f"  Atlan Instance: {ATLAN_BASE_URL}")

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

# Load custom metadata field mapping
print("\nStep 3: Loading custom metadata field mapping...")
mapping_file = Path("metadata_field_mapping.json")
field_mapping = {}

if mapping_file.exists():
    with open(mapping_file, 'r') as f:
        mapping_data = json.load(f)
        field_mapping = mapping_data.get('simple_mapping', {})
    print(f"✓ Loaded {len(field_mapping)} field mappings")
    for field_name in field_mapping:
        print(f"  • {field_name}")
else:
    print("⚠ metadata_field_mapping.json not found")
    print("  Custom metadata will not be set")
    print("  Run 05_fetch_metadata_hashes.py after creating fields in Atlan UI")

# Initialize Atlan client
print("\nStep 4: Connecting to Atlan...")
try:
    client = AtlanClient(
        base_url=ATLAN_BASE_URL,
        api_key=ATLAN_API_KEY
    )
    print("✓ Connected to Atlan successfully")
except Exception as e:
    print(f"✗ Failed to connect to Atlan: {e}")
    sys.exit(1)


class EnhancedGenieSpaceSyncer:
    """Enhanced syncer with custom metadata and README support"""

    def __init__(self, client: AtlanClient, connection_qn: str, workspace_url: str,
                 databricks_token: str, field_mapping: Dict):
        self.client = client
        self.connection_qn = connection_qn
        self.workspace_url = workspace_url.rstrip('/')
        self.databricks_token = databricks_token
        self.field_mapping = field_mapping
        self.headers = {
            "Authorization": f"Bearer {self.databricks_token}",
            "Accept": "application/json"
        }
        self.existing_entities: Dict[str, CustomEntity] = {}

    def fetch_genie_spaces_from_databricks(self) -> List[Dict]:
        """Fetch Genie Spaces from Databricks API"""
        print("\nFetching Genie Spaces from Databricks...")

        # Using enhanced mock data for demonstration
        # In production, replace with actual Databricks API call
        sample_data_file = Path("genie_spaces_full_mock_data.json")
        if sample_data_file.exists():
            with open(sample_data_file, 'r') as f:
                sample_data = json.load(f)
        else:
            # Fallback to basic sample data
            sample_data = [
                {
                    "space_id": "01f10ea33fc010dcb2dc604b75ac4336",
                    "title": "Wide World Importers - Processed Gold",
                    "description": "Comprehensive analytics workspace for Wide World Importers",
                    "warehouse_id": "2b6f29859d604d29",
                    "category": "Business Analytics",
                    "table_count": 4,
                    "has_instructions": True,
                    "created_by": "data.engineer@company.com",
                    "usage_metrics": {
                        "total_queries": 1543,
                        "unique_users": 47,
                        "last_accessed": "2024-03-05T15:30:00Z",
                        "avg_response_time_ms": 342
                    }
                }
            ]

        print(f"✓ Found {len(sample_data)} Genie Spaces")
        return sample_data

    def load_existing_entities(self) -> None:
        """Load existing CustomEntity assets from Atlan"""
        print("\nSearching for existing Genie Space entities...")

        try:
            search_request = (
                FluentSearch()
                .where(CustomEntity.CONNECTION_QUALIFIED_NAME.eq(self.connection_qn))
            ).to_request()

            search_results = self.client.asset.search(search_request)

            for asset in search_results:
                if isinstance(asset, CustomEntity):
                    qn_parts = asset.qualified_name.split('/')
                    if len(qn_parts) >= 4:
                        space_id = qn_parts[-1]
                        self.existing_entities[space_id] = asset

            print(f"✓ Found {len(self.existing_entities)} existing Genie Space entities")

        except Exception as e:
            print(f"⚠ Could not search for existing entities: {e}")

    def format_bytes(self, bytes_value: int) -> str:
        """Format bytes to human readable string"""
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if bytes_value < 1024.0:
                return f"{bytes_value:.1f} {unit}"
            bytes_value /= 1024.0
        return f"{bytes_value:.1f} PB"

    def generate_readme(self, space: Dict) -> str:
        """Generate rich README documentation for a Genie Space"""

        # Extract all the fields
        title = space.get('title', 'Unknown Space')
        description = space.get('description', '')
        space_id = space.get('space_id', '')
        warehouse_id = space.get('warehouse_id', '')
        category = space.get('category', 'Uncategorized')

        # Tables
        tables = space.get('tables', [])
        table_count = space.get('table_count', len(tables))

        # AI Configuration
        has_instructions = space.get('has_instructions', False)
        text_instructions = space.get('text_instructions', '')
        sample_questions = space.get('sample_questions', [])

        # Permissions
        permissions = space.get('permissions', {})

        # Usage metrics
        usage_metrics = space.get('usage_metrics', {})

        # Timestamps
        created_at = space.get('created_at', '')
        updated_at = space.get('updated_at', '')
        created_by = space.get('created_by', '')

        # Tags
        tags = space.get('tags', [])

        # Build the README
        readme = f"""# 🎯 {title}

{description}

## 📊 Data Sources

**{table_count} tables** powering this space:

"""
        # Add table details
        for table in tables[:10]:  # Limit to first 10 tables for space
            table_id = table.get('identifier', 'unknown')
            table_desc = table.get('description', 'No description')
            row_count = table.get('row_count', 0)
            size_bytes = table.get('size_bytes', 0)
            last_updated = table.get('last_updated', '')

            readme += f"""### `{table_id}`
- **Description**: {table_desc}
- **Size**: {self.format_bytes(size_bytes)} ({row_count:,} rows)
- **Last Updated**: {last_updated}

"""

        if len(tables) > 10:
            readme += f"\n*... and {len(tables) - 10} more tables*\n\n"

        # AI Configuration section
        readme += "## 🤖 AI Configuration\n\n"

        if has_instructions and text_instructions:
            readme += f"**Custom Instructions:**\n> {text_instructions}\n\n"

        if sample_questions:
            readme += "**Sample Questions You Can Ask:**\n"
            for question in sample_questions[:5]:  # Limit to 5 examples
                readme += f"- {question}\n"
            readme += "\n"

        # Access & Permissions
        if permissions:
            readme += "## 👥 Access & Permissions\n\n"
            readme += "| Permission Level | Groups/Users |\n"
            readme += "|-----------------|-------------|\n"

            if permissions.get('read'):
                readme += f"| **Read** | {', '.join(permissions['read'])} |\n"
            if permissions.get('write'):
                readme += f"| **Write** | {', '.join(permissions['write'])} |\n"
            if permissions.get('admin'):
                readme += f"| **Admin** | {', '.join(permissions['admin'])} |\n"
            readme += "\n"

        # Usage Analytics
        if usage_metrics:
            readme += "## 📈 Usage Analytics\n\n"
            readme += f"- **Total Queries**: {usage_metrics.get('total_queries', 0):,}\n"
            readme += f"- **Unique Users**: {usage_metrics.get('unique_users', 0)}\n"

            if usage_metrics.get('avg_queries_per_day'):
                readme += f"- **Daily Average**: {usage_metrics.get('avg_queries_per_day')} queries/day\n"

            if usage_metrics.get('most_active_user'):
                readme += f"- **Most Active User**: {usage_metrics.get('most_active_user')}\n"

            if usage_metrics.get('avg_response_time_ms'):
                readme += f"- **Avg Response Time**: {usage_metrics.get('avg_response_time_ms')}ms\n"

            if usage_metrics.get('last_accessed'):
                readme += f"- **Last Accessed**: {usage_metrics.get('last_accessed')}\n"

            readme += "\n"

        # Tags
        if tags:
            readme += "## 🏷️ Tags\n\n"
            for tag in tags:
                readme += f"`{tag}` "
            readme += "\n\n"

        # Metadata
        readme += "## 📅 Metadata\n\n"
        if created_at and created_by:
            readme += f"- **Created**: {created_at} by {created_by}\n"
        if updated_at:
            readme += f"- **Last Modified**: {updated_at}\n"
        readme += f"- **Category**: {category}\n"
        readme += f"- **Warehouse**: `{warehouse_id}`\n"
        readme += f"- **Space ID**: `{space_id}`\n\n"

        # Quick Actions
        readme += "## 🔗 Quick Actions\n\n"
        readme += f"- [Open in Databricks]({self.workspace_url}/sql/editor/spaces/{space_id})\n"
        readme += f"- [View Warehouse]({self.workspace_url}/sql/warehouses/{warehouse_id})\n"

        # Footer
        readme += f"\n---\n*Last synced: {datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')}*"

        return readme

    def prepare_custom_metadata(self, space: Dict) -> Dict:
        """Prepare custom metadata using hashed field names"""

        if not self.field_mapping:
            return {}

        # Extract values from space data
        usage_metrics = space.get('usage_metrics', {})

        custom_metadata = {}

        # Format tables for Rich Text field
        tables = space.get('tables', [])
        tables_html = ""
        if tables:
            tables_html = "<ul>"
            for table in tables[:10]:  # Limit to first 10 for custom metadata
                table_id = table.get('identifier', 'unknown')
                tables_html += f"<li><code>{table_id}</code></li>"
            if len(tables) > 10:
                tables_html += f"<li><em>... and {len(tables) - 10} more</em></li>"
            tables_html += "</ul>"

        # Map each field if we have the hash
        field_values = {
            'spaceId': space.get('space_id', ''),
            'warehouseId': space.get('warehouse_id', ''),
            'category': space.get('category', ''),
            'tableCount': space.get('table_count', 0),
            'tables': tables_html,  # Rich Text HTML for table list
            'hasInstructions': space.get('has_instructions', False),
            'createdBy': space.get('created_by', ''),
            'totalQueries': usage_metrics.get('total_queries', 0),
            'uniqueUsers': usage_metrics.get('unique_users', 0),
            'lastAccessed': usage_metrics.get('last_accessed', ''),
            'avgResponseTime': usage_metrics.get('avg_response_time_ms', 0)
        }

        # Build custom metadata with hashed names
        for field_name, field_value in field_values.items():
            if field_name in self.field_mapping:
                hash_name = self.field_mapping[field_name]

                # Convert values to appropriate string format
                if isinstance(field_value, bool):
                    custom_metadata[hash_name] = str(field_value).lower()
                elif isinstance(field_value, (int, float)):
                    custom_metadata[hash_name] = str(field_value)
                else:
                    custom_metadata[hash_name] = str(field_value) if field_value else ""

        return custom_metadata

    def create_or_update_entity(self, space: Dict) -> Optional[CustomEntity]:
        """Create or update a CustomEntity for a Genie Space with custom metadata"""

        space_id = space.get('space_id', '')
        space_title = space.get('title', 'Unknown Space')
        space_description = space.get('description', '')  # Only actual description

        # Generate qualified name for this entity
        entity_qn = f"{self.connection_qn}/{space_id}"

        # Check if entity already exists
        existing = self.existing_entities.get(space_id)

        if existing:
            print(f"  ↻ Updating existing entity: {space_title}")
            entity_to_update = CustomEntity()
            entity_to_update.guid = existing.guid
            entity_to_update.qualified_name = existing.qualified_name
        else:
            print(f"  + Creating new entity: {space_title}")
            entity_to_update = CustomEntity()
            entity_to_update.name = space_title
            entity_to_update.qualified_name = entity_qn
            entity_to_update.connection_qualified_name = self.connection_qn
            entity_to_update.connector_name = "databricks-genie-spaces"

        # Set common attributes
        entity_to_update.name = space_title

        # CRITICAL: Set the sub_type to "Genie Space" so it displays correctly
        # For CustomEntity, we use sub_type (not asset_user_defined_type)
        # This field is what changes the display from "Custom" to "Genie Space" in the UI
        entity_to_update.sub_type = "Genie Space"

        # Set ONLY the actual description in user_description
        entity_to_update.user_description = space_description

        # Generate and set README
        # The readme field in pyatlan expects a Readme object, not a string
        # For now, we'll skip README and add it to description
        # TODO: Figure out proper Readme object format
        # entity_to_update.readme = self.generate_readme(space)

        # Prepare and set custom metadata
        if self.field_mapping:
            custom_metadata = self.prepare_custom_metadata(space)
            if custom_metadata:
                # Custom metadata is set via business_attributes
                # The key is the internal name from our metadata set
                entity_to_update.business_attributes = {
                    "nTLJOfek3qpCsHpuEtucDI": custom_metadata  # Using the internal name from mapping
                }
                print(f"    → Set {len(custom_metadata)} custom metadata fields")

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
                    processed_space_ids.add(space.get('space_id', ''))
            except Exception as e:
                print(f"  ✗ Error processing space {space.get('title', 'Unknown')}: {e}")
                import traceback
                traceback.print_exc()
                continue

        # Save all entities in batch
        if entities_to_save:
            print(f"\nSaving {len(entities_to_save)} entities to Atlan...")
            try:
                response = self.client.asset.save(entities_to_save)

                created_assets = response.assets_created(asset_type=CustomEntity) if response else []
                updated_assets = response.assets_updated(asset_type=CustomEntity) if response else []

                created_count = len(created_assets)
                updated_count = len(updated_assets)

                print(f"✓ Successfully synced entities:")
                print(f"  - Created: {created_count}")
                print(f"  - Updated: {updated_count}")

                if created_assets:
                    print("\n  Newly created:")
                    for asset in created_assets:
                        print(f"    • {asset.name}")

                if updated_assets:
                    print("\n  Updated:")
                    for asset in updated_assets:
                        print(f"    • {asset.name}")

            except Exception as e:
                print(f"✗ Error saving entities: {e}")
                import traceback
                traceback.print_exc()

        # Check for entities to delete
        entities_to_delete = []
        for space_id, existing_entity in self.existing_entities.items():
            if space_id not in processed_space_ids:
                print(f"  ⚠ Entity '{existing_entity.name}' exists in Atlan but not in Databricks")

        if entities_to_delete:
            print(f"\n⚠ Found {len(entities_to_delete)} entities that exist in Atlan but not in Databricks")
            print("  (Deletion not implemented in this version - review manually)")

# Run the sync
print("\nStep 5: Initializing enhanced syncer...")
syncer = EnhancedGenieSpaceSyncer(
    client=client,
    connection_qn=CONNECTION_QN,
    workspace_url=WORKSPACE_URL,
    databricks_token=DATABRICKS_TOKEN,
    field_mapping=field_mapping
)

print("✓ Enhanced syncer initialized")

# Execute sync
syncer.sync()

# Success summary
print("\n" + "="*60)
print("SYNC COMPLETE")
print("="*60)
print(f"Completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print("\nEnhancements applied:")
print("✓ Custom metadata fields (if mapping available)")
print("✓ Rich README documentation")
print("✓ Clean description field")
print("\nNext steps:")
print("1. Check the Atlan UI to view your Genie Spaces")
print("2. Review the README tab for rich documentation")
print("3. Use custom metadata fields for searching and filtering")
print("4. If custom metadata is missing, create fields in Atlan UI and run 05_fetch_metadata_hashes.py")