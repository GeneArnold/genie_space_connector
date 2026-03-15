#!/usr/bin/env python3
"""
Test script to verify custom metadata works
"""

import os
import json
from dotenv import load_dotenv
from pyatlan.client.atlan import AtlanClient
from pyatlan.model.assets import CustomEntity

# Load environment variables
load_dotenv()

def test_custom_metadata():
    """Test setting custom metadata on a Genie Space"""

    client = AtlanClient()

    # Create a test entity
    entity = CustomEntity.creator(
        name="Test Metadata Entity",
        connection_qualified_name="default/genie-spaces/1772227846"
    )

    # Custom metadata needs to be a JSON string
    custom_metadata_dict = {
        "spaceid": "test123",
        "warehouseid": "warehouse456",
        "tableCount": "5",  # Convert to string
        "tables": "<b>Test Table</b>",
        "hasInstructions": "true"  # Boolean as string
    }

    # Set custom metadata using the correct internal key
    # UI shows "Genie Spaces" but internal key is "GenieSpaces"
    entity.custom_attributes = {
        "GenieSpaces": json.dumps(custom_metadata_dict)
    }
    print("✓ Custom metadata set using correct key 'GenieSpaces'")

    # Try to save
    try:
        response = client.asset.save(entity)
        if response.assets_created(asset_type=CustomEntity):
            print("✓ Entity created with custom metadata!")
            created = response.assets_created(asset_type=CustomEntity)[0]
            print(f"  GUID: {created.guid}")
        elif response.assets_updated(asset_type=CustomEntity):
            print("✓ Entity updated with custom metadata!")
    except Exception as e:
        print(f"✗ Save failed: {e}")

if __name__ == "__main__":
    test_custom_metadata()