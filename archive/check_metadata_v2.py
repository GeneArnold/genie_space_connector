#!/usr/bin/env python3
"""
Check if Genie Spaces Details v2 metadata is properly configured
"""

import os
import json
from dotenv import load_dotenv
from pyatlan.client.atlan import AtlanClient

load_dotenv()

ATLAN_BASE_URL = os.getenv("ATLAN_BASE_URL", "https://partner-sandbox.atlan.com")
ATLAN_API_KEY = os.getenv("ATLAN_API_KEY")

print("="*70)
print("CHECKING METADATA V2 CONFIGURATION")
print("="*70)

client = AtlanClient(
    base_url=ATLAN_BASE_URL,
    api_key=ATLAN_API_KEY
)

print("\n🔍 Fetching all metadata definitions...")
typedef_response = client.typedef.get_all()

found_v2 = False
for cm_def in typedef_response.custom_metadata_defs:
    if "Genie Spaces Details v2" in cm_def.display_name:
        found_v2 = True
        print(f"\n✅ Found: {cm_def.display_name}")
        print(f"  Internal Name: {cm_def.name}")
        print(f"  Version: {cm_def.version}")

        # Check if it has restrictions
        if cm_def.attribute_defs:
            first_attr = cm_def.attribute_defs[0]
            if hasattr(first_attr, 'options') and first_attr.options:
                print("\n  Field Options (from first field):")
                # Options might be an object, try to get its dict representation
                try:
                    if hasattr(first_attr.options, '__dict__'):
                        opts = vars(first_attr.options)
                    else:
                        opts = first_attr.options

                    if isinstance(opts, dict):
                        for key, value in opts.items():
                            if key in ["applicableConnections", "applicableAssetTypes", "customMetadataVersion"]:
                                print(f"    {key}: {value}")
                    else:
                        print(f"    Options type: {type(first_attr.options)}")
                        print(f"    Options content: {first_attr.options}")
                except Exception as e:
                    print(f"    Could not parse options: {e}")

        print(f"\n  Total Fields: {len(cm_def.attribute_defs)}")
        print("  Field Names:")
        for attr in cm_def.attribute_defs:
            print(f"    - {attr.display_name} ({attr.name})")

if not found_v2:
    print("\n❌ 'Genie Spaces Details v2' NOT FOUND!")
    print("\nAll available metadata sets:")
    for cm_def in typedef_response.custom_metadata_defs:
        print(f"  - {cm_def.display_name}")

print("\n" + "="*70)