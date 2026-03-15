#!/usr/bin/env python3
"""
CREATE CUSTOM METADATA ONLY - SIMPLIFIED
Purpose: Just create the custom metadata set properly
"""

import os
import sys
import json
import time
from pathlib import Path
from dotenv import load_dotenv
from pyatlan.client.atlan import AtlanClient

print("="*60)
print("CREATE CUSTOM METADATA - SIMPLIFIED APPROACH")
print("="*60)

# Load environment
script_dir = Path(__file__).parent
env_path = script_dir / ".env"
load_dotenv(env_path, override=True)

client = AtlanClient(
    base_url=os.getenv("ATLAN_BASE_URL"),
    api_key=os.getenv("ATLAN_API_KEY")
)

print(f"📍 Testing on: {os.getenv('ATLAN_BASE_URL')}")

# Load the connection QN from previous run
try:
    with open("new_tenant_test_results.json", "r") as f:
        test_config = json.load(f)
        connection_qn = test_config["created"]["connection_qn"]
        print(f"✓ Using connection: {connection_qn}")
except:
    print("✗ Run 01_complete_setup.py first!")
    sys.exit(1)

# Use the RAW API approach that we KNOW works
import requests

headers = {
    "Authorization": f"Bearer {os.getenv('ATLAN_API_KEY')}",
    "Content-Type": "application/json"
}

# Create the custom metadata using direct API call
typedef_url = f"{os.getenv('ATLAN_BASE_URL')}/api/meta/types/typedefs"

# Build the typedef payload
typedef_payload = {
    "businessMetadataDefs": [
        {
            "category": "BUSINESS_METADATA",
            "name": f"TestGenieMetadata_{int(time.time())}",  # Unique name
            "displayName": "Test Genie Metadata",
            "typeVersion": "1.0",
            "attributeDefs": [
                {
                    "name": "testField1",
                    "displayName": "Test Field 1",
                    "typeName": "string",
                    "isOptional": True,
                    "cardinality": "SINGLE",
                    "includeInNotification": False,
                    "isUnique": False,
                    "options": {
                        "applicableEntityTypes": '["Asset"]',
                        "allowSearch": "false",
                        "allowFiltering": "true",
                        "showInOverview": "true",
                        "maxStrLength": "100000000",
                        "applicableConnections": f'["{connection_qn}"]',
                        "applicableAssetTypes": '["CustomEntity::Genie Space"]',
                        "customMetadataVersion": "v2"
                    }
                },
                {
                    "name": "testField2",
                    "displayName": "Test Field 2",
                    "typeName": "int",
                    "isOptional": True,
                    "cardinality": "SINGLE",
                    "includeInNotification": False,
                    "isUnique": False,
                    "options": {
                        "applicableEntityTypes": '["Asset"]',
                        "allowSearch": "false",
                        "allowFiltering": "true",
                        "showInOverview": "true",
                        "applicableConnections": f'["{connection_qn}"]',
                        "applicableAssetTypes": '["CustomEntity::Genie Space"]',
                        "customMetadataVersion": "v2"
                    }
                },
                {
                    "name": "testField3",
                    "displayName": "Test Field 3",
                    "typeName": "boolean",
                    "isOptional": True,
                    "cardinality": "SINGLE",
                    "includeInNotification": False,
                    "isUnique": False,
                    "options": {
                        "applicableEntityTypes": '["Asset"]',
                        "allowSearch": "false",
                        "allowFiltering": "true",
                        "showInOverview": "true",
                        "applicableConnections": f'["{connection_qn}"]',
                        "applicableAssetTypes": '["CustomEntity::Genie Space"]',
                        "customMetadataVersion": "v2"
                    }
                }
            ]
        }
    ],
    "enumDefs": [],
    "structDefs": [],
    "classificationDefs": [],
    "entityDefs": [],
    "relationshipDefs": []
}

print("\nCreating custom metadata via API...")
response = requests.post(typedef_url, headers=headers, json=typedef_payload)

if response.status_code in [200, 201]:
    print("✅ Custom metadata created successfully!")

    data = response.json()
    if data.get("businessMetadataDefs"):
        metadata_def = data["businessMetadataDefs"][0]
        metadata_name = metadata_def.get("name")
        print(f"  Internal name: {metadata_name}")

        # Get field mappings
        field_mapping = {}
        for attr in metadata_def.get("attributeDefs", []):
            field_mapping[attr["displayName"]] = attr["name"]
            print(f"  • {attr['displayName']}: {attr['name']}")

        # Save for next step
        update_config = {
            "metadata_set_name": metadata_name,
            "field_mapping": field_mapping
        }

        with open("metadata_config.json", "w") as f:
            json.dump(update_config, f, indent=2)
        print("\n✓ Saved metadata config to metadata_config.json")

        print("\n🎯 NEXT: Run 03_update_asset_with_metadata.py")
else:
    print(f"✗ Failed to create metadata: {response.status_code}")
    print(response.text[:500])

print("\nDone!")