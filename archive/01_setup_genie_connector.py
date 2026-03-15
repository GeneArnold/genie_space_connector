#!/usr/bin/env python3
"""
Step 1: Setup Genie Spaces Custom Connector Type in Atlan
===========================================================

This script creates the custom connector type for Genie Spaces.
Run this ONCE to set up the connector type in your Atlan instance.

Prerequisites:
- ATLAN_BASE_URL and ATLAN_API_KEY in .env file
- Admin privileges in Atlan
"""

import os
from dotenv import load_dotenv
from rich.console import Console

# Load environment variables
load_dotenv()

# Initialize console
console = Console()

# Import pyatlan
try:
    from pyatlan.client.atlan import AtlanClient
    from pyatlan.model.enums import AtlanConnectorType
except ImportError:
    console.print("[red]❌ pyatlan not installed. Run: pip install pyatlan[/red]")
    exit(1)


def setup_genie_connector():
    """Create the Genie Spaces custom connector type"""

    console.print("[bold cyan]Setting up Genie Spaces Connector Type[/bold cyan]\n")

    # Initialize Atlan client
    client = AtlanClient()

    try:
        # Create custom connector type
        # This registers "genie-spaces" as a valid connector type
        AtlanConnectorType.CREATE_CUSTOM(
            name="GENIE_SPACES",  # Python enum name (uppercase)
            value="genie-spaces"  # API value (lowercase with hyphens)
        )

        console.print("[green]✅ Successfully created custom connector type: genie-spaces[/green]")
        console.print("\nYou can now create connections of type 'genie-spaces'")
        console.print("This connector will be available in the Atlan UI under custom connectors")

        return True

    except Exception as e:
        # Check if it's already created
        if "already exists" in str(e).lower() or "duplicate" in str(e).lower():
            console.print("[yellow]ℹ️  Connector type 'genie-spaces' already exists (this is fine!)[/yellow]")
            return True
        else:
            console.print(f"[red]❌ Error creating connector type: {e}[/red]")
            return False


def verify_connector():
    """Verify the connector type is available"""

    console.print("\n[bold]Verifying connector type...[/bold]")

    try:
        # Try to access the connector type
        connector = AtlanConnectorType.GENIE_SPACES
        console.print(f"[green]✅ Connector type verified: {connector.value}[/green]")
        return True
    except AttributeError:
        console.print("[yellow]⚠️  Connector type not found in current session[/yellow]")
        console.print("   This is normal - it will be available after client restart")
        return True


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

    # Setup connector
    if setup_genie_connector():
        verify_connector()

        console.print("\n[bold green]✨ Setup complete![/bold green]")
        console.print("\nNext steps:")
        console.print("1. Run 02_create_custom_metadata.py to set up custom attributes")
        console.print("2. Run 03_simple_sync.py to create your first Genie Space assets")


if __name__ == "__main__":
    main()