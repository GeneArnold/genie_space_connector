#!/usr/bin/env python3
"""
Databricks Genie Spaces Exploration Script
==========================================

This script connects to your Databricks workspace and retrieves all Genie Spaces
using the Databricks REST API. It's our first step in understanding the data
structure before building the full Atlan connector.

Requirements:
- Python 3.8+
- .env file with DATABRICKS_TOKEN variable
- Databricks workspace with Genie Spaces enabled
"""

import os
import json
from typing import List, Dict, Optional
import requests
from dotenv import load_dotenv
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.json import JSON
from rich import print as rprint

# Load environment variables
load_dotenv()

# Initialize Rich console for pretty output
console = Console()


class DatabricksGenieClient:
    """Client for interacting with Databricks Genie API"""

    def __init__(self, workspace_url: str, token: str):
        """
        Initialize the Databricks Genie client.

        Args:
            workspace_url: The Databricks workspace URL (e.g., https://dbc-xxx.cloud.databricks.com)
            token: Personal Access Token for authentication
        """
        self.workspace_url = workspace_url.rstrip('/')
        self.token = token
        self.headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }

    def list_genie_spaces(self) -> Optional[List[Dict]]:
        """
        Retrieve all Genie Spaces from the Databricks workspace.

        Returns:
            List of Genie Space objects or None if error
        """
        endpoint = f"{self.workspace_url}/api/2.0/genie/spaces"

        console.print(f"[cyan]🔍 Fetching Genie Spaces from:[/cyan] {endpoint}")

        try:
            response = requests.get(endpoint, headers=self.headers)
            response.raise_for_status()

            data = response.json()
            spaces = data.get('spaces', [])

            console.print(f"[green]✅ Successfully retrieved {len(spaces)} Genie Space(s)[/green]")
            return spaces

        except requests.exceptions.HTTPError as e:
            if response.status_code == 404:
                console.print("[yellow]⚠️  Genie Spaces API endpoint not found. This might mean:[/yellow]")
                console.print("   - Genie is not enabled in this workspace")
                console.print("   - The workspace doesn't have the required features")
            else:
                console.print(f"[red]❌ HTTP Error {response.status_code}: {e}[/red]")
                if response.text:
                    console.print(f"[red]Response: {response.text}[/red]")
            return None

        except requests.exceptions.RequestException as e:
            console.print(f"[red]❌ Connection Error: {e}[/red]")
            return None

    def get_genie_space_details(self, space_id: str, include_serialized: bool = True) -> Optional[Dict]:
        """
        Get detailed information about a specific Genie Space.

        Args:
            space_id: The unique identifier of the Genie Space
            include_serialized: Whether to include the full serialized configuration

        Returns:
            Genie Space details or None if error
        """
        endpoint = f"{self.workspace_url}/api/2.0/genie/spaces/{space_id}"
        if include_serialized:
            endpoint += "?include_serialized_space=true"

        try:
            response = requests.get(endpoint, headers=self.headers)
            response.raise_for_status()
            return response.json()

        except requests.exceptions.RequestException as e:
            console.print(f"[red]❌ Error fetching details for space {space_id}: {e}[/red]")
            return None


def display_spaces_summary(spaces: List[Dict]):
    """
    Display a summary table of all Genie Spaces.

    Args:
        spaces: List of Genie Space objects
    """
    if not spaces:
        console.print("[yellow]No Genie Spaces found in this workspace.[/yellow]")
        return

    # Create a table
    table = Table(title="Databricks Genie Spaces", show_header=True, header_style="bold magenta")
    table.add_column("Space ID", style="cyan", no_wrap=True)
    table.add_column("Title", style="green")
    table.add_column("Description", style="yellow")
    table.add_column("Warehouse ID", style="blue")

    for space in spaces:
        table.add_row(
            space.get('space_id', 'N/A'),
            space.get('title', 'N/A'),
            space.get('description', 'N/A')[:50] + '...' if len(space.get('description', '')) > 50 else space.get('description', 'N/A'),
            space.get('warehouse_id', 'N/A')
        )

    console.print(table)


def save_spaces_to_file(spaces: List[Dict], filename: str = "genie_spaces_data.json"):
    """
    Save the Genie Spaces data to a JSON file for further analysis.

    Args:
        spaces: List of Genie Space objects
        filename: Output filename
    """
    with open(filename, 'w') as f:
        json.dump(spaces, f, indent=2)
    console.print(f"[green]💾 Data saved to {filename}[/green]")


def analyze_space_structure(spaces: List[Dict]):
    """
    Analyze and display the structure of Genie Space objects.

    Args:
        spaces: List of Genie Space objects
    """
    if not spaces:
        return

    console.print("\n[bold cyan]📊 Genie Space Data Structure Analysis:[/bold cyan]")

    # Get the first space as a sample
    sample_space = spaces[0]

    # Display available fields
    console.print("\n[bold]Available fields in Genie Space objects:[/bold]")
    for key, value in sample_space.items():
        value_type = type(value).__name__
        preview = str(value)[:50] + '...' if len(str(value)) > 50 else str(value)
        console.print(f"  • [cyan]{key}[/cyan] ({value_type}): {preview}")

    # Display full sample (first space)
    console.print("\n[bold]Sample Genie Space (full JSON):[/bold]")
    console.print(Panel(JSON(json.dumps(sample_space, indent=2)), title=f"Space: {sample_space.get('title', 'Unknown')}", expand=False))


def main():
    """Main execution function"""

    console.print(Panel.fit(
        "[bold cyan]Databricks Genie Spaces Explorer[/bold cyan]\n"
        "Connecting to Databricks to discover AI/BI Genie Spaces",
        border_style="cyan"
    ))

    # Configuration
    DATABRICKS_URL = "https://dbc-8d941db8-48cd.cloud.databricks.com"
    DATABRICKS_TOKEN = os.getenv("DATABRICKS_TOKEN")

    if not DATABRICKS_TOKEN:
        console.print("[red]❌ Error: DATABRICKS_TOKEN not found in .env file[/red]")
        console.print("Please add your Personal Access Token to the .env file:")
        console.print("DATABRICKS_TOKEN=your_token_here")
        return

    # Display configuration
    console.print(f"\n[bold]Configuration:[/bold]")
    console.print(f"  • Workspace: {DATABRICKS_URL}")
    console.print(f"  • Token: {'*' * 8}{DATABRICKS_TOKEN[-4:] if len(DATABRICKS_TOKEN) > 4 else '****'}")
    console.print()

    # Initialize client
    client = DatabricksGenieClient(DATABRICKS_URL, DATABRICKS_TOKEN)

    # Fetch Genie Spaces
    spaces = client.list_genie_spaces()

    if spaces is not None:
        # Display summary
        display_spaces_summary(spaces)

        # Analyze structure
        analyze_space_structure(spaces)

        # Save to file
        save_spaces_to_file(spaces)

        # Fetch detailed info for first space (if exists)
        if spaces and len(spaces) > 0:
            console.print("\n[bold cyan]🔍 Fetching detailed info for first space...[/bold cyan]")
            first_space_id = spaces[0].get('space_id')
            if first_space_id:
                details = client.get_genie_space_details(first_space_id)
                if details:
                    # Save detailed data
                    with open('genie_space_detailed_sample.json', 'w') as f:
                        json.dump(details, f, indent=2)
                    console.print(f"[green]💾 Detailed data saved to genie_space_detailed_sample.json[/green]")

        # Summary for Atlan integration
        console.print("\n" + "="*50)
        console.print("[bold green]✨ Summary for Atlan Integration:[/bold green]")
        console.print(f"  • Found {len(spaces)} Genie Space(s)")
        console.print("  • Key metadata fields available:")
        if spaces:
            sample = spaces[0]
            console.print(f"    - space_id: Unique identifier")
            console.print(f"    - title: Display name")
            console.print(f"    - description: Space purpose/details")
            console.print(f"    - warehouse_id: Associated SQL warehouse")
            if 'serialized_space' in sample:
                console.print(f"    - serialized_space: Full configuration available")
        console.print("\n[cyan]Next steps:[/cyan]")
        console.print("  1. Review the saved JSON files to understand the data structure")
        console.print("  2. Design the Atlan CustomEntity attributes based on available fields")
        console.print("  3. Build the Temporal workflow to sync these spaces to Atlan")

    else:
        console.print("\n[yellow]⚠️  No data retrieved. Please check:[/yellow]")
        console.print("  1. Your Personal Access Token is valid")
        console.print("  2. The workspace URL is correct")
        console.print("  3. Genie Spaces are enabled in your workspace")
        console.print("  4. Your token has the necessary permissions")


if __name__ == "__main__":
    main()