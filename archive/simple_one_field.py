#!/usr/bin/env python3
"""
Simplest possible test - just set spaceid
"""

import os
import json
from dotenv import load_dotenv
from pyatlan.client.atlan import AtlanClient
from pyatlan.model.assets import CustomEntity

load_dotenv()

client = AtlanClient()
qn = "default/genie-spaces/1772227846/finserv-compliance-demo"

# Get entity
entity = client.asset.get_by_qualified_name(
    qualified_name=qn,
    asset_type=CustomEntity
)

print(f"Entity: {entity.name}")
print(f"GUID: {entity.guid}")

# Create updater
updater = entity.trim_to_required()

# Set ONLY spaceid - simplest possible
updater.custom_attributes = {
    "GeneSpacesDetails": json.dumps({
        "spaceid": "TEST123"
    })
}

# Save
response = client.asset.save(updater)
print("Saved")

# Verify
updated = client.asset.get_by_qualified_name(
    qualified_name=qn,
    asset_type=CustomEntity
)

if updated.custom_attributes and 'GeneSpacesDetails' in updated.custom_attributes:
    data = json.loads(updated.custom_attributes['GeneSpacesDetails'])
    print(f"Stored spaceid: {data.get('spaceid')}")
    print("\nNOW CHECK THE ATLAN UI - Does spaceid show 'TEST123'?")
else:
    print("No custom attributes found")