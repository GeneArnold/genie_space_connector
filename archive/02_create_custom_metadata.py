#!/usr/bin/env python3
"""
Step 2: Create Custom Metadata Attributes for Genie Spaces
============================================================

This script creates custom metadata attributes that we'll use to store
Genie Space-specific information in Atlan.

Starting small with essential fields, then we can expand.

Prerequisites:
- 01_setup_genie_connector.py has been run successfully
- ATLAN_BASE_URL and ATLAN_API_KEY in .env file
"""

import os
from dotenv import load_dotenv
from rich.console import Console
from rich.table import Table

# Load environment variables
load_dotenv()

# Initialize console
console = Console()

# Import pyatlan
try:
    from pyatlan.client.atlan import AtlanClient
    from pyatlan.model.typedef import CustomMetadataDef, AttributeDef
    from pyatlan.model.enums import AtlanCustomAttributePrimitiveType
except ImportError:
    console.print("[red]❌ pyatlan not installed. Run: pip install pyatlan[/red]")
    exit(1)


def create_genie_custom_metadata():
    """Create custom metadata definition for Genie Spaces"""

    console.print("[bold cyan]Creating Custom Metadata for Genie Spaces[/bold cyan]\n")

    # Initialize Atlan client
    client = AtlanClient()

    # Define the custom metadata set name
    cm_name = "GenieSpaceMetadata"
    display_name = "Genie Space Metadata"

    console.print(f"Creating custom metadata set: [bold]{display_name}[/bold]\n")

    # Define attributes - starting small!
    attributes_to_create = [
        {
            "name": "spaceId",
            "display_name": "Space ID",
            "description": "Unique identifier of the Genie Space in Databricks",
            "type": AtlanCustomAttributePrimitiveType.STRING,
            "multi_valued": False
        },
        {
            "name": "warehouseId",
            "display_name": "Warehouse ID",
            "description": "ID of the SQL warehouse used by this Genie Space",
            "type": AtlanCustomAttributePrimitiveType.STRING,
            "multi_valued": False
        },
        {
            "name": "tableCount",
            "display_name": "Table Count",
            "description": "Number of tables used by this Genie Space",
            "type": AtlanCustomAttributePrimitiveType.INTEGER,
            "multi_valued": False
        },
        {
            "name": "hasInstructions",
            "display_name": "Has Business Instructions",
            "description": "Whether this space has custom business logic instructions",
            "type": AtlanCustomAttributePrimitiveType.BOOLEAN,
            "multi_valued": False
        },
        {
            "name": "databricksUrl",
            "display_name": "Databricks URL",
            "description": "Direct link to the Genie Space in Databricks",
            "type": AtlanCustomAttributePrimitiveType.STRING,
            "multi_valued": False
        },
        # We'll add these in the next iteration:
        # - tables (STRING, multi_valued=True) - list of table names
        # - sampleQuestions (STRING, multi_valued=True) - example questions
        # - businessInstructions (STRING) - full text instructions
    ]

    # Create attribute definitions
    attribute_defs = []
    for attr in attributes_to_create:
        attr_def = AttributeDef.create(
            display_name=attr["display_name"],
            multi_valued=attr.get("multi_valued", False)
        )
        attr_def.description = attr["description"]
        attr_def.primitive_type = attr["type"]
        attribute_defs.append(attr_def)

        console.print(f"  • {attr['display_name']} ({attr['type'].value})")

    try:
        # Create the custom metadata definition
        cm_def = CustomMetadataDef.create(
            display_name=display_name,
            attribute_defs=attribute_defs
        )
        cm_def.description = "Custom metadata for Databricks Genie Spaces"

        # Apply to CustomEntity assets
        cm_def.applicable_asset_types = {"CustomEntity"}

        # Save to Atlan
        console.print(f"\n[bold]Saving custom metadata to Atlan...[/bold]")
        client.typedef.create(cm_def)

        console.print(f"[green]✅ Successfully created custom metadata: {display_name}[/green]")
        return True

    except Exception as e:
        if "already exists" in str(e).lower():
            console.print(f"[yellow]ℹ️  Custom metadata '{display_name}' already exists[/yellow]")
            return True
        else:
            console.print(f"[red]❌ Error creating custom metadata: {e}[/red]")
            return False


def list_custom_metadata():
    """List all custom metadata definitions to verify creation"""

    console.print("\n[bold]Existing Custom Metadata Sets:[/bold]")

    try:
        client = AtlanClient()

        # Get all custom metadata
        all_cm = client.typedef.get_custom_metadata_cache()

        # Create a table
        table = Table(title="Custom Metadata in Atlan")
        table.add_column("Name", style="cyan")
        table.add_column("Display Name", style="green")
        table.add_column("Attribute Count", style="yellow")

        for cm_id, cm_def in all_cm.items():
            if "genie" in cm_def.display_name.lower():
                table.add_row(
                    cm_def.name,
                    cm_def.display_name,
                    str(len(cm_def.attribute_defs))
                )

        console.print(table)
        return True

    except Exception as e:
        console.print(f"[red]Error listing custom metadata: {e}[/red]")
        return False


def main():
    """Main execution"""

    # Check environment variables
    if not os.getenv("ATLAN_BASE_URL") or not os.getenv("ATLAN_API_KEY"):
        console.print("[red]❌ Missing environment variables![/red]")
        console.print("Please add to your .env file:")
        console.print("  ATLAN_BASE_URL=https://yourdomain.atlan.com")
        console.print("  ATLAN_API_KEY=your_api_token")
        return

    console.print(f"[dim]Atlan URL: {os.getenv('ATLAN_BASE_URL')}[/dim]\n")

    # Create custom metadata
    if create_genie_custom_metadata():
        list_custom_metadata()

        console.print("\n[bold green]✨ Custom metadata created successfully![/bold green]")
        console.print("\nWe created these attributes:")
        console.print("  • spaceId - Unique identifier")
        console.print("  • warehouseId - SQL warehouse ID")
        console.print("  • tableCount - Number of tables")
        console.print("  • hasInstructions - Has business logic")
        console.print("  • databricksUrl - Direct link")

        console.print("\n[cyan]Next steps:[/cyan]")
        console.print("1. Run 03_simple_sync.py to create Genie Space assets")
        console.print("2. Later we can add more attributes like:")
        console.print("   - tables[] - list of table names")
        console.print("   - sampleQuestions[] - example queries")
        console.print("   - businessInstructions - full text")


if __name__ == "__main__":
    main()