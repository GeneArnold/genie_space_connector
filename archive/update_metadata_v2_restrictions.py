#!/usr/bin/env python3
"""
Update Genie Spaces Details v2 to ensure proper restrictions
"""

import os
import sys
from dotenv import load_dotenv
from pyatlan.client.atlan import AtlanClient
from pyatlan.model.typedef import CustomMetadataDef

load_dotenv()

ATLAN_BASE_URL = os.getenv("ATLAN_BASE_URL", "https://partner-sandbox.atlan.com")
ATLAN_API_KEY = os.getenv("ATLAN_API_KEY")

if not ATLAN_API_KEY:
    print("❌ Missing ATLAN_API_KEY")
    sys.exit(1)

CONNECTION_QN = "default/databricks-genie-spaces-v2/1772758406"

print("="*70)
print("UPDATE METADATA V2 RESTRICTIONS")
print("="*70)

client = AtlanClient(
    base_url=ATLAN_BASE_URL,
    api_key=ATLAN_API_KEY
)

print("\n🔍 Finding 'Genie Spaces Details v2' metadata...")
typedef_response = client.typedef.get_all()

found = False
for cm_def in typedef_response.custom_metadata_defs:
    if cm_def.display_name == "Genie Spaces Details v2":
        found = True
        print(f"✅ Found metadata: {cm_def.name}")

        # Update the restrictions
        print("\n🔧 Updating restrictions...")

        # Update each field's options
        for attr in cm_def.attribute_defs:
            if not attr.options:
                attr.options = {}

            # Ensure it's restricted to our connection and CustomEntity
            attr.options["applicableConnections"] = f'["{CONNECTION_QN}"]'
            attr.options["applicableAssetTypes"] = '["CustomEntity"]'
            attr.options["customMetadataVersion"] = "v2"
            attr.options["allowSearch"] = "false"
            attr.options["allowFiltering"] = "true"
            attr.options["showInOverview"] = "true"

            # Add maxStrLength for string fields
            if attr.attribute_type.value in ["STRING", "string"]:
                attr.options["maxStrLength"] = "100000000"

        # Try to update the metadata
        try:
            print("  Sending update...")
            response = client.typedef.update(cm_def)
            print("✅ Metadata updated successfully!")

            # Verify the update
            if response.custom_metadata_defs:
                updated = response.custom_metadata_defs[0]
                print(f"\n📋 Updated metadata:")
                print(f"  Name: {updated.display_name}")
                print(f"  Internal: {updated.name}")

                # Check first field's options
                if updated.attribute_defs:
                    first_attr = updated.attribute_defs[0]
                    print(f"\n  First field ({first_attr.display_name}) options:")
                    if first_attr.options:
                        print(f"    {first_attr.options}")

        except Exception as e:
            print(f"❌ Failed to update: {e}")

        break

if not found:
    print("❌ Metadata 'Genie Spaces Details v2' not found!")

print("\n" + "="*70)