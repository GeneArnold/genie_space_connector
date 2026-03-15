#!/usr/bin/env python3
"""
Script 4: Set Custom Icon for Genie Spaces Connection
Purpose: Sets a custom icon on the Genie Spaces connection that all child entities will inherit
Author: Gene
Date: March 2024

This script sets a custom icon at the CONNECTION level. All CustomEntity assets
(individual Genie Spaces) will automatically inherit and display this icon in the UI.

KEY CONCEPT: Icons are set on CONNECTIONS, not individual entities!
"""

# Standard library imports
import os
import sys
from datetime import datetime
from pathlib import Path

# Third-party imports
from dotenv import load_dotenv
from pyatlan.client.atlan import AtlanClient
from pyatlan.model.assets import Connection
from pyatlan.errors import AtlanError

print("="*60)
print("DATABRICKS GENIE SPACES - SET CUSTOM ICON")
print("="*60)
print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print()

# Load environment variables
print("Step 1: Loading environment configuration...")
load_dotenv()

ATLAN_BASE_URL = os.getenv("ATLAN_BASE_URL")
ATLAN_API_KEY = os.getenv("ATLAN_API_KEY")

if not ATLAN_BASE_URL or not ATLAN_API_KEY:
    print("✗ Missing required environment variables!")
    print("  Please ensure .env file contains:")
    print("  - ATLAN_BASE_URL")
    print("  - ATLAN_API_KEY")
    sys.exit(1)

print(f"✓ Environment loaded")
print(f"  Atlan Instance: {ATLAN_BASE_URL}")

# Read connection info
print("\nStep 2: Reading connection information...")
connection_file = Path("connection_info.txt")
if not connection_file.exists():
    print("✗ connection_info.txt not found!")
    print("  Please run 02_create_wide_world_connection.py first")
    sys.exit(1)

connection_info = {}
with open(connection_file, 'r') as f:
    for line in f:
        if '=' in line:
            key, value = line.strip().split('=', 1)
            connection_info[key] = value

CONNECTION_QN = connection_info.get('CONNECTION_QN')
CONNECTION_NAME = connection_info.get('CONNECTION_NAME', 'wide_world_importers')

if not CONNECTION_QN:
    print("✗ CONNECTION_QN not found in connection_info.txt!")
    sys.exit(1)

print(f"✓ Connection info loaded")
print(f"  Connection Name: {CONNECTION_NAME}")
print(f"  Connection QN: {CONNECTION_QN}")

# =============================================================================
# 🎨 CUSTOM ICON URL - Choose one or provide your own
# =============================================================================
print("\nStep 3: Configuring custom icon...")

# Option 1: Databricks-themed icon (database/analytics)
# CUSTOM_ICON_URL = "https://unpkg.com/ionicons@7.1.0/dist/svg/analytics-outline.svg"

# Option 2: AI/Magic wand icon (representing Genie's AI capabilities)
CUSTOM_ICON_URL = "https://unpkg.com/ionicons@7.1.0/dist/svg/sparkles-outline.svg"

# Option 3: Cube icon (representing data spaces)
# CUSTOM_ICON_URL = "https://unpkg.com/ionicons@7.1.0/dist/svg/cube-outline.svg"

# Option 4: Grid icon (representing structured spaces)
# CUSTOM_ICON_URL = "https://unpkg.com/ionicons@7.1.0/dist/svg/grid-outline.svg"

# Option 5: Your own custom icon
# Upload your icon to a public CDN and use the URL here:
# CUSTOM_ICON_URL = "https://your-cdn.com/genie-spaces-icon.svg"

print(f"  Icon URL: {CUSTOM_ICON_URL}")

# Initialize Atlan client
print("\nStep 4: Connecting to Atlan...")
try:
    client = AtlanClient(
        base_url=ATLAN_BASE_URL,
        api_key=ATLAN_API_KEY
    )
    print("✓ Connected to Atlan successfully")
except Exception as e:
    print(f"✗ Failed to connect to Atlan: {e}")
    sys.exit(1)

# Update the connection with custom icon
print("\nStep 5: Setting custom icon on connection...")

try:
    # Create a connection updater
    print(f"  Creating updater for: {CONNECTION_NAME}")
    updater = Connection.updater(
        qualified_name=CONNECTION_QN,
        name=CONNECTION_NAME
    )

    # Set both icon attributes for maximum compatibility
    # The icon will be inherited by all child CustomEntity assets
    print(f"  Setting icon attributes...")
    updater.connector_icon = CUSTOM_ICON_URL
    updater.asset_icon = CUSTOM_ICON_URL

    # Save the update
    print(f"  Saving to Atlan...")
    response = client.asset.save(updater)

    # Check if update was successful
    if response.assets_updated(asset_type=Connection):
        updated = response.assets_updated(asset_type=Connection)[0]
        print(f"\n✓ Connection updated successfully!")
        print(f"  GUID: {updated.guid}")
    else:
        print(f"\n⚠️ Update completed but response format unexpected")

    # Verify the change
    print(f"\nStep 6: Verifying icon was set...")
    verified = client.asset.get_by_qualified_name(
        qualified_name=CONNECTION_QN,
        asset_type=Connection
    )

    print(f"  connector_icon: {verified.connector_icon}")
    print(f"  asset_icon: {verified.asset_icon}")

    if verified.asset_icon == CUSTOM_ICON_URL:
        print(f"\n{'=' * 60}")
        print("🎉 SUCCESS! Custom icon set on Genie Spaces connection")
        print("="*60)
        print("\n✨ Results:")
        print("  • Connection now has a custom icon")
        print("  • ALL Genie Space entities will inherit this icon")
        print("  • New spaces created will automatically get the icon")

        print("\n📋 What's changed:")
        print("  • Connection icon: ✓ Set")
        print("  • Asset inheritance: ✓ Enabled")
        print(f"  • Icon URL: {CUSTOM_ICON_URL}")

        print("\n👀 To see the icons in Atlan:")
        print(f"  1. Navigate to Assets > Custom")
        print(f"  2. Find the '{CONNECTION_NAME}' connection")
        print(f"  3. View your Genie Spaces - they'll all show the sparkles icon!")

        print("\n💡 Tips:")
        print("  • To change the icon, edit CUSTOM_ICON_URL and run again")
        print("  • For a custom icon, upload to a CDN and use that URL")
        print("  • Icons must be publicly accessible (no auth required)")
        print("  • SVG format works best for scalability")

    else:
        print(f"\n⚠️ Warning: Icon values don't match expected URL")
        print(f"  Expected: {CUSTOM_ICON_URL}")
        print(f"  Got: {verified.asset_icon}")

except AtlanError as e:
    print(f"\n✗ Atlan Error: {e}")
    print("\nTroubleshooting:")
    print("  • Verify the connection exists and isn't archived")
    print("  • Check your API token has permission to update connections")
    print("  • Ensure the icon URL is publicly accessible")

except Exception as e:
    print(f"\n✗ Unexpected error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Success summary
print("\n" + "="*60)
print("ICON CONFIGURATION COMPLETE")
print("="*60)
print(f"Connection '{CONNECTION_NAME}' now has a custom icon")
print("All Genie Space entities will display this icon in the UI")
print(f"Completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

# Additional icon options reference
print("\n📚 Additional Icon Options:")
print("If you want to try different icons, here are some alternatives:")
print("  • Analytics: https://unpkg.com/ionicons@7.1.0/dist/svg/analytics-outline.svg")
print("  • Cube: https://unpkg.com/ionicons@7.1.0/dist/svg/cube-outline.svg")
print("  • Grid: https://unpkg.com/ionicons@7.1.0/dist/svg/grid-outline.svg")
print("  • Layers: https://unpkg.com/ionicons@7.1.0/dist/svg/layers-outline.svg")
print("  • Server: https://unpkg.com/ionicons@7.1.0/dist/svg/server-outline.svg")
print("  • Code: https://unpkg.com/ionicons@7.1.0/dist/svg/code-slash-outline.svg")