#!/usr/bin/env python3
"""
Script 2: Create Wide World Importers Connection
Purpose: Creates a connection for the wide_world_importers workspace (run ONCE per workspace)
Author: Gene
Date: March 2024

This script creates a connection to represent the wide_world_importers Databricks workspace
where Genie Spaces are stored.
"""

# Standard library imports
import os
import sys
from datetime import datetime

# Third-party imports
from dotenv import load_dotenv
from pyatlan.client.atlan import AtlanClient
from pyatlan.model.assets import Connection
from pyatlan.model.enums import AtlanConnectorType, AtlanConnectionCategory
from pyatlan.model.fluent_search import FluentSearch

print("="*60)
print("DATABRICKS GENIE SPACES - CREATE CONNECTION")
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
    print("  Please ensure .env file contains:")
    print("  - ATLAN_BASE_URL")
    print("  - ATLAN_API_KEY")
    sys.exit(1)

print(f"✓ Environment loaded")
print(f"  Atlan Instance: {ATLAN_BASE_URL}")

# Connection configuration
print("\nStep 2: Defining connection configuration...")

# This should match your Databricks workspace name EXACTLY
CONNECTION_NAME = "wide_world_importers"
CONNECTOR_TYPE = "databricks-genie-spaces"  # The connector we just created

# The ACTUAL wide_world_importers workspace URL
WORKSPACE_URL = "https://dbc-8d941db8-48cd.cloud.databricks.com/"
CONNECTION_DESCRIPTION = f"Databricks workspace: {WORKSPACE_URL} (ap-south-1)"

print(f"  Connection Name: {CONNECTION_NAME}")
print(f"  Connector Type: {CONNECTOR_TYPE}")
print(f"  Description: {CONNECTION_DESCRIPTION}")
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

# Check if connection already exists
print("\nStep 4: Checking if connection already exists...")

# Search for existing connection with same name
search_request = (
    FluentSearch()
    .where(Connection.NAME.eq(CONNECTION_NAME))
    .where(Connection.CONNECTOR_NAME.eq(CONNECTOR_TYPE))
).to_request()

existing_connection = None
try:
    search_results = client.asset.search(search_request)

    for asset in search_results:
        if asset.name == CONNECTION_NAME:
            existing_connection = asset
            print(f"⚠️  Connection '{CONNECTION_NAME}' already exists!")
            print(f"   GUID: {asset.guid}")
            print(f"   Qualified Name: {asset.qualified_name}")
            break

    if not existing_connection:
        print(f"✓ No existing connection found with name '{CONNECTION_NAME}'")
        print("  Proceeding to create new connection...")

except Exception as e:
    print(f"  Note: Could not search for existing connections: {e}")
    print("  Proceeding to create connection anyway...")

# Create the connection (if it doesn't exist)
print("\nStep 5: Creating connection...")

if existing_connection:
    print("  Skipping creation - using existing connection")
    connection_qualified_name = existing_connection.qualified_name
    print(f"  Connection Qualified Name: {connection_qualified_name}")

    # Save the connection info even when using existing
    with open("connection_info.txt", "w") as f:
        f.write(f"CONNECTION_NAME={CONNECTION_NAME}\n")
        f.write(f"CONNECTION_QN={connection_qualified_name}\n")
        f.write(f"WORKSPACE_URL={WORKSPACE_URL}\n")

    print("\n  Connection info saved to connection_info.txt")
else:
    try:
        # Create the connection
        # For custom connector types, we need to construct it carefully
        import time

        # Generate a qualified name with timestamp (Atlan pattern)
        timestamp = str(int(time.time() * 1000))  # Millisecond timestamp
        qualified_name = f"default/{CONNECTOR_TYPE}/{timestamp}"

        to_create = Connection()
        to_create.name = CONNECTION_NAME
        to_create.qualified_name = qualified_name
        to_create.connector_name = CONNECTOR_TYPE  # Set as string for custom connector
        to_create.category = AtlanConnectionCategory.BI  # Set category so UI displays properly

        # IMPORTANT: Add All Admins role so humans can manage the connection
        # This GUID is for the "All Admins" role in your Atlan instance
        ALL_ADMINS_ROLE = "929d9eba-3fa1-4e77-b3d9-1972db4c672c"
        to_create.admin_roles = {ALL_ADMINS_ROLE}

        # Set the description (standard field that exists)
        to_create.description = CONNECTION_DESCRIPTION
        to_create.user_description = f"Genie Spaces from {WORKSPACE_URL}"

        print(f"  Creating connection: {CONNECTION_NAME}")
        print(f"  Connector type: {CONNECTOR_TYPE}")

        # Save the connection
        response = client.asset.save(to_create)

        if response and response.assets_created:
            # assets_created is a method, need to call it
            created_assets = response.assets_created()
            if created_assets and len(created_assets) > 0:
                created_connection = created_assets[0]
                connection_qualified_name = created_connection.qualified_name

                print("✓ Connection created successfully!")
                print(f"  Name: {created_connection.name}")
                print(f"  GUID: {created_connection.guid}")
                print(f"  Qualified Name: {connection_qualified_name}")
            else:
                # If no assets in created list, use the qualified name we generated
                connection_qualified_name = qualified_name
                print("✓ Connection created successfully!")
                print(f"  Qualified Name: {connection_qualified_name}")

            # Save the qualified name to a file for Script 3 to use
            with open("connection_info.txt", "w") as f:
                f.write(f"CONNECTION_NAME={CONNECTION_NAME}\n")
                f.write(f"CONNECTION_QN={connection_qualified_name}\n")
                f.write(f"WORKSPACE_URL={WORKSPACE_URL}\n")

            print("\n  Connection info saved to connection_info.txt")

        else:
            print("✗ Failed to create connection - no response")
            sys.exit(1)

    except Exception as e:
        print(f"✗ Error creating connection: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

# Success summary
print("\n" + "="*60)
print("CONNECTION SETUP COMPLETE")
print("="*60)
print(f"Connection '{CONNECTION_NAME}' is ready for use")
print(f"Workspace URL: {WORKSPACE_URL}")
print(f"Completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print("\nNext steps:")
print("1. Check the connection in Atlan UI")
print("2. Run 03_sync_spaces.py to sync Genie Spaces from this workspace")