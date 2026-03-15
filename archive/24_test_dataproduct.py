#!/usr/bin/env python3
"""
Script 24: Test Creating Genie Space as DataProduct
Purpose: Test if DataProduct works better than CustomEntity
"""

import os
from datetime import datetime
from dotenv import load_dotenv
from pyatlan.client.atlan import AtlanClient
from pyatlan.model.assets import DataProduct, Readme

print("="*60)
print("TEST DATAPRODUCT INSTEAD OF CUSTOMENTITY")
print("="*60)

load_dotenv()
client = AtlanClient(
    base_url=os.getenv("ATLAN_BASE_URL"),
    api_key=os.getenv("ATLAN_API_KEY")
)

print("\nCreating a test Genie Space as DataProduct...")

try:
    # Create as DataProduct
    test_product = DataProduct.create(
        name="TEST Genie Space as DataProduct",
        domain_qualified_name="default/domain/data"  # Default domain
    )

    # Add description
    test_product.user_description = """📊 TEST: Genie Space as DataProduct

    This is a test to see if DataProduct works better than CustomEntity.

    If this shows README and metadata properly, we should switch to DataProduct!"""

    # Try to add README
    test_product.readme = """# Test Genie Space

## Overview
Testing if DataProduct supports README better than CustomEntity.

## Features
- Custom metadata support?
- README support?
- Better UI integration?"""

    # Save it
    response = client.asset.save(test_product)

    if response and response.assets_created:
        created = response.assets_created[0]
        print(f"✅ Created DataProduct!")
        print(f"   Name: {created.name}")
        print(f"   GUID: {created.guid}")
        print(f"   Type: {created.type_name}")
        print(f"\n🔍 Check if this displays better in the UI!")
        print(f"   URL: {os.getenv('ATLAN_BASE_URL')}/assets/{created.guid}/overview")
    else:
        print("❌ Failed to create DataProduct")

except Exception as e:
    print(f"❌ Error: {e}")

print(f"\nCompleted at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")