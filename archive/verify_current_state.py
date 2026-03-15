#!/usr/bin/env python3
"""
Check what's currently saved for FinServ
"""

import os
import json
from dotenv import load_dotenv
from pyatlan.client.atlan import AtlanClient
from pyatlan.model.assets import CustomEntity

load_dotenv()

client = AtlanClient()
qn = "default/genie-spaces/1772227846/finserv-compliance-demo"

entity = client.asset.get_by_qualified_name(
    qualified_name=qn,
    asset_type=CustomEntity
)

print(f"Entity: {entity.name}")
print(f"GUID: {entity.guid}")
print()

# Check what's in custom_attributes
if entity.custom_attributes:
    print("Custom attributes found:")
    for key, value in entity.custom_attributes.items():
        print(f"\nKey: {key}")
        if isinstance(value, str) and value.startswith('{'):
            # It's JSON
            data = json.loads(value)
            print("Values:")
            for field, val in data.items():
                if field == 'tables' and len(str(val)) > 100:
                    print(f"  {field}: (HTML content, {len(val)} chars)")
                else:
                    print(f"  {field}: {val}")
        else:
            print(f"Value: {value}")
else:
    print("No custom attributes")

print("\n" + "="*50)
print("CHECK THE UI:")
print("1. Is the 'Gene Spaces Details' section visible?")
print("2. Does the spaceid field show 'TEST123'?")
print("3. Are all fields empty or do some have values?")