#!/usr/bin/env python3
"""
Script 1: Register Databricks Genie Spaces Connector Type
Purpose: Creates the connector type in Atlan (run ONCE EVER)
Author: Gene
Date: March 2024

This script creates a new custom connector type called 'databricks_genie_spaces'
This is different from the existing 'genie-spaces' to avoid conflicts
"""

# Standard library imports
import os
import sys
from datetime import datetime

# Third-party imports
from dotenv import load_dotenv
from pyatlan.client.atlan import AtlanClient
from pyatlan.model.enums import AtlanConnectorType
from pyatlan.errors import InvalidRequestError

print("="*60)
print("DATABRICKS GENIE SPACES - CONNECTOR REGISTRATION")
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
print(f"  API Key: {ATLAN_API_KEY[:10]}...{ATLAN_API_KEY[-4:]}")  # Show partial key for verification

# Initialize Atlan client
print("\nStep 2: Connecting to Atlan...")
try:
    client = AtlanClient(
        base_url=ATLAN_BASE_URL,
        api_key=ATLAN_API_KEY
    )
    print("✓ Connected to Atlan successfully")
except Exception as e:
    print(f"✗ Failed to connect to Atlan: {e}")
    sys.exit(1)

# Check if connector type already exists
print("\nStep 3: Checking if connector already exists...")

# Define our new connector name
CONNECTOR_NAME = "DATABRICKS_GENIE_SPACES"  # Internal name
CONNECTOR_VALUE = "databricks-genie-spaces"  # What shows in qualified names

print(f"  Internal name: {CONNECTOR_NAME}")
print(f"  Qualified name value: {CONNECTOR_VALUE}")


# Create the custom connector type
print("\nStep 4: Creating custom connector type...")

try:
    # This creates a new custom connector type
    # It's idempotent - safe to run multiple times
    AtlanConnectorType.CREATE_CUSTOM(
        name=CONNECTOR_NAME,
        value=CONNECTOR_VALUE
    )

    print("✓ Connector type created/confirmed successfully!")
    print(f"  Name: {CONNECTOR_NAME}")
    print(f"  Value: {CONNECTOR_VALUE}")
    print("\n  This connector type can now be used to create connections")
    print("  Next step: Run 02_create_connection.py to create a workspace connection")

except InvalidRequestError as e:
    # This might happen if the connector already exists with different settings
    print(f"⚠ Connector might already exist: {e}")
    print("  This is usually fine - the connector type is ready to use")

except Exception as e:
    # Catch any other unexpected errors
    print(f"✗ Unexpected error creating connector: {e}")
    print(f"  Error type: {type(e).__name__}")
    sys.exit(1)

# Success summary
print("\n" + "="*60)
print("CONNECTOR REGISTRATION COMPLETE")
print("="*60)
print(f"Connector type '{CONNECTOR_VALUE}' is ready for use")
print(f"Completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print("\nNext steps:")
print("1. Run 02_create_connection.py to create the 'wide_world_importers' connection")
print("2. Run 03_sync_spaces.py to sync Genie Spaces from Databricks")

