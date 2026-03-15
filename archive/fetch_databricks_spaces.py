#!/usr/bin/env python3
"""
Fetch Genie Spaces from Databricks
Simple script to test Databricks connectivity and fetch Genie Spaces data
"""

import os
import json
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def fetch_genie_spaces():
    """Fetch Genie Spaces from Databricks API"""

    # Configuration
    # Try the original URL that worked before
    DATABRICKS_HOST = "https://dbc-8d941db8-48cd.cloud.databricks.com"
    DATABRICKS_TOKEN = os.getenv("DATABRICKS_TOKEN")

    if not DATABRICKS_TOKEN:
        print("❌ Error: DATABRICKS_TOKEN not found in .env file")
        return None

    print(f"🔌 Connecting to Databricks...")
    print(f"   Host: {DATABRICKS_HOST}")
    print(f"   Token: {'*' * 20}{DATABRICKS_TOKEN[-4:]}")
    print()

    # API endpoint for Genie Spaces
    endpoint = f"{DATABRICKS_HOST}/api/2.0/genie/spaces"

    headers = {
        "Authorization": f"Bearer {DATABRICKS_TOKEN}",
        "Content-Type": "application/json"
    }

    print(f"🔍 Fetching from: {endpoint}")

    try:
        response = requests.get(endpoint, headers=headers, timeout=30)

        print(f"📡 Response Status: {response.status_code}")

        if response.status_code == 200:
            data = response.json()
            spaces = data.get('spaces', [])

            print(f"✅ Success! Found {len(spaces)} Genie Space(s)")

            # Save to file
            with open('databricks_spaces.json', 'w') as f:
                json.dump(data, f, indent=2)
            print(f"💾 Full response saved to databricks_spaces.json")

            # Display summary
            if spaces:
                print("\n📊 Genie Spaces Found:")
                print("-" * 60)
                for i, space in enumerate(spaces, 1):
                    print(f"\n{i}. Space ID: {space.get('space_id', 'N/A')}")
                    print(f"   Title: {space.get('title', 'N/A')}")
                    print(f"   Description: {space.get('description', 'N/A')[:100]}...")
                    print(f"   Warehouse ID: {space.get('warehouse_id', 'N/A')}")

                    # Check for available fields
                    print(f"   Available Fields: {', '.join(space.keys())}")

            return spaces

        elif response.status_code == 404:
            print("⚠️  404 Not Found - Genie Spaces API endpoint not available")
            print("   Possible reasons:")
            print("   - Genie is not enabled in this workspace")
            print("   - Wrong API endpoint path")
            print("   - Workspace doesn't have this feature")

        elif response.status_code == 403:
            print("❌ 403 Forbidden - Authentication failed")
            print("   Check if:")
            print("   - Token is valid and not expired")
            print("   - Token has necessary permissions")
            print(f"   Response: {response.text}")

        else:
            print(f"❌ Unexpected status code: {response.status_code}")
            print(f"   Response: {response.text[:500]}")

    except requests.exceptions.Timeout:
        print("❌ Request timed out after 30 seconds")

    except requests.exceptions.ConnectionError as e:
        print(f"❌ Connection error: {e}")

    except Exception as e:
        print(f"❌ Unexpected error: {e}")

    return None

if __name__ == "__main__":
    print("=" * 70)
    print("DATABRICKS GENIE SPACES FETCHER")
    print("=" * 70)
    print()

    spaces = fetch_genie_spaces()

    if spaces:
        print("\n" + "=" * 70)
        print("✅ SUCCESS - Data fetched and saved!")
        print("=" * 70)
    else:
        print("\n" + "=" * 70)
        print("❌ FAILED - No data retrieved")
        print("=" * 70)