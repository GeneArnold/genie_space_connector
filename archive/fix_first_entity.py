#!/usr/bin/env python3
"""
Fix the Wide World Importers entity to have all fields again
"""

import os
import json
from dotenv import load_dotenv
from pyatlan.client.atlan import AtlanClient
from pyatlan.model.assets import CustomEntity
from rich.console import Console

load_dotenv()
console = Console()

client = AtlanClient()
qn = "default/genie-spaces/1772227846/wide-world-importers---processed-gold"

# Get entity
entity = client.asset.get_by_qualified_name(qualified_name=qn, asset_type=CustomEntity)

# Create updater
updater = entity.trim_to_required()

# Restore full metadata
custom_metadata = {
    "spaceid": "01f10ea33fc010dcb2dc604b75ac4336",
    "warehouseid": "2b6f29859d604d29",
    "tableCount": "4",
    "tables": """<table style="width:100%; border-collapse: collapse;">
<thead>
<tr style="background-color: #f0f0f0;">
<th style="border: 1px solid #ddd; padding: 8px;">Table</th>
<th style="border: 1px solid #ddd; padding: 8px;">Description</th>
</tr>
</thead>
<tbody>
<tr>
<td style="border: 1px solid #ddd; padding: 8px; font-family: monospace;"><b>wide_world_importers</b>.processed_gold.<b>dim_customer</b></td>
<td style="border: 1px solid #ddd; padding: 8px;">—</td>
</tr>
<tr>
<td style="border: 1px solid #ddd; padding: 8px; font-family: monospace;"><b>wide_world_importers</b>.processed_gold.<b>dim_employee</b></td>
<td style="border: 1px solid #ddd; padding: 8px;">—</td>
</tr>
<tr>
<td style="border: 1px solid #ddd; padding: 8px; font-family: monospace;"><b>wide_world_importers</b>.processed_gold.<b>dim_stockitem</b></td>
<td style="border: 1px solid #ddd; padding: 8px;">—</td>
</tr>
<tr>
<td style="border: 1px solid #ddd; padding: 8px; font-family: monospace;"><b>wide_world_importers</b>.processed_gold.<b>fact_orders</b></td>
<td style="border: 1px solid #ddd; padding: 8px;">—</td>
</tr>
</tbody>
</table>""",
    "hasInstructions": "false"
}

updater.custom_attributes = {
    "GeneSpacesDetails": json.dumps(custom_metadata)
}

response = client.asset.save(updater)
console.print("[green]✓ Fixed Wide World Importers entity[/green]")