#!/usr/bin/env python3
"""
Find the correct internal key name for the custom metadata
"""

import os
import json
from dotenv import load_dotenv
from pyatlan.client.atlan import AtlanClient
from pyatlan.model.assets import CustomEntity

# Load environment variables
load_dotenv()

def test_metadata_keys():
    """Try different key variations to find the correct one"""

    client = AtlanClient()

    # Possible internal key names for "Genie Spaces"
    possible_keys = [
        "GenieSpaces",      # No space
        "Genie_Spaces",     # Underscore
        "genie-spaces",     # Hyphenated lowercase
        "genie_spaces",     # Underscore lowercase
        "genieSpaces",      # camelCase
        "GENIE_SPACES",     # Uppercase underscore
    ]

    # Create a test entity
    entity = CustomEntity.creator(
        name="Test Key Discovery",
        connection_qualified_name="default/genie-spaces/1772227846"
    )

    # Test metadata
    test_metadata = {
        "spaceid": "test123",
        "warehouseid": "warehouse456",
        "tableCount": "5",
        "tables": "<b>Test</b>",
        "hasInstructions": "true"
    }

    # Try each possible key
    for key in possible_keys:
        print(f"\nTrying key: '{key}'")

        # Create new entity for each test
        entity = CustomEntity.creator(
            name=f"Test with {key}",
            connection_qualified_name="default/genie-spaces/1772227846"
        )

        # Set custom attributes
        entity.custom_attributes = {
            key: json.dumps(test_metadata)
        }

        # Try to save
        try:
            response = client.asset.save(entity)
            if response.assets_created(asset_type=CustomEntity):
                print(f"✅ SUCCESS! The correct key is: '{key}'")
                created = response.assets_created(asset_type=CustomEntity)[0]
                print(f"   Created entity: {created.guid}")
                return key
            elif response.assets_updated(asset_type=CustomEntity):
                print(f"✅ SUCCESS! The correct key is: '{key}' (updated)")
                return key
        except Exception as e:
            if "Invalid key" in str(e):
                print(f"✗ Invalid key format")
            elif "not found" in str(e).lower():
                print(f"✗ Custom metadata set not found with this key")
            else:
                print(f"✗ Error: {str(e)[:100]}...")

    print("\n❌ Could not find the correct key. The custom metadata set might need to be recreated.")
    print("\nYou can also check the Atlan API directly or ask your admin for the internal name.")

if __name__ == "__main__":
    found_key = test_metadata_keys()
    if found_key:
        print(f"\n🎉 Use '{found_key}' in your sync scripts!")
        print("\nUpdate this line in 05_full_sync_with_metadata.py:")
        print(f'    "Genie Spaces": json.dumps(custom_metadata_dict)')
        print("To:")
        print(f'    "{found_key}": json.dumps(custom_metadata_dict)')