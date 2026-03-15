#!/usr/bin/env python3
"""
Fix: Update Databricks Genie connector icon to sparkles
Custom connector icons must be set via API, not UI
"""

from pyatlan.client.atlan import AtlanClient
from pyatlan.model.assets import Connection
from dotenv import load_dotenv
import os

print("="*70)
print("FIXING: Setting Sparkles Icon on Connector")
print("="*70)

# Load environment
load_dotenv()

ATLAN_BASE_URL = os.getenv("ATLAN_BASE_URL")
ATLAN_API_KEY = os.getenv("ATLAN_API_KEY")

client = AtlanClient(base_url=ATLAN_BASE_URL, api_key=ATLAN_API_KEY)

# Read connection info
print("\n📖 Reading connection info...")
with open('connection_info.txt', 'r') as f:
    for line in f:
        if 'CONNECTION_QN=' in line:
            CONNECTION_QN = line.strip().split('=', 1)[1]

print(f"✓ Connection QN: {CONNECTION_QN}")

# Sparkles icon URL
SPARKLES_ICON_URL = "https://unpkg.com/ionicons@7.1.0/dist/svg/sparkles-outline.svg"

print(f"\n✨ Setting connector icon...")
print(f"   Icon URL: {SPARKLES_ICON_URL}")

# Update the connection with icon
connection = Connection.updater(
    qualified_name=CONNECTION_QN,
    name="Databricks Genie Spaces"
)

connection.connector_icon = SPARKLES_ICON_URL

try:
    response = client.asset.save(connection)
    print(f"\n✅ Connector icon updated!")
    print(f"   Icon: ✨ Sparkles")
    print(f"\n💡 Refresh your Atlan browser to see the new icon")

except Exception as e:
    print(f"\n❌ Error: {e}")
    import traceback
    traceback.print_exc()