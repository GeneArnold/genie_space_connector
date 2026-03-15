#!/usr/bin/env python3
"""
POC Setup Script - Databricks Genie Spaces v2
Creates a clean connector and connection for testing
This is throwaway POC code - not for production!

Creates:
1. Custom connector type: "Databricks Genie Spaces v2"
2. Connection: "Databricks Genie Spaces - Wide World Importers"
3. Links to existing "Genie Spaces Details" metadata

Author: Gene & Claude
Date: March 2025
"""

import os
import sys
import json
import time
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv
from pyatlan.client.atlan import AtlanClient
from pyatlan.model.assets import Connection
from pyatlan.model.enums import AtlanConnectorType

# Load environment
load_dotenv()

ATLAN_BASE_URL = os.getenv("ATLAN_BASE_URL", "https://partner-sandbox.atlan.com")
ATLAN_API_KEY = os.getenv("ATLAN_API_KEY")

if not ATLAN_API_KEY:
    print("❌ Missing ATLAN_API_KEY in .env file")
    sys.exit(1)

print("="*70)
print("POC SETUP - Databricks Genie Spaces v2")
print("="*70)
print(f"Target: {ATLAN_BASE_URL}")
print()

# Initialize client
print("🔌 Connecting to Atlan...")
client = AtlanClient(
    base_url=ATLAN_BASE_URL,
    api_key=ATLAN_API_KEY
)
print("✅ Connected\n")

# ============================================================================
# STEP 1: Create Custom Connector Type
# ============================================================================
print("STEP 1: Creating custom connector type...")

try:
    # Register the v2 connector type
    connector_type = AtlanConnectorType.CREATE_CUSTOM(
        name="DATABRICKS_GENIE_SPACES_V2",
        value="databricks-genie-spaces-v2"
    )
    print("✅ Created connector type: databricks-genie-spaces-v2")
except Exception as e:
    # Might already exist, that's fine
    print(f"ℹ️  Connector type might already exist: {e}")
    # Create reference to it anyway
    try:
        connector_type = AtlanConnectorType("databricks-genie-spaces-v2")
        print("✅ Using existing connector type")
    except:
        # Fall back to creating it a different way if needed
        print("⚠️  Issue with connector type, will try to continue...")

# ============================================================================
# STEP 2: Create Connection
# ============================================================================
print("\nSTEP 2: Creating connection for Wide World Importers...")

# We need an admin user or role - just use a default
# In POC, we'll try without specifying admin if it fails
connection_name = "Databricks Genie Spaces - Wide World Importers"

try:
    # Try to create connection without admin (POC workaround)
    connection = Connection()
    connection.name = connection_name
    connection.connector_name = "databricks-genie-spaces-v2"

    # Try to set qualified_name pattern
    timestamp = int(time.time())
    connection.qualified_name = f"default/databricks-genie-spaces-v2/{timestamp}"

    # Set the sparkles icon
    connection.connector_icon = "https://unpkg.com/ionicons@7.1.0/dist/svg/sparkles-outline.svg"

    # Set admin_users to actual valid username
    connection.admin_users = {"gene.arnold"}  # Your actual username

    # Save the connection
    response = client.asset.save(connection)

    if response.assets_created(asset_type=Connection):
        created_connection = response.assets_created(asset_type=Connection)[0]
        connection_qn = created_connection.qualified_name
        connection_guid = created_connection.guid

        print(f"✅ Connection created successfully!")
        print(f"   Name: {connection_name}")
        print(f"   QN: {connection_qn}")
        print(f"   GUID: {connection_guid}")

        # Save for sync script
        poc_config = {
            "connector_type": "databricks-genie-spaces-v2",
            "connection_name": connection_name,
            "connection_qn": connection_qn,
            "connection_guid": connection_guid,
            "created_at": datetime.now().isoformat(),
            "metadata_set_name": "Genie Spaces Details",
            "note": "POC setup - throwaway code"
        }

        with open("poc_connection_v2.json", "w") as f:
            json.dump(poc_config, f, indent=2)
        print("\n✅ Saved connection info to poc_connection_v2.json")

    else:
        print("❌ Failed to create connection - no assets created")
        print("Response:", response)

except Exception as e:
    print(f"❌ Error creating connection: {e}")

    # Try alternate approach - use Connection.creator with defaults
    print("\nTrying alternate approach...")
    try:
        # Use the creator method with minimal params
        connection = Connection.creator(
            name=connection_name,
            connector_type=AtlanConnectorType.CUSTOM
        )

        # Override the connector name
        connection.connector_name = "databricks-genie-spaces-v2"

        # Set icon
        connection.connector_icon = "https://unpkg.com/ionicons@7.1.0/dist/svg/sparkles-outline.svg"

        # Try without admin specification (will fail but let's see)
        response = client.asset.save(connection)

        if response.assets_created(asset_type=Connection):
            created_connection = response.assets_created(asset_type=Connection)[0]
            connection_qn = created_connection.qualified_name
            print(f"✅ Connection created with alternate method!")
            print(f"   QN: {connection_qn}")

            # Save config
            poc_config = {
                "connector_type": "databricks-genie-spaces-v2",
                "connection_name": connection_name,
                "connection_qn": connection_qn,
                "created_at": datetime.now().isoformat()
            }

            with open("poc_connection_v2.json", "w") as f:
                json.dump(poc_config, f, indent=2)

    except Exception as e2:
        print(f"❌ Alternate approach also failed: {e2}")
        print("\nNOTE: Connection creation requires admin user/role/group.")
        print("You may need to:")
        print("1. Find a valid admin username in your instance")
        print("2. Update the script with: connection.admin_users = {'valid-username'}")
        print("3. Or use the Atlan UI to create the connection manually")

# ============================================================================
# STEP 3: Report Results
# ============================================================================
print("\n" + "="*70)
print("POC SETUP COMPLETE")
print("="*70)

print("\n📋 What was created:")
print("1. Connector Type: databricks-genie-spaces-v2")
print("2. Connection: Wide World Importers (if successful)")
print("3. Config file: poc_connection_v2.json")

print("\n🔍 Existing metadata set to be used:")
print("   'Genie Spaces Details' with 11 fields")

print("\n📝 Next steps:")
print("1. Verify connection was created in UI")
print("2. If connection failed, create manually in UI with:")
print("   - Type: databricks-genie-spaces-v2")
print("   - Name: Databricks Genie Spaces - Wide World Importers")
print("   - Icon: sparkles")
print("3. Update poc_connection_v2.json with correct connection_qn")
print("4. Run sync_genie_spaces_production.py")

print("\n⚠️ REMEMBER: This is all POC throwaway code!")
print("Not for production use.\n")