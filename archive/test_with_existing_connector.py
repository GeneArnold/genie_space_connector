#!/usr/bin/env python3
"""
Alternative Test - Using Existing Databricks Connector
========================================================

If we can't create CustomEntity assets, let's try using
an existing Databricks connection instead of creating a custom one.
"""

import os
from dotenv import load_dotenv
from pyatlan.client.atlan import AtlanClient
from pyatlan.model.assets import Connection, CustomEntity, DataProduct
from pyatlan.model.enums import AtlanConnectorType
from pyatlan.model.fluent_search import FluentSearch
from pyatlan.errors import AtlanError

# Load environment variables
load_dotenv()


def find_databricks_connection():
    """Find an existing Databricks connection in Atlan"""

    client = AtlanClient()
    print("\nSearching for existing Databricks connections...")

    try:
        # Search for Databricks connections
        search = (
            FluentSearch()
            .where_type_name("Connection")
            .where_attribute("connectorName", "databricks")
            .include_on_results(["name", "qualifiedName", "connectorName"])
            .page_size(10)
        )

        results = client.asset.search(search)

        if results and results.count > 0:
            print(f"Found {results.count} Databricks connection(s):")
            for conn in results.current_page():
                print(f"  - {conn.name} ({conn.qualified_name})")
            return results.current_page()[0].qualified_name
        else:
            print("No Databricks connections found")
            return None

    except Exception as e:
        print(f"Error searching: {e}")
        return None


def test_with_existing_connection():
    """Test creating CustomEntity using an existing connection"""

    print("="*60)
    print("Testing with Existing Connection")
    print("="*60)

    client = AtlanClient()

    # Option 1: Find existing Databricks connection
    existing_conn_qn = find_databricks_connection()

    if existing_conn_qn:
        print(f"\nUsing existing connection: {existing_conn_qn}")
    else:
        # Option 2: Use our custom connection if it exists
        print("\nUsing custom genie-spaces connection")
        existing_conn_qn = "default/genie-spaces/test-genie-connection"

    # Try to create CustomEntity with existing connection
    print("\nCreating CustomEntity with existing connection...")

    try:
        entity = CustomEntity.creator(
            name="Genie Space Test Asset",
            connection_qualified_name=existing_conn_qn
        )

        entity.user_description = "Test Genie Space using existing connection"
        entity.asset_user_defined_type = "Genie Space"

        response = client.asset.save(entity)

        if response.assets_created(asset_type=CustomEntity):
            created = response.assets_created(asset_type=CustomEntity)[0]
            print(f"✓ SUCCESS! Created CustomEntity: {created.name}")
            print(f"  GUID: {created.guid}")
        else:
            print("Entity was updated or already exists")

    except AtlanError as e:
        print(f"✗ ERROR: {e}")

        # Try alternative: Create as DataProduct instead
        print("\nTrying alternative: Create as DataProduct...")
        try:
            dp = DataProduct.creator(
                name="Genie Space as DataProduct",
                data_product_assets_qualified_names=[]
            )
            dp.description = "Genie Space represented as Data Product"

            response = client.asset.save(dp)
            if response.assets_created(asset_type=DataProduct):
                print("✓ Created as DataProduct instead!")
            else:
                print("DataProduct updated or exists")

        except AtlanError as e2:
            print(f"✗ DataProduct also failed: {e2}")

    print("\n" + "="*60)


if __name__ == "__main__":
    test_with_existing_connection()