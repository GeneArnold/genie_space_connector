#!/usr/bin/env python3
"""
Test Script - Following IOT Example Exactly
============================================

This script follows the IOT example pattern exactly to test
if we can create CustomEntity assets properly.
"""

import os
from dotenv import load_dotenv
from pyatlan.client.atlan import AtlanClient
from pyatlan.model.assets import Connection, CustomEntity
from pyatlan.model.enums import AtlanConnectorType
from pyatlan.errors import AtlanError

# Load environment variables
load_dotenv()


def test_custom_entity_creation():
    """Test creating a CustomEntity following the IOT example exactly"""

    print("="*60)
    print("Testing CustomEntity Creation")
    print("="*60)

    # Step 1: Setup custom connector type
    print("\n1. Setting up custom connector type...")
    try:
        AtlanConnectorType.CREATE_CUSTOM(
            name="GENIE_SPACES",     # Python enum name (uppercase)
            value="genie-spaces"      # API value (lowercase)
        )
        print("   ✓ Created custom connector type: genie-spaces")
    except Exception as e:
        print(f"   ℹ Connector type exists or error: {e}")
        # Continue anyway - it might already exist

    # Step 2: Create connection
    print("\n2. Creating connection...")
    client = AtlanClient()

    try:
        # Get admin role
        admin_role_guid = client.role_cache.get_id_for_name("$admin")
        print(f"   ✓ Got admin role: {admin_role_guid}")

        # Create connection (following IOT example exactly)
        connection = Connection.creator(
            name="Test Genie Connection",
            connector_type=AtlanConnectorType.GENIE_SPACES,
            admin_roles=[admin_role_guid],
            client=client
        )

        # Add description
        connection.description = "Test connection for Genie Spaces"

        # Save connection
        print("   Saving connection...")
        response = client.asset.save(connection)

        if response.assets_created(asset_type=Connection):
            created_conn = response.assets_created(asset_type=Connection)[0]
            connection_qn = created_conn.qualified_name
            print(f"   ✓ Created connection: {created_conn.name}")
            print(f"   Qualified Name: {connection_qn}")
        else:
            # Might be updated or already exists
            print("   ℹ Connection exists or was updated")
            # Use a fallback QN
            connection_qn = "default/genie-spaces/test-genie-connection"

    except AtlanError as e:
        print(f"   ✗ Error with connection: {e}")
        # Try to continue with expected QN
        connection_qn = "default/genie-spaces/test-genie-connection"

    # Step 3: Create a simple CustomEntity
    print("\n3. Creating CustomEntity asset...")

    try:
        # Create entity (following IOT example pattern)
        entity = CustomEntity.creator(
            name="Test Genie Space",
            connection_qualified_name=connection_qn
        )

        # Add description
        entity.user_description = "This is a test Genie Space entity"

        # Set custom type label (this is a standard field)
        entity.asset_user_defined_type = "Genie Space"

        # Save entity
        print("   Saving CustomEntity...")
        response = client.asset.save(entity)

        if response.assets_created(asset_type=CustomEntity):
            created = response.assets_created(asset_type=CustomEntity)[0]
            print(f"   ✓ SUCCESS! Created CustomEntity: {created.name}")
            print(f"   GUID: {created.guid}")
            print(f"   Qualified Name: {created.qualified_name}")
        else:
            print("   ℹ Entity was updated or already exists")

    except AtlanError as e:
        print(f"   ✗ ERROR creating CustomEntity: {e}")
        print("\n   This is likely a PERMISSIONS issue!")
        print("   The API key needs permission to create CustomEntity assets.")

    print("\n" + "="*60)
    print("Test Complete")
    print("="*60)

    print("\nIf you got a permission error:")
    print("1. Go to Atlan UI → Governance → Access Control")
    print("2. Find your API key's persona/role")
    print("3. Grant permissions for:")
    print("   - CustomEntity (Create, Update, Read)")
    print("   - Connection (Create, Update)")
    print("4. Save and try again")


if __name__ == "__main__":
    test_custom_entity_creation()