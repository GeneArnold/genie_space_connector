#!/usr/bin/env python3
"""
Quick test: Create ONE README to debug the issue
"""
from pyatlan.client.atlan import AtlanClient
from pyatlan.model.assets import Readme, CustomEntity
from dotenv import load_dotenv
import os

load_dotenv()
client = AtlanClient(
    base_url=os.getenv("ATLAN_BASE_URL"),
    api_key=os.getenv("ATLAN_API_KEY")
)

# Use the POV space GUID (you can see it in Atlan UI)
TEST_GUID = "157299ae-dd23-456d-b922-3e7a31118253"  # Get this from the POV space in Atlan

test_content = "<h1>Test README</h1><p>This is a test.</p>"

print("Creating test README...")
try:
    readme = Readme.creator(
        asset=CustomEntity.ref_by_guid(guid=TEST_GUID),
        content=test_content,
        asset_name="POV Use-case - Genie"
    )
    response = client.asset.save(readme)
    print(f"✅ README created!")
    print(f"Response: {response}")
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()