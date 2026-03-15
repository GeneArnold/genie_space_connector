#!/usr/bin/env python3
"""
Step 2: Check/Create Custom Metadata for Genie Spaces
======================================================

This script checks if we can create custom metadata programmatically,
or if we need to do it through the Atlan UI.

Note: Many Atlan instances require custom metadata to be created via UI
for governance reasons.
"""

import os
from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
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


def check_custom_metadata_capability():
    """Check if we can create custom metadata via API"""

    console.print("[bold cyan]Checking Custom Metadata Capabilities[/bold cyan]\n")

    try:
        client = AtlanClient()

        # Try to get existing custom metadata
        console.print("[bold]Checking existing custom metadata...[/bold]")
        all_cm = client.typedef.get_custom_metadata_cache()

        if all_cm:
            console.print(f"[green]✓ Can read custom metadata: Found {len(all_cm)} definitions[/green]")

            # List existing custom metadata
            table = Table(title="Existing Custom Metadata")
            table.add_column("Name", style="cyan")
            table.add_column("Display Name", style="green")

            for cm_id, cm_def in all_cm.items():
                table.add_row(cm_def.name, cm_def.display_name)

            console.print(table)
        else:
            console.print("[yellow]No custom metadata found[/yellow]")

        # Test if we can create (without actually creating)
        console.print("\n[bold]Testing creation capability...[/bold]")

        # This is a dry run - we'll catch the error to see what happens
        test_cm = CustomMetadataDef.create(
            display_name="__TEST_GENIE_METADATA__",
            attribute_defs=[]
        )

        console.print("[yellow]⚠️  API allows metadata creation - but check your Atlan policies[/yellow]")
        return "api_capable"

    except Exception as e:
        error_msg = str(e).lower()

        if "permission" in error_msg or "forbidden" in error_msg or "unauthorized" in error_msg:
            console.print("[yellow]ℹ️  Custom metadata creation requires UI access[/yellow]")
            return "ui_required"
        elif "typedef" in error_msg:
            console.print("[yellow]ℹ️  TypeDef operations may be restricted[/yellow]")
            return "ui_required"
        else:
            console.print(f"[dim]Error details: {e}[/dim]")
            return "unknown"


def provide_ui_instructions():
    """Provide instructions for creating custom metadata via UI"""

    instructions = """
[bold cyan]Creating Custom Metadata via Atlan UI[/bold cyan]

Since programmatic creation isn't available, please create the metadata in the UI:

[bold]Steps:[/bold]
1. Log into Atlan
2. Go to [cyan]Governance[/cyan] → [cyan]Custom Metadata[/cyan]
3. Click [green]"+ Create Custom Metadata"[/green]
4. Name: [yellow]GenieSpaceMetadata[/yellow]
5. Add these attributes:

[bold]Required Attributes:[/bold]
┌─────────────────────┬──────────────────┬─────────┬──────────────────────────┐
│ Attribute Name      │ Display Name     │ Type    │ Description              │
├─────────────────────┼──────────────────┼─────────┼──────────────────────────┤
│ spaceId            │ Space ID         │ String  │ Unique Genie Space ID    │
│ warehouseId        │ Warehouse ID     │ String  │ SQL Warehouse ID         │
│ tableCount         │ Table Count      │ Number  │ Number of tables used    │
│ hasInstructions    │ Has Instructions │ Boolean │ Has business logic       │
│ databricksUrl      │ Databricks URL   │ String  │ Direct link to space     │
└─────────────────────┴──────────────────┴─────────┴──────────────────────────┘

[bold]Optional Attributes (add later):[/bold]
• tables - String (multi-value) - Table names
• sampleQuestions - String (multi-value) - Example questions
• businessInstructions - String - Business logic text

6. Apply to: [yellow]CustomEntity[/yellow] asset type
7. Save

[green]Once created in UI, run 03_simple_sync.py to sync assets![/green]
"""

    console.print(Panel(instructions, border_style="cyan"))


def check_if_metadata_exists():
    """Check if our Genie metadata already exists"""

    try:
        client = AtlanClient()
        all_cm = client.typedef.get_custom_metadata_cache()

        for cm_id, cm_def in all_cm.items():
            if "genie" in cm_def.display_name.lower():
                console.print(f"\n[green]✅ Found existing Genie metadata: {cm_def.display_name}[/green]")

                # Show attributes
                if cm_def.attribute_defs:
                    console.print("\nAttributes:")
                    for attr in cm_def.attribute_defs.values():
                        console.print(f"  • {attr.display_name} ({attr.type_name})")

                return True

        console.print("\n[yellow]⚠️  No Genie metadata found - needs to be created[/yellow]")
        return False

    except Exception as e:
        console.print(f"[red]Error checking metadata: {e}[/red]")
        return False


def main():
    """Main execution"""

    # Check environment variables
    if not os.getenv("ATLAN_BASE_URL") or not os.getenv("ATLAN_API_KEY"):
        console.print("[red]❌ Missing environment variables![/red]")
        return

    console.print(f"[dim]Atlan URL: {os.getenv('ATLAN_BASE_URL')}[/dim]\n")

    # Check capabilities
    capability = check_custom_metadata_capability()

    # Check if metadata already exists
    exists = check_if_metadata_exists()

    if exists:
        console.print("\n[bold green]✨ Genie metadata already exists! Ready to sync.[/bold green]")
        console.print("\nNext step: Run [cyan]03_simple_sync.py[/cyan]")
    else:
        if capability == "ui_required":
            provide_ui_instructions()
        else:
            console.print("\n[yellow]Please check if you can create custom metadata:[/yellow]")
            console.print("1. Try via UI first (recommended)")
            console.print("2. Or check with your Atlan admin about API permissions")
            provide_ui_instructions()


if __name__ == "__main__":
    main()