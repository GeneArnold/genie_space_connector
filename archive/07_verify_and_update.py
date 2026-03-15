#!/usr/bin/env python3
"""
Verify and Update Existing Genie Spaces
========================================

This script directly checks for specific Genie Spaces and updates them.
"""

import os
import json
from typing import Dict, Optional
import requests
from dotenv import load_dotenv
from rich.console import Console
import re

# Load environment variables
load_dotenv()

# Initialize console
console = Console()

try:
    from pyatlan.client.atlan import AtlanClient
    from pyatlan.model.assets import CustomEntity
    from pyatlan.errors import AtlanError
except ImportError as e:
    console.print(f"[red]❌ Import error: {e}[/red]")
    exit(1)


class VerifyAndUpdate:
    """Verify and update existing Genie Spaces"""

    def __init__(self):
        self.client = AtlanClient()
        self.connection_qn = "default/genie-spaces/1772227846"

        # Databricks config
        self.databricks_url = "https://dbc-8d941db8-48cd.cloud.databricks.com"
        self.databricks_token = os.getenv("DATABRICKS_TOKEN")
        self.databricks_headers = {
            "Authorization": f"Bearer {self.databricks_token}",
            "Content-Type": "application/json"
        }

    def get_all_spaces_from_databricks(self):
        """Get all spaces from Databricks"""
        endpoint = f"{self.databricks_url}/api/2.0/genie/spaces"

        try:
            response = requests.get(endpoint, headers=self.databricks_headers)
            response.raise_for_status()
            return response.json().get('spaces', [])
        except Exception as e:
            console.print(f"[red]Error fetching from Databricks: {e}[/red]")
            return []

    def build_qualified_name(self, space_name: str) -> str:
        """Build the expected qualified name for a space"""
        safe_name = re.sub(r'[^a-zA-Z0-9_-]', '-', space_name.lower())
        return f"{self.connection_qn}/{safe_name}"

    def get_entity_by_qn(self, qualified_name: str) -> Optional[CustomEntity]:
        """Try to get an entity by qualified name"""
        try:
            entity = self.client.asset.get_by_qualified_name(
                qualified_name=qualified_name,
                asset_type=CustomEntity
            )
            return entity
        except Exception:
            return None

    def extract_metadata(self, space: Dict) -> Dict:
        """Extract basic metadata from space"""
        return {
            "space_id": space.get('space_id', ''),
            "warehouse_id": space.get('warehouse_id', ''),
            "tables": [],  # Would need detailed fetch for this
            "table_count": 0,
            "has_instructions": False
        }

    def format_tables_rich_text(self, metadata: Dict) -> str:
        """Format tables for rich text field"""
        return "<p><i>Tables information pending detailed fetch</i></p>"

    def update_entity(self, entity: CustomEntity, metadata: Dict) -> bool:
        """Update an entity with custom metadata"""
        try:
            console.print(f"    Current state:")
            console.print(f"      Name: {entity.name}")
            console.print(f"      GUID: {entity.guid}")
            console.print(f"      QN: {entity.qualified_name}")

            # Check current custom attributes
            if hasattr(entity, 'custom_attributes') and entity.custom_attributes:
                console.print(f"      Has custom attributes: Yes")
                console.print(f"      Custom attributes: {entity.custom_attributes}")
            else:
                console.print(f"      Has custom attributes: No")

            # Create updater
            updater = entity.trim_to_required()

            # Prepare custom metadata
            custom_metadata_dict = {
                "spaceid": metadata['space_id'],
                "warehouseid": metadata['warehouse_id'],
                "tableCount": str(metadata['table_count']),
                "tables": self.format_tables_rich_text(metadata),
                "hasInstructions": str(metadata['has_instructions']).lower()
            }

            # Set custom metadata
            updater.custom_attributes = {
                "GeneSpacesDetails": json.dumps(custom_metadata_dict)
            }

            console.print(f"    Applying custom metadata...")
            response = self.client.asset.save(updater)

            if response.assets_updated(asset_type=CustomEntity):
                updated = response.assets_updated(asset_type=CustomEntity)[0]
                console.print(f"    [green]✓ Updated successfully[/green]")

                # Verify the update
                if hasattr(updated, 'custom_attributes') and updated.custom_attributes:
                    console.print(f"    [green]✓ Custom attributes confirmed on updated entity[/green]")
                else:
                    console.print(f"    [yellow]⚠ Custom attributes not visible on response[/yellow]")

                return True
            else:
                console.print(f"    [yellow]⚠ No update detected in response[/yellow]")
                return False

        except Exception as e:
            console.print(f"    [red]✗ Error: {e}[/red]")
            return False

    def verify_and_update_all(self):
        """Main process to verify and update all spaces"""

        console.print("[bold cyan]🔍 Verifying and Updating Genie Spaces[/bold cyan]\n")

        # Get all spaces from Databricks
        console.print("[bold]Fetching spaces from Databricks...[/bold]")
        spaces = self.get_all_spaces_from_databricks()
        console.print(f"[green]Found {len(spaces)} spaces in Databricks[/green]\n")

        # Check each space in Atlan
        console.print("[bold]Checking and updating in Atlan...[/bold]\n")
        found_count = 0
        updated_count = 0

        for space in spaces:
            space_name = space.get('title', 'Unknown')
            console.print(f"[cyan]Processing: {space_name}[/cyan]")

            # Build expected qualified name
            qn = self.build_qualified_name(space_name)
            console.print(f"  Expected QN: {qn}")

            # Try to get the entity
            entity = self.get_entity_by_qn(qn)

            if entity:
                console.print(f"  [green]✓ Found in Atlan[/green]")
                found_count += 1

                # Extract metadata
                metadata = self.extract_metadata(space)

                # Update with custom metadata
                if self.update_entity(entity, metadata):
                    updated_count += 1
            else:
                console.print(f"  [yellow]✗ Not found in Atlan[/yellow]")
                console.print(f"    Try running the simple sync first to create the entity")

            console.print()

        # Summary
        console.print("="*50)
        console.print(f"[bold]Summary:[/bold]")
        console.print(f"  Spaces in Databricks: {len(spaces)}")
        console.print(f"  Found in Atlan: {found_count}")
        console.print(f"  Successfully updated: {updated_count}")

        if updated_count > 0:
            console.print(f"\n[green]✅ Check your Genie Spaces in Atlan UI![/green]")
            console.print("The custom metadata should now be visible in the 'Gene Spaces Details' section.")
        else:
            console.print(f"\n[yellow]⚠ No updates were successful.[/yellow]")
            console.print("Possible reasons:")
            console.print("  1. The entities don't exist (run simple sync first)")
            console.print("  2. The custom metadata set isn't configured correctly")
            console.print("  3. Permission issues with updating custom metadata")


def main():
    # Check environment
    required = ["DATABRICKS_TOKEN", "ATLAN_BASE_URL", "ATLAN_API_KEY"]
    missing = [var for var in required if not os.getenv(var)]

    if missing:
        console.print(f"[red]Missing environment variables: {', '.join(missing)}[/red]")
        return

    # Run verification and update
    updater = VerifyAndUpdate()
    updater.verify_and_update_all()


if __name__ == "__main__":
    main()