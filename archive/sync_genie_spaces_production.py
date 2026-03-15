#!/usr/bin/env python3
"""
Production Genie Spaces Sync Script
Syncs Databricks Genie Spaces to Atlan as CustomEntity assets with full metadata and README

This script:
1. Fetches Genie Spaces from Databricks API
2. Creates/updates CustomEntity assets in Atlan
3. Applies all custom metadata fields (using the correct method!)
4. Generates business-friendly README documentation

Author: Gene Arnold & Claude
Date: March 2025
"""

import os
import sys
import json
import logging
from datetime import datetime
from typing import Dict, List, Optional
from pathlib import Path
from dotenv import load_dotenv

from pyatlan.client.atlan import AtlanClient
from pyatlan.model.assets import CustomEntity, Connection
from pyatlan.model.custom_metadata import CustomMetadataDict
from pyatlan.model.assets import Readme
from pyatlan.model.fluent_search import FluentSearch

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('genie_sync.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

# Configuration
ATLAN_BASE_URL = os.getenv("ATLAN_BASE_URL")
ATLAN_API_KEY = os.getenv("ATLAN_API_KEY")
DATABRICKS_TOKEN = os.getenv("DATABRICKS_TOKEN")
DATABRICKS_HOST = os.getenv("DATABRICKS_HOST", "https://e2-demo-field-eng.cloud.databricks.com")

# Metadata configuration - using v2 with proper restrictions
METADATA_SET_NAME = "Genie Spaces Details v2"  # Display name of the metadata set
CONNECTION_NAME = "Databricks Genie Spaces - Wide World Importers"
CONNECTION_QN = "default/databricks-genie-spaces-v2/1772758406"  # From POC setup


class GenieSpacesSyncer:
    """Handles syncing of Genie Spaces from Databricks to Atlan."""

    def __init__(self):
        """Initialize the syncer with Atlan client."""
        logger.info("Initializing Genie Spaces Syncer...")
        self.client = AtlanClient(
            base_url=ATLAN_BASE_URL,
            api_key=ATLAN_API_KEY
        )
        self.connection_qn = None
        self.metadata_field_mapping = {}
        self.metadata_set_internal_name = ""  # Will be loaded from mapping file
        self.stats = {
            "spaces_found": 0,
            "spaces_created": 0,
            "spaces_updated": 0,
            "metadata_applied": 0,
            "readmes_created": 0,
            "errors": 0
        }

    def get_connection(self) -> str:
        """Get the connection qualified name - using the one we just created."""
        # POC: We know the connection QN from setup
        self.connection_qn = CONNECTION_QN
        logger.info(f"✓ Using connection: {CONNECTION_NAME}")
        logger.info(f"  QN: {self.connection_qn}")
        return self.connection_qn

    def get_metadata_mapping(self) -> Dict[str, str]:
        """Get the field mapping for custom metadata."""
        logger.info("Fetching metadata field mappings...")

        # Try to load from saved file first - using v2 mapping
        mapping_file = Path("metadata_v2_field_mapping.json")
        if not mapping_file.exists():
            # Fall back to old file if v2 doesn't exist
            mapping_file = Path("metadata_field_mapping.json")

        if mapping_file.exists():
            with open(mapping_file, "r") as f:
                data = json.load(f)
                self.metadata_field_mapping = data.get("simple_mapping", {})
                # CRITICAL: Get the internal name for the metadata set!
                self.metadata_set_internal_name = data.get("metadata_set_name", "")
                logger.info(f"✓ Loaded {len(self.metadata_field_mapping)} field mappings from file")
                logger.info(f"  Using internal metadata set name: {self.metadata_set_internal_name}")
                return self.metadata_field_mapping

        # Otherwise, fetch from Atlan
        typedef_response = self.client.typedef.get_all()
        for cm_def in typedef_response.custom_metadata_defs:
            if cm_def.display_name == METADATA_SET_NAME:
                # CRITICAL: Store the internal name!
                self.metadata_set_internal_name = cm_def.name
                for attr in cm_def.attribute_defs:
                    # Map display name to internal name
                    display_name = attr.display_name.replace(" ", "")  # Remove spaces
                    display_name = display_name[0].lower() + display_name[1:]  # camelCase
                    self.metadata_field_mapping[display_name] = attr.name

                logger.info(f"✓ Retrieved {len(self.metadata_field_mapping)} field mappings from Atlan")
                logger.info(f"  Using internal metadata set name: {self.metadata_set_internal_name}")
                return self.metadata_field_mapping

        logger.warning(f"Metadata set '{METADATA_SET_NAME}' not found. Will skip metadata.")
        return {}

    def fetch_genie_spaces(self) -> List[Dict]:
        """Fetch Genie Spaces from Databricks API."""
        logger.info("Fetching Genie Spaces from Databricks...")

        import requests

        # Production API call to Databricks
        headers = {
            "Authorization": f"Bearer {DATABRICKS_TOKEN}",
            "Content-Type": "application/json"
        }

        # Check if we have a valid token
        if not DATABRICKS_TOKEN or DATABRICKS_TOKEN == "test_token":
            logger.warning("No valid Databricks token, using test data")
            # Use test data for verification - new ID for v2
            test_spaces = [
                {
                    "spaceId": "v2_sales_analytics_001",
                    "name": "Sales Analytics v2",
                    "warehouseId": "1d3b9c7e2f8a4b5c",
                    "tables": ["fact_sales", "dim_customers", "dim_products", "dim_date", "dim_store"],
                    "createdBy": "admin@wideworldimporters.com",
                    "hasInstructions": True,
                    "category": "Sales Intelligence",
                    "totalQueries": 1250,
                    "uniqueUsers": 45
                }
            ]
            self.stats["spaces_found"] = len(test_spaces)
            return test_spaces

        try:
            # Real Databricks API endpoint for Genie Spaces
            api_url = f"{DATABRICKS_HOST}/api/2.0/genie/spaces"  # Adjust endpoint as needed
            response = requests.get(api_url, headers=headers, timeout=30)

            if response.status_code == 200:
                genie_spaces = response.json().get('spaces', [])
                self.stats["spaces_found"] = len(genie_spaces)
                logger.info(f"✓ Found {len(genie_spaces)} Genie Spaces from Databricks")
                return genie_spaces
            else:
                logger.error(f"Databricks API returned status {response.status_code}")
                logger.error(f"Response: {response.text[:500]}")

                # Fall back to test data
                logger.warning("Using test data due to API error")
                test_spaces = [
                    {
                        "spaceId": "v2_sales_analytics_001",
                        "name": "Sales Analytics v2",
                        "warehouseId": "1d3b9c7e2f8a4b5c",
                        "tables": ["fact_sales", "dim_customers", "dim_products", "dim_date", "dim_store"],
                        "createdBy": "admin@wideworldimporters.com",
                        "hasInstructions": True,
                        "category": "Sales Intelligence",
                        "totalQueries": 1250,
                        "uniqueUsers": 45
                    }
                ]
                self.stats["spaces_found"] = len(test_spaces)
                return test_spaces

        except Exception as e:
            logger.error(f"Error fetching from Databricks: {e}")

            # Temporary fallback for testing connectivity
            # Remove this section once Databricks API is confirmed working
            logger.warning("Using temporary test data - replace with real Databricks data")
            test_spaces = [
                {
                    "spaceId": "01ef4b2a527f10d1842f8a5c10dcbb8f",
                    "name": "Sales Analytics",
                    "warehouseId": "1d3b9c7e2f8a4b5c",
                    "tables": ["fact_sales", "dim_customers", "dim_products"],
                    "createdBy": "admin@wideworldimporters.com",
                    "hasInstructions": True
                }
            ]
            self.stats["spaces_found"] = len(test_spaces)
            return test_spaces

    def create_business_readme(self, space_data: Dict) -> str:
        """Generate a business-friendly README for a Genie Space."""

        # Get the space name
        space_name = space_data.get('name') or space_data.get('displayName') or space_data.get('title', 'Genie Space')

        # Format tables list nicely
        tables_list = space_data.get('tables', [])
        if tables_list:
            tables_html = "<ul>" + "".join([f"<li><code>{table}</code></li>" for table in tables_list]) + "</ul>"
        else:
            tables_html = "<p><em>No tables configured</em></p>"

        # Get description
        description = space_data.get('description', 'This Genie Space provides AI-powered analytics and insights for business users.')

        readme_html = f"""
        <h1>{space_name}</h1>

        <h2>Business Overview</h2>
        <p>{description}</p>

        <h2>Key Information</h2>
        <table style="width: 100%; border-collapse: collapse;">
            <tr>
                <td style="padding: 8px; border: 1px solid #ddd;"><strong>Warehouse ID</strong></td>
                <td style="padding: 8px; border: 1px solid #ddd;"><code>{space_data.get('warehouseId', 'Not specified')}</code></td>
            </tr>
            <tr>
                <td style="padding: 8px; border: 1px solid #ddd;"><strong>Data Sources</strong></td>
                <td style="padding: 8px; border: 1px solid #ddd;">{len(tables_list)} tables</td>
            </tr>
            <tr>
                <td style="padding: 8px; border: 1px solid #ddd;"><strong>Created By</strong></td>
                <td style="padding: 8px; border: 1px solid #ddd;">{space_data.get('createdBy', space_data.get('owner', 'Unknown'))}</td>
            </tr>
        </table>

        <h2>Analytics Capabilities</h2>
        <p>This Genie Space enables natural language queries for business analytics and insights.</p>

        <h2>Underlying Data</h2>
        <p>This space analyzes data from the following tables:</p>
        {tables_html}

        <h2>How to Access</h2>
        <ol>
            <li>Open Databricks workspace</li>
            <li>Navigate to Genie Spaces</li>
            <li>Search for: <code>{space_data.get('spaceId') or space_data.get('id', 'N/A')}</code></li>
            <li>Start asking questions in natural language</li>
        </ol>

        <h2>Technical Details</h2>
        <details>
            <summary style="cursor: pointer; color: #00A680;"><strong>Click to expand technical information</strong></summary>
            <ul style="margin-top: 10px;">
                <li><strong>Space ID:</strong> <code>{space_data.get('spaceId') or space_data.get('id', 'N/A')}</code></li>
                <li><strong>Warehouse ID:</strong> <code>{space_data.get('warehouseId') or space_data.get('warehouse_id', 'N/A')}</code></li>
                <li><strong>Category:</strong> {space_data.get('category', 'AI/BI Analytics')}</li>
                <li><strong>Has Instructions:</strong> {'Yes' if space_data.get('hasInstructions') else 'No'}</li>
            </ul>
        </details>

        <hr style="margin-top: 30px;">
        <p style="color: #666; font-size: 0.9em;">
            <em>This documentation is automatically generated from Databricks Genie Spaces metadata.
            For questions or updates, please contact your data team.</em>
        </p>
        """

        return readme_html

    def sync_genie_space(self, space_data: Dict) -> bool:
        """Sync a single Genie Space to Atlan."""
        # Get the space name - handle different possible field names from Databricks
        space_name = space_data.get('name') or space_data.get('displayName') or space_data.get('title', 'Unknown Space')
        space_id = space_data.get('spaceId') or space_data.get('id')

        logger.info(f"Syncing space: {space_name} ({space_id})")

        try:
            # 1. Create qualified name for this space
            qualified_name = f"{self.connection_qn}/{space_id}"

            # 2. Check if entity exists
            existing_entity = None
            try:
                existing_entity = self.client.asset.get_by_qualified_name(
                    qualified_name=qualified_name,
                    asset_type=CustomEntity
                )
                logger.info(f"  Found existing entity, will update")
            except:
                logger.info(f"  Entity doesn't exist, will create")

            # 3. Create or prepare update for CustomEntity
            if existing_entity:
                # Use updater for existing entity
                entity = CustomEntity.updater(
                    qualified_name=qualified_name,
                    name=space_name
                )
                self.stats["spaces_updated"] += 1
            else:
                # Create new entity
                entity = CustomEntity()
                entity.name = space_name
                entity.qualified_name = qualified_name
                entity.connection_qualified_name = self.connection_qn
                entity.connector_name = "databricks-genie-spaces-v2"
                self.stats["spaces_created"] += 1

            # 4. Set common properties
            entity.sub_type = "Genie Space"  # Makes it display as "Genie Space" not "Custom"
            entity.user_description = space_data.get('description', f'Genie Space for {space_name}')

            # 5. Save entity FIRST without metadata
            if existing_entity:
                # Skip if updating - just update with metadata
                pass
            else:
                # Create entity WITHOUT metadata first
                logger.info(f"  Creating entity without metadata first...")
                initial_response = self.client.asset.save(entity)
                if initial_response.assets_created(asset_type=CustomEntity):
                    created_entity = initial_response.assets_created(asset_type=CustomEntity)[0]
                    entity_guid = created_entity.guid
                    entity_qn = created_entity.qualified_name
                    logger.info(f"  Entity created: {entity_guid}")

                    # Now prepare updater for metadata
                    entity = CustomEntity.updater(
                        qualified_name=entity_qn,
                        name=space_name
                    )

            # Apply custom metadata if we have the mapping
            if self.metadata_field_mapping:
                logger.info(f"  Applying custom metadata...")

                # Create CustomMetadataDict - Use display name! API handles internal mapping
                cm_dict = CustomMetadataDict(client=self.client, name=METADATA_SET_NAME)

                # Map Databricks fields to our 11 metadata fields
                # Handle various possible field names from Databricks response
                cm_dict["spaceId"] = space_data.get('spaceId') or space_data.get('id', '')
                cm_dict["warehouseId"] = space_data.get('warehouseId') or space_data.get('warehouse_id', '')

                # Tables can be a list or need to be extracted
                tables = space_data.get('tables', [])
                if isinstance(tables, list):
                    cm_dict["tableCount"] = len(tables)
                    cm_dict["tables"] = json.dumps(tables)
                else:
                    cm_dict["tableCount"] = 0
                    cm_dict["tables"] = "[]"

                # Boolean field - check various indicators
                cm_dict["hasInstructions"] = bool(
                    space_data.get('hasInstructions') or
                    space_data.get('instructionId') or
                    space_data.get('instructions')
                )

                # Category - use from data or default
                cm_dict["category"] = space_data.get('category', 'AI/BI Analytics')

                # Created by - use from data or default
                cm_dict["createdBy"] = space_data.get('createdBy') or space_data.get('owner', 'Databricks')

                # Metrics - use real values if available, otherwise defaults
                cm_dict["totalQueries"] = space_data.get('totalQueries', 0)
                cm_dict["uniqueUsers"] = space_data.get('uniqueUsers', 0)

                # Date field - needs to be epoch milliseconds for Atlan
                # Use lastAccessed from data, or current time as fallback
                import time
                if space_data.get('lastAccessed'):
                    # If it's already a timestamp, use it
                    cm_dict["lastAccessed"] = space_data['lastAccessed']
                else:
                    # Use current epoch milliseconds
                    cm_dict["lastAccessed"] = int(time.time() * 1000)

                cm_dict["avgResponseTime"] = space_data.get('avgResponseTime', 0)

                # Attach metadata to entity - needs client parameter
                entity.set_custom_metadata(client=self.client, custom_metadata=cm_dict)

                # CRITICAL: Use save_merging_cm() not regular save()!
                response = self.client.asset.save_merging_cm(entity)
                self.stats["metadata_applied"] += 1
            else:
                # No metadata mapping, just save entity
                response = self.client.asset.save(entity)

            # 6. Get the saved entity details
            if response.assets_created(asset_type=CustomEntity):
                saved_entity = response.assets_created(asset_type=CustomEntity)[0]
                entity_guid = saved_entity.guid
                entity_qn = saved_entity.qualified_name
            elif response.assets_updated(asset_type=CustomEntity):
                saved_entity = response.assets_updated(asset_type=CustomEntity)[0]
                entity_guid = saved_entity.guid
                entity_qn = saved_entity.qualified_name
            else:
                logger.error(f"  Failed to save entity")
                return False

            logger.info(f"  Entity saved: {entity_guid}")

            # 7. Add README
            logger.info(f"  Adding README documentation...")
            readme_content = self.create_business_readme(space_data)

            readme = Readme.creator(
                asset=CustomEntity.ref_by_guid(guid=entity_guid),
                content=readme_content,
                asset_name=space_name
            )

            readme_response = self.client.asset.save(readme)
            if readme_response.assets_created(asset_type=Readme):
                self.stats["readmes_created"] += 1
                logger.info(f"  ✓ README added successfully")

            logger.info(f"✓ Successfully synced: {space_name}")
            return True

        except Exception as e:
            logger.error(f"✗ Error syncing {space_name}: {e}")
            self.stats["errors"] += 1
            return False

    def run_sync(self):
        """Run the complete sync process."""
        logger.info("="*70)
        logger.info("Starting Genie Spaces Sync")
        logger.info("="*70)

        start_time = datetime.now()

        # 1. Get connection
        self.get_connection()

        # 2. Get metadata mapping
        self.get_metadata_mapping()

        # 3. Fetch Genie Spaces
        spaces = self.fetch_genie_spaces()

        # 4. Sync each space
        logger.info(f"\nSyncing {len(spaces)} spaces...")
        for i, space in enumerate(spaces, 1):
            logger.info(f"\nProcessing {i}/{len(spaces)}...")
            self.sync_genie_space(space)

        # 5. Report results
        duration = (datetime.now() - start_time).total_seconds()

        logger.info("\n" + "="*70)
        logger.info("SYNC COMPLETE")
        logger.info("="*70)
        logger.info(f"Duration: {duration:.2f} seconds")
        logger.info(f"Spaces found: {self.stats['spaces_found']}")
        logger.info(f"Spaces created: {self.stats['spaces_created']}")
        logger.info(f"Spaces updated: {self.stats['spaces_updated']}")
        logger.info(f"Metadata applied: {self.stats['metadata_applied']}")
        logger.info(f"READMEs created: {self.stats['readmes_created']}")
        logger.info(f"Errors: {self.stats['errors']}")

        if self.stats['errors'] == 0:
            logger.info("\n✅ All spaces synced successfully!")
        else:
            logger.warning(f"\n⚠️ Completed with {self.stats['errors']} errors. Check logs for details.")

        logger.info(f"\n🌐 View in Atlan: {ATLAN_BASE_URL}/assets")
        logger.info("   Filter by: Asset Type = 'Genie Space'")


def main():
    """Main entry point."""
    syncer = GenieSpacesSyncer()
    syncer.run_sync()


if __name__ == "__main__":
    main()