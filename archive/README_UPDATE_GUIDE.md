# 📝 Atlan README Update Guide

## Overview
This guide shows how to update the README section of assets in Atlan using the PyAtlan SDK.

## Key Concepts

### README Requirements
- Content **MUST** be HTML (not plain text or Markdown)
- Asset must exist before adding README
- README replaces existing content (no append)
- Works for ANY asset type (CustomEntity, Table, Dashboard, etc.)

## Simple README Update Script

```python
#!/usr/bin/env python3
"""
Simple script to update an asset's README section in Atlan.
"""

from pyatlan.client.atlan import AtlanClient
from pyatlan.model.assets import Readme, Table

def update_asset_readme():
    """Update (or create) a README for an asset."""

    # Initialize the Atlan client
    print("🔌 Connecting to Atlan...")
    client = AtlanClient()
    print("✅ Connected!\n")

    # =========================================================================
    # STEP 1: Define your README content (must be HTML)
    # =========================================================================

    readme_content = """
    <h1>📊 Sales Data Overview</h1>

    <h2>Description</h2>
    <p>This table contains daily sales transaction data from all retail locations.</p>

    <h2>Key Information</h2>
    <ul>
        <li><strong>Update Frequency:</strong> Daily at 3:00 AM UTC</li>
        <li><strong>Data Source:</strong> POS System</li>
        <li><strong>Owner:</strong> Sales Analytics Team</li>
    </ul>

    <h2>Usage Notes</h2>
    <p>⚠️ <strong>Important:</strong> This data is refreshed daily.
    For real-time data, use the <code>SALES_REALTIME</code> view instead.</p>

    <h3>Common Queries</h3>
    <pre><code>-- Get today's sales
SELECT * FROM SALES_DATA
WHERE transaction_date = CURRENT_DATE;
</code></pre>

    <h2>Contact</h2>
    <p>Questions? Contact: <a href="mailto:sales-analytics@company.com">sales-analytics@company.com</a></p>
    """

    # =========================================================================
    # STEP 2: Specify the asset to update
    # =========================================================================

    # Option A: Update by GUID (if you know it)
    asset_guid = "your-asset-guid-here"  # Replace with actual GUID
    asset_name = "SALES_DATA"  # Name of the asset

    # Option B: Update by qualified name (uncomment to use)
    # asset_qualified_name = "default/snowflake/1234567890/MY_DB/MY_SCHEMA/MY_TABLE"
    # asset_name = "MY_TABLE"

    # =========================================================================
    # STEP 3: Create the README
    # =========================================================================

    print(f"📝 Creating README for asset: {asset_name}")

    # Create README using asset reference by GUID
    readme = Readme.creator(
        asset=Table.ref_by_guid(guid=asset_guid),
        content=readme_content,
        asset_name=asset_name
    )

    # OR create README using qualified name (uncomment to use):
    # readme = Readme.creator(
    #     asset=Table.ref_by_qualified_name(qualified_name=asset_qualified_name),
    #     content=readme_content,
    #     asset_name=asset_name
    # )

    # =========================================================================
    # STEP 4: Save the README
    # =========================================================================

    print("💾 Saving README...")
    response = client.asset.save(readme)

    # =========================================================================
    # STEP 5: Verify the result
    # =========================================================================

    if response.assets_created(asset_type=Readme):
        print("✅ README created successfully!")
        created_readme = response.assets_created(asset_type=Readme)[0]
        print(f"   README GUID: {created_readme.guid}")

    if response.assets_updated(asset_type=Table):
        print("✅ Asset updated with README!")
        updated_asset = response.assets_updated(asset_type=Table)[0]
        print(f"   Asset: {updated_asset.name}")

    print("\n" + "="*70)
    print("🎉 SUCCESS! README has been added/updated!")
    print("="*70)
    print("\nYou can now view this README in the Atlan UI on the asset's page.")

    return response

if __name__ == "__main__":
    try:
        update_asset_readme()
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
```

## Minimal Version

If you just want the bare essentials:

```python
from pyatlan.client.atlan import AtlanClient
from pyatlan.model.assets import Readme, Table

# Initialize client
client = AtlanClient()

# Define README content (HTML)
content = "<h1>My README</h1><p>This is important information about this asset.</p>"

# Create and save README
readme = Readme.creator(
    asset=Table.ref_by_guid(guid="your-asset-guid"),  # Replace with your asset GUID
    content=content,
    asset_name="MY_TABLE"  # Replace with your asset name
)

response = client.asset.save(readme)
print("✅ README updated!")
```

## Key Points

1. **README content MUST be HTML** - Plain text won't render properly
2. **Asset must exist first** - You can't create a README for a non-existent asset
3. **Use either GUID or qualified name** to reference the asset
4. **Works for ANY asset type** - Not just Tables! (Glossary terms, columns, dashboards, etc.)

## Quick Reference: Common Asset Types

Replace Table with any asset type:

```python
# For a Glossary Term
from pyatlan.model.assets import AtlasGlossaryTerm
readme = Readme.creator(
    asset=AtlasGlossaryTerm.ref_by_guid(guid="term-guid"),
    content=content,
    asset_name="Term Name"
)

# For a Column
from pyatlan.model.assets import Column
readme = Readme.creator(
    asset=Column.ref_by_guid(guid="column-guid"),
    content=content,
    asset_name="COLUMN_NAME"
)

# For a Dashboard
from pyatlan.model.assets import TableauDashboard
readme = Readme.creator(
    asset=TableauDashboard.ref_by_guid(guid="dashboard-guid"),
    content=content,
    asset_name="Sales Dashboard"
)

# For CustomEntity (Genie Spaces!)
from pyatlan.model.assets import CustomEntity
readme = Readme.creator(
    asset=CustomEntity.ref_by_guid(guid="entity-guid"),
    content=content,
    asset_name="Genie Space Name"
)
```

## Pro Tips 💡

### 1. Find Asset GUID Easily
```python
# Search for your asset to get its GUID
from pyatlan.model.fluent_search import FluentSearch

results = FluentSearch().where(Table.NAME.eq("SALES_DATA")).execute(client=client)
if results:
    asset_guid = results.current_page()[0].guid
    print(f"Asset GUID: {asset_guid}")
```

### 2. Use Markdown-to-HTML Converter
```python
# If you prefer writing in Markdown
import markdown

markdown_content = """
# My README
## Overview
This is **important** information.
"""

html_content = markdown.markdown(markdown_content)
# Now use html_content in your README
```

### 3. Update Existing README
The script above will replace any existing README. There's no "append" - it's always a full replacement.

## For Genie Spaces Implementation

For our Genie Spaces connector, we can generate README content dynamically:

```python
def create_genie_space_readme(space_data):
    """Generate HTML README for a Genie Space."""

    readme_html = f"""
    <h1>🚀 {space_data.get('displayName', 'Genie Space')}</h1>

    <h2>Overview</h2>
    <p>{space_data.get('description', 'No description available.')}</p>

    <h2>Space Details</h2>
    <ul>
        <li><strong>Space ID:</strong> <code>{space_data.get('spaceId', 'N/A')}</code></li>
        <li><strong>Warehouse:</strong> {space_data.get('warehouseId', 'N/A')}</li>
        <li><strong>Created:</strong> {space_data.get('created_at', 'Unknown')}</li>
        <li><strong>Last Modified:</strong> {space_data.get('updated_at', 'Unknown')}</li>
    </ul>

    <h2>Tables</h2>
    <p>This Genie Space contains <strong>{len(space_data.get('tables', []))}</strong> tables.</p>

    <h2>Access</h2>
    <p>To access this Genie Space in Databricks, use Space ID: <code>{space_data.get('spaceId')}</code></p>
    """

    return readme_html
```

## Integration with CustomEntity

When creating or updating a Genie Space CustomEntity:

```python
# Step 1: Create/update the CustomEntity first
custom_entity = CustomEntity()
custom_entity.name = "My Genie Space"
# ... set other properties
response = client.asset.save(custom_entity)
entity_guid = response.assets_created(asset_type=CustomEntity)[0].guid

# Step 2: Add README
readme_content = create_genie_space_readme(space_data)
readme = Readme.creator(
    asset=CustomEntity.ref_by_guid(guid=entity_guid),
    content=readme_content,
    asset_name=custom_entity.name
)
response = client.asset.save(readme)
```

---

**Note**: README updates use regular `save()`, not `save_merging_cm()` which is only for custom metadata.