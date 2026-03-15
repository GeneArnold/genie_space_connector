#!/usr/bin/env python3
"""
Quick Fix: Delete the unrestricted custom metadata we just created
Run this, then we'll do it right
"""

from pyatlan.client.atlan import AtlanClient
from pyatlan.model.typedef import CustomMetadataDef
from dotenv import load_dotenv
import os

print("="*70)
print("FIX: Deleting Unrestricted Custom Metadata")
print("="*70)

load_dotenv()

ATLAN_BASE_URL = os.getenv("ATLAN_BASE_URL")
ATLAN_API_KEY = os.getenv("ATLAN_API_KEY")

client = AtlanClient(base_url=ATLAN_BASE_URL, api_key=ATLAN_API_KEY)

print("\n🗑️  Deleting 'Genie Spaces Details' custom metadata...")

try:
    client.typedef.purge("Genie Spaces Details", CustomMetadataDef)
    print("✅ Deleted successfully!")
except Exception as e:
    print(f"⚠️  Error: {e}")

print("\n" + "="*70)
print("✅ FIXED - Ready to start fresh with correct order")
print("="*70)
print("\nNow run the scripts in THIS order:")
print("  1. python 01_create_genie_connection.py")
print("  2. python 02_setup_genie_metadata.py")
print("  3. python 03_sync_genie_spaces.py")