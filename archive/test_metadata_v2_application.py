#!/usr/bin/env python3
"""
Test applying v2 metadata to existing CustomEntity
"""

import os
import json
from dotenv import load_dotenv
from pyatlan.client.atlan import AtlanClient
from pyatlan.model.assets import CustomEntity
from pyatlan.model.custom_metadata import CustomMetadataDict

load_dotenv()

ATLAN_BASE_URL = os.getenv("ATLAN_BASE_URL", "https://partner-sandbox.atlan.com")
ATLAN_API_KEY = os.getenv("ATLAN_API_KEY")

print("="*70)
print("TESTING V2 METADATA APPLICATION")
print("="*70)

client = AtlanClient(
    base_url=ATLAN_BASE_URL,
    api_key=ATLAN_API_KEY
)

# The entity we created
entity_qn = "default/databricks-genie-spaces-v2/1772758406/v2_sales_analytics_001"

print(f"\n🔍 Fetching entity: {entity_qn}")
try:
    entity = client.asset.get_by_qualified_name(
        qualified_name=entity_qn,
        asset_type=CustomEntity
    )
    print(f"✅ Found entity: {entity.name}")
    print(f"  GUID: {entity.guid}")
    print(f"  Sub-type: {entity.sub_type}")
    print(f"  Connection QN: {entity.connection_qualified_name}")

    # Check current metadata
    if entity.business_attributes:
        print(f"\n📊 Current metadata:")
        print(f"  {entity.business_attributes}")
    else:
        print(f"\n📊 No metadata currently attached")

    # Try to apply metadata
    print(f"\n🚀 Attempting to apply v2 metadata...")

    # Create updater
    updater = CustomEntity.updater(
        qualified_name=entity_qn,
        name=entity.name
    )

    # Create metadata dict with display name
    cm_dict = CustomMetadataDict(client=client, name="Genie Spaces Details v2")

    # Add simple test values
    cm_dict["spaceId"] = "v2_sales_analytics_001"
    cm_dict["warehouseId"] = "test_warehouse"
    cm_dict["tableCount"] = 5
    cm_dict["tables"] = json.dumps(["table1", "table2", "table3", "table4", "table5"])
    cm_dict["hasInstructions"] = True
    cm_dict["category"] = "Sales Intelligence"
    cm_dict["createdBy"] = "admin@wideworldimporters.com"
    cm_dict["totalQueries"] = 1250
    cm_dict["uniqueUsers"] = 45
    cm_dict["lastAccessed"] = 1709856000000  # March 2024 in epoch ms
    cm_dict["avgResponseTime"] = 250

    print("  Metadata dict created with 11 fields")

    # Set on updater
    updater.set_custom_metadata(client=client, custom_metadata=cm_dict)
    print("  Metadata attached to updater")

    # Try to save
    print("  Attempting save_merging_cm()...")
    response = client.asset.save_merging_cm(updater)

    if response.assets_updated(asset_type=CustomEntity):
        print(f"\n✅ SUCCESS! Metadata applied!")
        updated = response.assets_updated(asset_type=CustomEntity)[0]
        print(f"  Updated entity: {updated.guid}")
    else:
        print(f"\n❌ No update confirmation received")
        print(f"  Response: {response}")

except Exception as e:
    print(f"\n❌ Error: {e}")
    print(f"  Type: {type(e).__name__}")

    # Try to get more details
    if hasattr(e, 'response'):
        print(f"  Response status: {e.response.status_code if hasattr(e.response, 'status_code') else 'N/A'}")
        print(f"  Response text: {e.response.text[:500] if hasattr(e.response, 'text') else 'N/A'}")

print("\n" + "="*70)