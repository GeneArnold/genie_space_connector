#!/usr/bin/env python3
"""
ALL-IN-ONE SETUP FOR NEW TENANT TEST
Purpose: Complete setup to test if CustomEntity metadata works in different tenant
Author: Claude
Date: March 2025

Run this in a new tenant to see if the metadata display issue is tenant-specific.
"""

import os
import sys
import json
import time
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv
from pyatlan.client.atlan import AtlanClient
from pyatlan.model.assets import Connection, CustomEntity
from pyatlan.model.enums import AtlanConnectorType, AtlanCustomAttributePrimitiveType, AtlanIcon
from pyatlan.model.typedef import CustomMetadataDef, AttributeDef

print("="*60)
print("COMPLETE GENIE SPACES SETUP - NEW TENANT TEST")
print("="*60)
print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print()

# Load environment variables from the NEW_TENANT_TEST directory
# Clear any existing environment variables first
os.environ.pop('ATLAN_BASE_URL', None)
os.environ.pop('ATLAN_API_KEY', None)

script_dir = Path(__file__).parent
env_path = script_dir / ".env"
load_dotenv(env_path, override=True)

ATLAN_BASE_URL = os.getenv("ATLAN_BASE_URL")
ATLAN_API_KEY = os.getenv("ATLAN_API_KEY")

if not ATLAN_BASE_URL or not ATLAN_API_KEY:
    print("✗ Missing environment variables!")
    print("\nCreate a .env file with:")
    print("ATLAN_BASE_URL=https://your-new-tenant.atlan.com")
    print("ATLAN_API_KEY=your-new-tenant-api-key")
    sys.exit(1)

print(f"📍 Testing on: {ATLAN_BASE_URL}")
print()

# Initialize client
client = AtlanClient(
    base_url=ATLAN_BASE_URL,
    api_key=ATLAN_API_KEY
)

# Track what we create
created_items = {
    "connector_type": False,
    "connection": None,
    "metadata_set": None,
    "test_asset": None
}

# ============================================================================
# STEP 1: Create Custom Connector Type
# ============================================================================
print("STEP 1: Creating custom connector type...")

try:
    connector_type = AtlanConnectorType.CREATE_CUSTOM(
        name="DATABRICKS_GENIE_SPACES_TEST",
        value="databricks-genie-spaces-test"
    )
    print(f"✓ Created connector type: databricks-genie-spaces-test")
    created_items["connector_type"] = True
except Exception as e:
    print(f"⚠️ Connector type might already exist: {e}")
    created_items["connector_type"] = True

# ============================================================================
# STEP 2: Create Connection
# ============================================================================
print("\nSTEP 2: Creating connection...")

try:
    # Get admin role
    admin_role_guid = client.role_cache.get_id_for_name("$admin")

    # Create connection
    # Create the connector type directly with the value
    custom_connector = AtlanConnectorType("databricks-genie-spaces-test")

    connection = Connection.creator(
        name="Test Genie Spaces",
        connector_type=custom_connector,
        admin_roles=[admin_role_guid],
        client=client
    )

    # Set icon
    connection.connector_icon = "https://unpkg.com/ionicons@7.1.0/dist/svg/sparkles-outline.svg"

    # Save
    response = client.asset.save(connection)

    if response.assets_created(asset_type=Connection):
        conn = response.assets_created(asset_type=Connection)[0]
        created_items["connection"] = conn.qualified_name
        print(f"✓ Created connection: {conn.name}")
        print(f"  QN: {conn.qualified_name}")
    else:
        print("✗ Failed to create connection")
        sys.exit(1)

except Exception as e:
    print(f"✗ Error creating connection: {e}")
    sys.exit(1)

# ============================================================================
# STEP 3: Create Custom Metadata Set
# ============================================================================
print("\nSTEP 3: Creating custom metadata set...")
print(f"  This will be bound to connection: {created_items['connection']}")

try:
    # Define metadata attributes
    # IMPORTANT: We're using the connection QN from Step 2 here!
    # This binds the metadata fields to ONLY show on assets under that connection

    # Create attributes without options first
    attr1 = AttributeDef.create(
        display_name="testField1",
        attribute_type=AtlanCustomAttributePrimitiveType.STRING
    )
    attr1.options = {
        "allowSearch": False,
        "allowFiltering": True,
        "showInOverview": True,
        "applicableAssetTypes": '["CustomEntity"]',
        "applicableConnections": f'["{created_items["connection"]}"]'
    }

    attr2 = AttributeDef.create(
        display_name="testField2",
        attribute_type=AtlanCustomAttributePrimitiveType.INTEGER
    )
    attr2.options = {
        "allowSearch": False,
        "allowFiltering": True,
        "showInOverview": True,
        "applicableAssetTypes": '["CustomEntity"]',
        "applicableConnections": f'["{created_items["connection"]}"]'
    }

    attr3 = AttributeDef.create(
        display_name="testField3",
        attribute_type=AtlanCustomAttributePrimitiveType.BOOLEAN
    )
    attr3.options = {
        "allowSearch": False,
        "allowFiltering": True,
        "showInOverview": True,
        "applicableAssetTypes": '["CustomEntity"]',
        "applicableConnections": f'["{created_items["connection"]}"]'
    }

    attributes = [attr1, attr2, attr3]

    # Create the metadata set
    cm_def = CustomMetadataDef.create(
        display_name="Test Genie Metadata",
        attribute_defs=attributes
    )

    # Set icon
    cm_def.options = {
        "logoType": "icon",
        "iconName": "PhDatabase",  # Use string value directly
        "iconColor": "#00A680"
    }

    # Save via typedef
    typedef_response = client.typedef.create(cm_def)

    print("✓ Created custom metadata set: Test Genie Metadata")
    print("  Waiting 5 seconds for metadata to propagate...")
    time.sleep(5)

    # Get the created metadata set name
    created_metadata = typedef_response.custom_metadata_defs[0]
    created_items["metadata_set"] = created_metadata.name
    print(f"  Internal name: {created_metadata.name}")

    # Get field hashes
    field_mapping = {}
    for attr in created_metadata.attribute_defs:
        field_mapping[attr.display_name] = attr.name
        print(f"  • {attr.display_name}: {attr.name}")

except Exception as e:
    print(f"⚠️ Error creating metadata (might already exist): {e}")

    # Try to find existing
    typedef_response = client.typedef.get_all()
    for cm_def in typedef_response.custom_metadata_defs:
        if cm_def.display_name == "Test Genie Metadata":
            created_items["metadata_set"] = cm_def.name
            field_mapping = {}
            for attr in cm_def.attribute_defs:
                field_mapping[attr.display_name] = attr.name
            print(f"  Found existing: {cm_def.name}")
            break

# ============================================================================
# STEP 4: Create Test Asset with Metadata
# ============================================================================
print("\nSTEP 4: Creating test asset with metadata...")

try:
    # Create the asset
    test_asset = CustomEntity()
    test_asset.name = "Test Genie Space"
    test_asset.qualified_name = f"{created_items['connection']}/test-space-001"
    test_asset.connection_qualified_name = created_items["connection"]
    test_asset.connector_name = "databricks-genie-spaces-test"

    # CRITICAL: Set sub_type
    test_asset.sub_type = "Genie Space"

    # Set description
    test_asset.user_description = "Test asset to verify metadata display"

    # Set custom metadata if we have the mapping
    if created_items["metadata_set"] and field_mapping:
        test_metadata = {}

        # Set test values using hashed names
        if "testField1" in field_mapping:
            test_metadata[field_mapping["testField1"]] = "Test Value 123"
        if "testField2" in field_mapping:
            test_metadata[field_mapping["testField2"]] = "42"
        if "testField3" in field_mapping:
            test_metadata[field_mapping["testField3"]] = "true"

        # Attach metadata using internal name
        test_asset.business_attributes = {
            created_items["metadata_set"]: test_metadata
        }
        print(f"  Setting {len(test_metadata)} metadata fields")

    # Save the asset
    response = client.asset.save(test_asset)

    if response.assets_created(asset_type=CustomEntity):
        asset = response.assets_created(asset_type=CustomEntity)[0]
        created_items["test_asset"] = asset.guid
        print(f"✓ Created test asset: {asset.name}")
        print(f"  GUID: {asset.guid}")
        print(f"  Sub Type: Genie Space")
    else:
        print("✗ Failed to create test asset")

except Exception as e:
    print(f"✗ Error creating test asset: {e}")

# ============================================================================
# STEP 5: Verify What Was Created
# ============================================================================
print("\n" + "="*60)
print("VERIFICATION")
print("="*60)

if created_items["test_asset"]:
    print("\n🔍 Fetching created asset to verify metadata...")

    try:
        verify_asset = client.asset.get_by_guid(created_items["test_asset"])

        print(f"\nAsset Details:")
        print(f"  Name: {verify_asset.name}")
        print(f"  Type: {verify_asset.type_name}")
        print(f"  Sub Type: {getattr(verify_asset, 'sub_type', 'None')}")

        if hasattr(verify_asset, 'business_attributes') and verify_asset.business_attributes:
            print(f"\n✅ Metadata IS saved in backend:")
            for set_name, fields in verify_asset.business_attributes.items():
                print(f"  Set: {set_name}")
                if isinstance(fields, dict):
                    for field, value in fields.items():
                        print(f"    • {field}: {value}")
        else:
            print("\n❌ No metadata found on asset")

        print("\n" + "="*60)
        print("TEST COMPLETE!")
        print("="*60)

        print(f"\n🌐 CHECK THE UI NOW:")
        print(f"  {ATLAN_BASE_URL}/assets/{created_items['test_asset']}/overview")
        print("\nWhat to check:")
        print("1. Does asset show as 'Genie Space' (not 'Custom')? ✓")
        print("2. Is there a 'Test Genie Metadata' tab in the sidebar?")
        print("3. Do the metadata fields show with their values?")
        print("\nIf metadata shows in THIS tenant but not the other:")
        print("  → It's a tenant-specific issue")
        print("\nIf metadata doesn't show here either:")
        print("  → It's a platform-wide CustomEntity limitation")

    except Exception as e:
        print(f"✗ Error verifying asset: {e}")

# Save test results
print("\n📝 Saving test configuration...")

test_config = {
    "tenant": ATLAN_BASE_URL,
    "timestamp": datetime.now().isoformat(),
    "created": {
        "connector_type": "databricks-genie-spaces-test",
        "connection_qn": created_items["connection"],
        "metadata_set": created_items["metadata_set"],
        "test_asset_guid": created_items["test_asset"]
    },
    "field_mapping": field_mapping if 'field_mapping' in locals() else {}
}

with open("new_tenant_test_results.json", "w") as f:
    json.dump(test_config, f, indent=2)

print("✓ Saved configuration to new_tenant_test_results.json")
print(f"\nCompleted at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")