# 🚨 CRITICAL: Custom Metadata Restrictions

## ⚠️ THE PROBLEM

**Without restrictions, custom metadata will appear on EVERY asset in your entire Atlan instance!**

This means:
- 184+ connections will show irrelevant Genie Space fields
- 128+ asset types (Tables, Dashboards, Columns) will have these fields
- Users will see confusing, irrelevant metadata everywhere
- The UI becomes cluttered and unusable

## ✅ THE SOLUTION: Always Restrict Metadata

### WRONG - No Restrictions (Applies Everywhere!)
```python
# ❌ DON'T DO THIS - Applies to EVERYTHING!
AttributeDef.create(
    display_name="Space_ID",
    attribute_type=AtlanCustomAttributePrimitiveType.STRING,
    multi_valued=False,
    # NO OPTIONS = GLOBAL SPAM!
)
```

### CORRECT - With Restrictions
```python
# ✅ DO THIS - Restricted to specific connection and asset type
AttributeDef.create(
    display_name="Space_ID",
    attribute_type=AtlanCustomAttributePrimitiveType.STRING,
    multi_valued=False,
    options={
        "applicableConnections": '["default/databricks-genie-spaces/123456"]',
        "applicableAssetTypes": '["CustomEntity"]',
        "customMetadataVersion": "v2",
        "allowSearch": False,
        "allowFiltering": True,
        "showInOverview": True
    }
)
```

## 📋 Restriction Options Explained

| Option | Purpose | Example |
|--------|---------|---------|
| `applicableConnections` | Limits to specific connections | `'["default/my-connection/123"]'` |
| `applicableAssetTypes` | Limits to specific asset types | `'["CustomEntity", "Table"]'` |
| `customMetadataVersion` | API version | `"v2"` |
| `allowSearch` | Searchable in global search | `False` |
| `allowFiltering` | Can filter by this field | `True` |
| `showInOverview` | Shows in Overview panel | `True` |

## 🎯 For Genie Spaces Specifically

```python
def create_genie_metadata_structure(connection_qn):
    """Create properly restricted metadata for Genie Spaces."""

    cm_def = CustomMetadataDef.create(display_name="Genie_Space_Details")

    # Common options for ALL fields
    common_options = {
        "applicableConnections": f'["{connection_qn}"]',  # ONLY this connection
        "applicableAssetTypes": '["CustomEntity"]',       # ONLY CustomEntity
        "customMetadataVersion": "v2",
        "allowSearch": False,
        "allowFiltering": True,
        "showInOverview": True
    }

    cm_def.attribute_defs = [
        AttributeDef.create(
            display_name="Space_ID",
            attribute_type=AtlanCustomAttributePrimitiveType.STRING,
            multi_valued=False,
            options=common_options  # Apply restrictions
        ),
        AttributeDef.create(
            display_name="Warehouse_ID",
            attribute_type=AtlanCustomAttributePrimitiveType.STRING,
            multi_valued=False,
            options=common_options  # Apply restrictions
        ),
        # ... more fields with same restrictions
    ]

    return cm_def
```

## 🔍 How to Find Connection Qualified Name

```python
# Option 1: From existing connection
connection = client.asset.get_by_guid(connection_guid, asset_type=Connection)
connection_qn = connection.qualified_name

# Option 2: Search for connection
from pyatlan.model.fluent_search import FluentSearch
results = FluentSearch().where(
    Connection.NAME.eq("Databricks Genie Spaces")
).execute(client=client)
if results:
    connection_qn = results.current_page()[0].qualified_name
```

## ⚠️ Multiple Connections

If you have multiple Databricks workspaces:

```python
# Support multiple connections
connection_qns = [
    "default/databricks-genie-spaces-prod/123",
    "default/databricks-genie-spaces-dev/456",
    "default/databricks-genie-spaces-staging/789"
]

options = {
    "applicableConnections": json.dumps(connection_qns),  # Multiple!
    "applicableAssetTypes": '["CustomEntity"]',
    # ... other options
}
```

## 🚫 What NOT to Do

1. **Never omit restrictions** - Always specify at least `applicableAssetTypes`
2. **Never use `["Asset"]`** - Too broad, includes everything
3. **Never forget to escape JSON** - Use proper JSON strings in options

## ✅ Checklist Before Creating Metadata

- [ ] Specified `applicableConnections` with exact connection QN?
- [ ] Specified `applicableAssetTypes` with only needed types?
- [ ] Added `customMetadataVersion: "v2"`?
- [ ] Considered search/filter/overview settings?
- [ ] Tested on ONE connection first?

## 🔧 Fixing Over-Broad Metadata

If you accidentally created unrestricted metadata:

1. **Cannot modify restrictions after creation** - Must delete and recreate
2. **Use Atlan UI**: Governance → Custom Metadata → Delete
3. **Recreate with proper restrictions**

## 📝 Golden Rule

**"If you can see the metadata on an unrelated asset, your restrictions are wrong!"**

Always verify by checking a random Table or Dashboard - if you see Genie Space fields there, you forgot restrictions!