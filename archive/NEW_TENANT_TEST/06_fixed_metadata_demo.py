#!/usr/bin/env python3
"""
FIXED DEMO: Creating custom entities with custom metadata in Atlan
Based on the official Atlan guide - using the CORRECT approach
"""

from pyatlan.client.atlan import AtlanClient
from pyatlan.model.typedef import AttributeDef, CustomMetadataDef
from pyatlan.model.enums import AtlanCustomAttributePrimitiveType, AtlanConnectorType
from pyatlan.model.assets import Connection, CustomEntity
from pyatlan.model.custom_metadata import CustomMetadataDict
from pathlib import Path
from dotenv import load_dotenv
import time
import os

# Load environment
script_dir = Path(__file__).parent
env_path = script_dir / ".env"
load_dotenv(env_path, override=True)

def main():
    """Main function to demonstrate the CORRECT way to create custom metadata."""

    # Initialize the Atlan client
    print("🔌 Connecting to Atlan...")
    client = AtlanClient(
        base_url=os.getenv("ATLAN_BASE_URL"),
        api_key=os.getenv("ATLAN_API_KEY")
    )
    print(f"✅ Connected to {os.getenv('ATLAN_BASE_URL')}\n")

    # =========================================================================
    # STEP 1: Create Custom Metadata Structure FIRST (Global, Standalone)
    # This is created BEFORE any connection or asset exists!
    # =========================================================================
    print("="*70)
    print("📋 STEP 1: Creating GLOBAL custom metadata structure...")
    print("="*70)

    cm_def = CustomMetadataDef.create(display_name="Genie_Space_Metadata_Fixed")

    cm_def.attribute_defs = [
        AttributeDef.create(
            display_name="Space_ID",
            attribute_type=AtlanCustomAttributePrimitiveType.STRING,
            multi_valued=False,
        ),
        AttributeDef.create(
            display_name="Warehouse_ID",
            attribute_type=AtlanCustomAttributePrimitiveType.STRING,
            multi_valued=False,
        ),
        AttributeDef.create(
            display_name="Owner",
            attribute_type=AtlanCustomAttributePrimitiveType.USERS,
            multi_valued=False,
        ),
        AttributeDef.create(
            display_name="Tables_Count",
            attribute_type=AtlanCustomAttributePrimitiveType.INTEGER,
            multi_valued=False,
        ),
        AttributeDef.create(
            display_name="Is_Published",
            attribute_type=AtlanCustomAttributePrimitiveType.BOOLEAN,
            multi_valued=False,
        ),
    ]

    # Add a nice emoji icon
    cm_def.options = CustomMetadataDef.Options.with_logo_as_emoji(
        emoji="✨",
        locked=False
    )

    try:
        response = client.typedef.create(cm_def)
        print("✅ Custom metadata structure 'Genie_Space_Metadata_Fixed' created!")
        print("   This is now globally available for ALL assets\n")
    except Exception as e:
        if "already exists" in str(e).lower():
            print("ℹ️  Custom metadata already exists, continuing...\n")
        else:
            print(f"⚠️  Error creating metadata: {e}\n")

    # =========================================================================
    # STEP 2: Use Existing Connection
    # =========================================================================
    print("="*70)
    print("🔗 STEP 2: Using existing connection...")
    print("="*70)

    # Load existing connection from previous test
    import json
    with open("new_tenant_test_results.json", "r") as f:
        test_config = json.load(f)
        connection_qn = test_config["created"]["connection_qn"]
        print(f"✅ Using existing connection: {connection_qn}")
        print("   No need to wait for permissions since connection already exists\n")

    # =========================================================================
    # STEP 3: Create Custom Entity
    # =========================================================================
    print("="*70)
    print("🏗️  STEP 3: Creating custom entity...")
    print("="*70)

    # Manual creation since CustomEntity.creator might not work with custom types
    timestamp = int(time.time())
    custom_entity = CustomEntity()
    custom_entity.name = f"Demo_Genie_Space_With_Metadata_{timestamp}"
    custom_entity.qualified_name = f"{connection_qn}/demo-genie-space-fixed-{timestamp}"
    custom_entity.connection_qualified_name = connection_qn
    custom_entity.connector_name = "databricks-genie-spaces-test"  # Match the existing connector type

    # IMPORTANT: Set sub_type to display correctly
    custom_entity.sub_type = "Genie Space"

    # Add description
    custom_entity.user_description = "Demo Genie Space created with the CORRECT metadata approach"

    # Save the entity WITHOUT custom metadata first
    response = client.asset.save(custom_entity)

    if response.assets_created(asset_type=CustomEntity):
        entity = response.assets_created(asset_type=CustomEntity)[0]
        entity_guid = entity.guid
        entity_qn = entity.qualified_name
        print(f"✅ Custom entity created!")
        print(f"   Name: {entity.name}")
        print(f"   GUID: {entity_guid}")
        print(f"   QN: {entity_qn}\n")
    else:
        print("❌ Failed to create entity")
        return

    # =========================================================================
    # STEP 4: Apply Custom Metadata to Entity (THE CRITICAL PART!)
    # =========================================================================
    print("="*70)
    print("🏷️  STEP 4: Applying custom metadata using CORRECT method...")
    print("="*70)

    # Create updater for the entity
    entity_updater = CustomEntity.updater(
        qualified_name=entity_qn,
        name=entity.name,  # Use the actual name from the created entity
    )

    # Create custom metadata dictionary using display_name from Step 1
    cm_dict = CustomMetadataDict(
        name="Genie_Space_Metadata_Fixed"  # Must match display_name EXACTLY
    )

    # Set custom metadata values
    cm_dict["Space_ID"] = "space_12345"
    cm_dict["Warehouse_ID"] = "warehouse_67890"
    cm_dict["Owner"] = "jsmith"  # Use actual username
    cm_dict["Tables_Count"] = 42
    cm_dict["Is_Published"] = True

    print("📝 Setting metadata values:")
    print(f"   Space_ID: space_12345")
    print(f"   Warehouse_ID: warehouse_67890")
    print(f"   Owner: jsmith")
    print(f"   Tables_Count: 42")
    print(f"   Is_Published: True")

    # Add custom metadata to entity
    entity_updater.set_custom_metadata(custom_metadata=cm_dict)

    # CRITICAL: Use save_merging_cm() NOT regular save()
    print("\n🚀 Using save_merging_cm() to properly save metadata...")
    response = client.asset.save_merging_cm(entity_updater)

    if response.assets_updated(asset_type=CustomEntity):
        print("✅ Custom metadata applied successfully using save_merging_cm()!\n")
    else:
        print("⚠️  Warning: No assets were updated\n")

    # =========================================================================
    # STEP 5: Verify by Retrieving the Entity
    # =========================================================================
    print("="*70)
    print("🔍 STEP 5: Verifying custom metadata...")
    print("="*70)

    # Retrieve the entity
    retrieved_entity = client.asset.get_by_guid(
        guid=entity_guid,
        asset_type=CustomEntity,
    )

    print(f"✅ Entity retrieved: {retrieved_entity.name}")
    print(f"   Type: {retrieved_entity.type_name}")
    print(f"   Sub Type: {getattr(retrieved_entity, 'sub_type', 'None')}")
    print(f"   Description: {retrieved_entity.user_description}")

    # Check business_attributes (where metadata is actually stored)
    if hasattr(retrieved_entity, 'business_attributes') and retrieved_entity.business_attributes:
        print(f"\n✅ Business attributes present: {len(retrieved_entity.business_attributes)} sets")
        for set_name, values in retrieved_entity.business_attributes.items():
            if "genie" in set_name.lower() or "fixed" in set_name.lower():
                print(f"\n   📊 Found our metadata set: {set_name}")
                if isinstance(values, dict):
                    for field, value in values.items():
                        print(f"      • {field}: {value}")

    print("\n" + "="*70)
    print("🎉 SUCCESS! Custom metadata demo completed!")
    print("="*70)

    print(f"\n🌐 CHECK THE UI NOW:")
    print(f"   {os.getenv('ATLAN_BASE_URL')}/assets/{entity_guid}/overview")

    print("\n📋 CHECKLIST:")
    print("[ ] Asset shows as 'Genie Space' (not 'Custom')")
    print("[ ] 'Genie_Space_Metadata_Fixed' appears in the sidebar")
    print("[ ] All 5 metadata fields are visible with values")

    print("\n💡 KEY DIFFERENCES FROM BEFORE:")
    print("1. Created metadata FIRST as global structure")
    print("2. Used CustomMetadataDict class")
    print("3. Used set_custom_metadata() method")
    print("4. Used save_merging_cm() instead of save()")

    return {
        "connection_qn": connection_qn,
        "entity_qn": entity_qn,
        "entity_guid": entity_guid
    }

if __name__ == "__main__":
    try:
        print("🚀 Starting Fixed Metadata Demo...\n")
        result = main()
        if result:
            print(f"\n📊 Summary:")
            print(f"   Connection: {result['connection_qn']}")
            print(f"   Entity: {result['entity_qn']}")
            print(f"   GUID: {result['entity_guid']}")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()