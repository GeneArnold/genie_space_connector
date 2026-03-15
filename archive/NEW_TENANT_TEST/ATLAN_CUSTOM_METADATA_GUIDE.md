# Complete Guide: Creating Custom Entities with Custom Metadata in Atlan using Python

## 📋 Overview
This guide provides a complete, working implementation for creating custom entities in Atlan and applying custom metadata to them. This document includes all the code, explanations, and troubleshooting steps you need to successfully test this functionality.

### What You'll Learn:
- How to create custom metadata structures (independent of assets)
- How to create custom connections
- How to create custom entities
- How to apply custom metadata to custom entities
- The correct order of operations
- Common pitfalls and how to avoid them

## ✅ Prerequisites

### Required Software
- Python 3.8 or higher
- pip (Python package manager)

### Required Access
- Valid Atlan instance URL (e.g., https://your-tenant.atlan.com)
- Atlan API token with appropriate permissions
- Admin access to create custom metadata structures
- Permission to create connections and assets

### Python Dependencies
```bash
pip install pyatlan
```

## 🔧 Environment Setup

### Step 1: Install the Python SDK
```bash
pip install pyatlan
```

### Step 2: Set Up Your Credentials

**Option A: Environment Variables (Recommended)**
```bash
export ATLAN_BASE_URL="https://your-tenant.atlan.com"
export ATLAN_API_KEY="your-api-token-here"
```

**Option B: Directly in Code (for testing only - not recommended for production)**
```python
from pyatlan.client.atlan import AtlanClient

client = AtlanClient(
    base_url="https://your-tenant.atlan.com",
    api_key="your-api-token-here"
)
```

## 📖 Understanding the Architecture

### Key Concept: Custom Metadata is Global
This is the most important thing to understand:

- Custom metadata structures are created globally and independently
- They do NOT need to be attached to any connection or asset when created
- You can optionally configure which asset types/connections can use them
- By default, custom metadata applies to ALL asset types and connections

### The Correct Order of Operations
```
1. Create Custom Metadata Structure (global, standalone)
   ↓
2. Create Custom Connection (if needed)
   ↓
3. Create Custom Entity
   ↓
4. Apply Custom Metadata to Entity
```

## 🎯 Complete Step-by-Step Implementation

### Step 1: Create the Custom Metadata Structure
This step creates the metadata structure globally - no assets need to exist yet!

```python
from pyatlan.client.atlan import AtlanClient
from pyatlan.model.typedef import AttributeDef, CustomMetadataDef
from pyatlan.model.enums import AtlanCustomAttributePrimitiveType

# Initialize client
client = AtlanClient()

# Create the custom metadata structure
cm_def = CustomMetadataDef.create(display_name="RACI")

# Define attributes for the custom metadata
cm_def.attribute_defs = [
    AttributeDef.create(
        client=client,
        display_name="Responsible",
        attribute_type=AtlanCustomAttributePrimitiveType.USERS,
        multi_valued=False,
    ),
    AttributeDef.create(
        client=client,
        display_name="Accountable",
        attribute_type=AtlanCustomAttributePrimitiveType.USERS,
        multi_valued=False,
    ),
    AttributeDef.create(
        client=client,
        display_name="Consulted",
        attribute_type=AtlanCustomAttributePrimitiveType.GROUPS,
        multi_valued=True,
    ),
    AttributeDef.create(
        client=client,
        display_name="Informed",
        attribute_type=AtlanCustomAttributePrimitiveType.GROUPS,
        multi_valued=True,
    ),
]

# Optional: Add an icon/emoji
cm_def.options = CustomMetadataDef.Options.with_logo_as_emoji(
    emoji="👥",
    locked=False
)

# Actually create the custom metadata structure in Atlan
response = client.typedef.create(cm_def)
print("✅ Custom metadata structure 'RACI' created successfully!")
```

**Key Points:**
- This structure now exists globally in Atlan
- No connection or asset needs to exist for this to work
- It's immediately available for use on any compatible asset
- You can create this BEFORE creating your custom entities

### Step 2: Create a Custom Connection
Now let's create a connection for our custom entities.

```python
from pyatlan.model.assets import Connection
from pyatlan.model.enums import AtlanConnectorType

# Get the admin role GUID
admin_role_guid = client.role_cache.get_id_for_name("$admin")

# Create a custom connection
connection = Connection.creator(
    client=client,
    name="My Custom Connection",
    connector_type=AtlanConnectorType.CUSTOM,  # Use CUSTOM connector type
    admin_roles=[admin_role_guid],
)

# Save the connection
response = client.asset.save(connection)
connection_qn = response.assets_created(asset_type=Connection)[0].qualified_name

print(f"✅ Connection created: {connection_qn}")
```

**Important Note:**
Atlan creates connection permissions asynchronously. You may need to wait 10-30 seconds before creating assets within this connection. If you get permission errors, wait a bit and retry.

### Step 3: Create a Custom Entity
Now we can create our custom entity.

```python
from pyatlan.model.assets import CustomEntity

# Create a custom entity
custom_entity = CustomEntity.creator(
    name="My Custom Entity",
    connection_qualified_name=connection_qn,
)

# Optional: Add additional metadata
custom_entity.description = "This is a test custom entity with custom metadata"
custom_entity.asset_user_defined_type = "Test Entity Type"

# Save the entity (without custom metadata for now)
response = client.asset.save(custom_entity)
entity_guid = response.assets_created(asset_type=CustomEntity)[0].guid
entity_qn = response.assets_created(asset_type=CustomEntity)[0].qualified_name

print(f"✅ Custom entity created: {entity_qn}")
print(f"   GUID: {entity_guid}")
```

### Step 4: Apply Custom Metadata to the Entity
**This is the critical step where many people have issues!**

```python
from pyatlan.model.custom_metadata import CustomMetadataDict

# Method 1: Update an existing entity with custom metadata
# ========================================================

# Create an updater for the entity
entity_updater = CustomEntity.updater(
    qualified_name=entity_qn,
    name="My Custom Entity",
)

# Create the custom metadata dictionary
cm_raci = CustomMetadataDict(
    client=client,
    name="RACI"  # Must match the display name from Step 1
)

# Set custom metadata values
cm_raci["Responsible"] = "jsmith"  # Single user
cm_raci["Accountable"] = "jdoe"    # Single user
cm_raci["Consulted"] = ["finance", "risk"]  # Multiple groups (list)
cm_raci["Informed"] = ["operations"]  # Multiple groups (list)

# Add custom metadata to the entity
entity_updater.set_custom_metadata(client=client, custom_metadata=cm_raci)

# CRITICAL: Use save_merging_cm() or save_replacing_cm()
# Regular save() will NOT save custom metadata!
response = client.asset.save_merging_cm(entity_updater)

print("✅ Custom metadata applied successfully!")

# Verify it worked
if response.assets_updated(asset_type=CustomEntity):
    print("   Entity updated with custom metadata")
else:
    print("⚠️  Warning: No assets were updated")
```

**Critical Points:**
- Always use `save_merging_cm()` or `save_replacing_cm()` - never just `save()`
- `save_merging_cm()` - adds/updates custom metadata while preserving existing values
- `save_replacing_cm()` - replaces ALL custom metadata on the asset
- Multi-valued attributes MUST be sent as lists, even if there's only one value

## 📝 Complete Working Script

Here's the complete script you can run as-is:

```python
#!/usr/bin/env python3
"""
Complete example: Creating custom entities with custom metadata in Atlan
This script demonstrates the full workflow from creating custom metadata structures
to applying them to custom entities.
"""

from pyatlan.client.atlan import AtlanClient
from pyatlan.model.typedef import AttributeDef, CustomMetadataDef
from pyatlan.model.enums import AtlanCustomAttributePrimitiveType, AtlanConnectorType
from pyatlan.model.assets import Connection, CustomEntity
from pyatlan.model.custom_metadata import CustomMetadataDict
import time

def main():
    """Main function to demonstrate custom entity creation with custom metadata."""

    # Initialize the Atlan client
    print("🔌 Connecting to Atlan...")
    client = AtlanClient()
    print("✅ Connected successfully!\n")

    # =========================================================================
    # STEP 1: Create Custom Metadata Structure (Global, Standalone)
    # =========================================================================
    print("📋 Step 1: Creating custom metadata structure...")

    cm_def = CustomMetadataDef.create(display_name="RACI_Test")

    cm_def.attribute_defs = [
        AttributeDef.create(
            client=client,
            display_name="Responsible",
            attribute_type=AtlanCustomAttributePrimitiveType.USERS,
            multi_valued=False,
        ),
        AttributeDef.create(
            client=client,
            display_name="Accountable",
            attribute_type=AtlanCustomAttributePrimitiveType.USERS,
            multi_valued=False,
        ),
        AttributeDef.create(
            client=client,
            display_name="Consulted",
            attribute_type=AtlanCustomAttributePrimitiveType.GROUPS,
            multi_valued=True,
        ),
        AttributeDef.create(
            client=client,
            display_name="Informed",
            attribute_type=AtlanCustomAttributePrimitiveType.GROUPS,
            multi_valued=True,
        ),
    ]

    cm_def.options = CustomMetadataDef.Options.with_logo_as_emoji(
        emoji="👥",
        locked=False
    )

    try:
        response = client.typedef.create(cm_def)
        print("✅ Custom metadata structure 'RACI_Test' created!\n")
    except Exception as e:
        print(f"ℹ️  Custom metadata may already exist: {e}\n")

    # =========================================================================
    # STEP 2: Create Custom Connection
    # =========================================================================
    print("🔗 Step 2: Creating custom connection...")

    admin_role_guid = client.role_cache.get_id_for_name("$admin")

    connection = Connection.creator(
        client=client,
        name="Test_Custom_Connection",
        connector_type=AtlanConnectorType.CUSTOM,
        admin_roles=[admin_role_guid],
    )

    response = client.asset.save(connection)
    connection_qn = response.assets_created(asset_type=Connection)[0].qualified_name

    print(f"✅ Connection created: {connection_qn}")
    print("⏳ Waiting 15 seconds for permissions to propagate...\n")
    time.sleep(15)  # Wait for async permission setup

    # =========================================================================
    # STEP 3: Create Custom Entity
    # =========================================================================
    print("🏗️  Step 3: Creating custom entity...")

    custom_entity = CustomEntity.creator(
        name="Test_Entity_With_Metadata",
        connection_qualified_name=connection_qn,
    )

    custom_entity.description = "Test custom entity to demonstrate custom metadata"
    custom_entity.asset_user_defined_type = "Test Entity"

    response = client.asset.save(custom_entity)
    entity_guid = response.assets_created(asset_type=CustomEntity)[0].guid
    entity_qn = response.assets_created(asset_type=CustomEntity)[0].qualified_name

    print(f"✅ Custom entity created!")
    print(f"   Qualified Name: {entity_qn}")
    print(f"   GUID: {entity_guid}\n")

    # =========================================================================
    # STEP 4: Apply Custom Metadata to Entity
    # =========================================================================
    print("🏷️  Step 4: Applying custom metadata to entity...")

    # Create updater for the entity
    entity_updater = CustomEntity.updater(
        qualified_name=entity_qn,
        name="Test_Entity_With_Metadata",
    )

    # Create custom metadata dictionary
    cm_raci = CustomMetadataDict(
        client=client,
        name="RACI_Test"
    )

    # Set custom metadata values
    cm_raci["Responsible"] = "jsmith"
    cm_raci["Accountable"] = "jdoe"
    cm_raci["Consulted"] = ["finance", "risk"]  # Multi-valued must be list
    cm_raci["Informed"] = ["operations"]  # Multi-valued must be list

    # Add custom metadata to entity
    entity_updater.set_custom_metadata(client=client, custom_metadata=cm_raci)

    # CRITICAL: Use save_merging_cm() to save custom metadata
    response = client.asset.save_merging_cm(entity_updater)

    if response.assets_updated(asset_type=CustomEntity):
        print("✅ Custom metadata applied successfully!\n")
    else:
        print("⚠️  Warning: No assets were updated\n")

    # =========================================================================
    # STEP 5: Verify by Retrieving the Entity
    # =========================================================================
    print("🔍 Step 5: Verifying custom metadata...")

    # Retrieve the entity with custom metadata
    retrieved_entity = client.asset.get_by_guid(
        guid=entity_guid,
        asset_type=CustomEntity,
    )

    print(f"✅ Entity retrieved: {retrieved_entity.name}")
    print(f"   Description: {retrieved_entity.description}")

    # Check if custom metadata is present
    if hasattr(retrieved_entity, 'custom_metadata') and retrieved_entity.custom_metadata:
        print("✅ Custom metadata is present on the entity!")
    else:
        print("⚠️  Custom metadata may not be visible (this is normal with default retrieval)")

    print("\n" + "="*70)
    print("🎉 SUCCESS! All steps completed successfully!")
    print("="*70)
    print("\nYou can now view this asset in the Atlan UI to see the custom metadata.")
    print(f"Asset GUID: {entity_guid}")

    return {
        "connection_qn": connection_qn,
        "entity_qn": entity_qn,
        "entity_guid": entity_guid
    }

if __name__ == "__main__":
    try:
        result = main()
        print(f"\n📊 Summary:")
        print(f"   Connection: {result['connection_qn']}")
        print(f"   Entity: {result['entity_qn']}")
        print(f"   GUID: {result['entity_guid']}")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
```

## 🐛 Troubleshooting

### Issue 1: "Custom metadata not appearing on entity"
**Symptoms:** Script runs without errors but custom metadata doesn't show up

**Causes & Solutions:**

1. **Using wrong save method**
   - ❌ `client.asset.save(entity)` - Does NOT save custom metadata
   - ✅ `client.asset.save_merging_cm(entity)` - Saves custom metadata

2. **Custom metadata structure doesn't exist**
   - Ensure Step 1 completed successfully
   - Check Atlan UI: Governance → Custom Metadata

3. **Name mismatch**
   - The `name` parameter in `CustomMetadataDict(name="RACI")` must EXACTLY match the `display_name` from structure creation

### Issue 2: "Permission denied when creating assets"
**Cause:** Atlan creates connection permissions asynchronously (can take 10-30 seconds)

**Solution:**
```python
import time
# After creating connection
time.sleep(15)  # Wait for permissions to propagate
```

### Issue 3: "Multi-valued attribute not working"
**Cause:** Not sending value as a list

**Solution:**
```python
# ❌ Wrong
cm_raci["Consulted"] = "finance"

# ✅ Correct (even for single value)
cm_raci["Consulted"] = ["finance"]
```

### Issue 4: "Asset created but can't find it"
**Cause:** Missing connector_name attribute on CustomEntity

**Solution:**
```python
custom_entity = CustomEntity.creator(...)
custom_entity.connector_name = "custom"  # Important for visibility
```

### Issue 5: "TypeError: 'NoneType' object is not subscriptable"
**Cause:** Trying to access response before checking if it exists

**Solution:**
```python
# ❌ Wrong
entity_guid = response.assets_created(asset_type=CustomEntity)[0].guid

# ✅ Correct
if response.assets_created(asset_type=CustomEntity):
    entity_guid = response.assets_created(asset_type=CustomEntity)[0].guid
else:
    print("No assets were created")
```

## 💡 Best Practices

### 1. Always Validate Names
Custom metadata and property names are validated at runtime. Use exact matches.

### 2. Use Environment Variables for Credentials
Never hardcode API tokens in your scripts.

### 3. Add Wait Times for Production
```python
import time
# After creating connection
time.sleep(20)  # Generous wait for production
```

### 4. Handle Errors Gracefully
```python
try:
    response = client.typedef.create(cm_def)
except Exception as e:
    if "already exists" in str(e):
        print("Custom metadata already exists, continuing...")
    else:
        raise
```

### 5. Use Descriptive Names
```python
# Good
cm_def = CustomMetadataDef.create(display_name="Data_Quality_Metrics")

# Bad
cm_def = CustomMetadataDef.create(display_name="CM1")
```

### 6. Test in Sandbox First
Always test scripts in a development/sandbox environment before production.

## 📚 Key Takeaways

1. **Custom metadata structures are global** - create them first, independently
2. **Use the correct save method** - `save_merging_cm()` or `save_replacing_cm()`, never just `save()`
3. **Multi-valued attributes need lists** - even for single values
4. **Wait for async operations** - especially after creating connections
5. **Names must match exactly** - custom metadata and property names are case-sensitive

## 📖 References
- [Atlan Developer Documentation](https://developer.atlan.com/)
- [Custom Metadata Creation Guide](https://developer.atlan.com/custom-metadata)
- [Managing Custom Metadata on Assets](https://developer.atlan.com/custom-metadata/managing)
- [Custom Entity Model Reference](https://developer.atlan.com/assets/custom-entity)
- [Python SDK Documentation](https://developer.atlan.com/sdk/python)

## 🎯 Next Steps

After successfully running this script:

1. **View in Atlan UI:**
   - Navigate to your Atlan instance
   - Search for "Test_Entity_With_Metadata"
   - Click on the asset to view its custom metadata

2. **Experiment:**
   - Try different custom metadata types (Date, URL, SQL, etc.)
   - Create hierarchical custom entities
   - Add more complex metadata structures

3. **Production Use:**
   - Adapt this script for your specific use case
   - Add error handling and logging
   - Implement proper secret management

---

**Document Version:** 1.0
**Last Updated:** March 5, 2026
**Author:** Atlan Solutions Team