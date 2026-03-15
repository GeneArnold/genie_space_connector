#!/usr/bin/env python3
"""
Find how to create a CustomMetadataDict object
"""

import os
from dotenv import load_dotenv
from pyatlan.client.atlan import AtlanClient
from pyatlan.model.assets import CustomEntity
from rich.console import Console

load_dotenv()
console = Console()

# Check what custom metadata classes are available
console.print("[bold]Looking for custom metadata classes...[/bold]\n")

# Check pyatlan.model.custom_metadata module
try:
    from pyatlan.model import custom_metadata
    console.print("✓ Found custom_metadata module")
    classes = [c for c in dir(custom_metadata) if not c.startswith('_')]
    console.print(f"  Classes: {classes}")

    # Check if CustomMetadataDict exists
    if hasattr(custom_metadata, 'CustomMetadataDict'):
        console.print("\n✓ CustomMetadataDict exists")
        cmd = custom_metadata.CustomMetadataDict
        console.print(f"  Type: {cmd}")

    # Check CustomMetadata class
    if hasattr(custom_metadata, 'CustomMetadata'):
        console.print("\n✓ CustomMetadata exists")
        cm_class = custom_metadata.CustomMetadata
        console.print(f"  Type: {cm_class}")

        # Check its methods
        methods = [m for m in dir(cm_class) if not m.startswith('_')]
        console.print(f"  Methods: {methods[:10]}")

        # Try to create one
        console.print("\n[cyan]Trying to create CustomMetadata object...[/cyan]")

        # Check constructor
        import inspect
        sig = inspect.signature(cm_class.__init__)
        console.print(f"  Constructor signature: {sig}")

except ImportError as e:
    console.print(f"[red]Could not import custom_metadata: {e}[/red]")

# Alternative - check if there's a builder or creator
console.print("\n[bold]Checking for builder/creator methods...[/bold]")

client = AtlanClient()
qn = "default/genie-spaces/1772227846/finserv-compliance-demo"

try:
    entity = client.asset.get_by_qualified_name(
        qualified_name=qn,
        asset_type=CustomEntity
    )

    # Check if entity has methods to create custom metadata
    if hasattr(entity, 'custom_metadata'):
        console.print("✓ entity.custom_metadata exists")
        cm = entity.custom_metadata
        console.print(f"  Type: {type(cm)}")

        # Check its attributes/methods
        attrs = [a for a in dir(cm) if not a.startswith('_')]
        console.print(f"  Attributes/methods: {attrs[:10]}")

except Exception as e:
    console.print(f"[red]Error: {e}[/red]")