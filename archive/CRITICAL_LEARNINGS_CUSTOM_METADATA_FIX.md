# 🚨 CRITICAL LEARNINGS: CustomEntity Custom Metadata Fix
**Date**: March 5, 2025
**SOLVED**: CustomEntity metadata not displaying in Atlan UI

## 🎯 THE PROBLEM
CustomEntity assets in Atlan were not displaying custom metadata in the UI, despite:
- Metadata being successfully created
- API calls returning success
- Metadata visible in backend (business_attributes)
- Everything appearing to work except UI display

## ❌ WHAT DIDN'T WORK (And Why)

### Failed Attempt 1: Direct business_attributes assignment
```python
# WRONG - This does NOT work!
entity.business_attributes = {
    "metadata_set_name": {
        "field1": "value1",
        "field2": "value2"
    }
}
response = client.asset.save(entity)  # ❌ Metadata won't show in UI
```
**Why it failed**: Regular save() doesn't process custom metadata properly

### Failed Attempt 2: Using update with business_attributes
```python
# WRONG - This also doesn't work!
entity_to_update = CustomEntity()
entity_to_update.guid = asset_guid
entity_to_update.business_attributes = {
    "hashed_metadata_name": metadata_values
}
response = client.asset.save(entity_to_update)  # ❌ Still won't show
```
**Why it failed**: Same issue - save() doesn't handle custom metadata

### Failed Attempt 3: Raw API calls
```python
# WRONG - Even raw API doesn't work with wrong structure
payload = {
    "entities": [{
        "businessAttributes": {
            "metadata_set": {"field": "value"}
        }
    }]
}
# API returns success but metadata doesn't display in UI
```
**Why it failed**: Missing the proper metadata handling on backend

## ✅ THE SOLUTION THAT WORKS

### Critical Discovery
The Atlan documentation revealed the CORRECT approach:
1. Custom metadata must be created GLOBALLY first (independent of any assets)
2. **MUST RESTRICT to specific connections/asset types** (or it applies EVERYWHERE!)
3. Must use `CustomMetadataDict` class
4. Must use `set_custom_metadata()` method
5. Must use `save_merging_cm()` or `save_replacing_cm()` - NEVER regular `save()`

### ⚠️ CRITICAL: Always Restrict Custom Metadata Scope

**WARNING**: Without restrictions, custom metadata will apply to EVERY connection and EVERY asset type in your entire Atlan instance!

### Working Code
```python
from pyatlan.model.custom_metadata import CustomMetadataDict
from pyatlan.model.assets import CustomEntity

# Step 1: Create/Update the entity using updater
entity_updater = CustomEntity.updater(
    qualified_name=entity_qn,
    name=entity_name,
)

# Step 2: Create CustomMetadataDict instance
cm_dict = CustomMetadataDict(
    name="Your_Metadata_Set_Display_Name"  # Must match EXACTLY
)

# Step 3: Set field values
cm_dict["Field_1"] = "value1"
cm_dict["Field_2"] = 123
cm_dict["Field_3"] = True
# Note: Multi-valued fields MUST be lists even for single values

# Step 4: Attach metadata to entity
entity_updater.set_custom_metadata(custom_metadata=cm_dict)

# Step 5: CRITICAL - Use save_merging_cm() NOT save()
response = client.asset.save_merging_cm(entity_updater)  # ✅ THIS WORKS!
```

## 🔑 KEY DIFFERENCES

| Aspect | Wrong Way | Right Way |
|--------|-----------|-----------|
| Metadata Creation | Bound to connection/asset | Global, standalone |
| Class Used | Direct dict assignment | `CustomMetadataDict` |
| Method | Direct attribute setting | `set_custom_metadata()` |
| Save Function | `save()` | `save_merging_cm()` or `save_replacing_cm()` |
| Field Names | Use hashed names | Use display names |

## 📝 COMPLETE WORKING EXAMPLE

```python
#!/usr/bin/env python3
from pyatlan.client.atlan import AtlanClient
from pyatlan.model.typedef import AttributeDef, CustomMetadataDef
from pyatlan.model.enums import AtlanCustomAttributePrimitiveType
from pyatlan.model.assets import CustomEntity
from pyatlan.model.custom_metadata import CustomMetadataDict

client = AtlanClient()

# 1. CREATE GLOBAL METADATA STRUCTURE WITH RESTRICTIONS (one time)
# ⚠️ CRITICAL: Always specify applicableConnections and applicableAssetTypes!
cm_def = CustomMetadataDef.create(display_name="Genie_Space_Metadata")
cm_def.attribute_defs = [
    AttributeDef.create(
        display_name="Space_ID",
        attribute_type=AtlanCustomAttributePrimitiveType.STRING,
        multi_valued=False,
        options={
            "applicableConnections": '["default/databricks-genie-spaces/123456"]',  # RESTRICT!
            "applicableAssetTypes": '["CustomEntity"]',  # RESTRICT!
            "customMetadataVersion": "v2"
        }
    ),
    AttributeDef.create(
        display_name="Tables_Count",
        attribute_type=AtlanCustomAttributePrimitiveType.INTEGER,
        multi_valued=False,
        options={
            "applicableConnections": '["default/databricks-genie-spaces/123456"]',  # RESTRICT!
            "applicableAssetTypes": '["CustomEntity"]',  # RESTRICT!
            "customMetadataVersion": "v2"
        }
    ),
]
client.typedef.create(cm_def)

# 2. CREATE/UPDATE ENTITY WITH METADATA
# Assuming entity already exists
entity_updater = CustomEntity.updater(
    qualified_name="your/entity/qualified/name",
    name="Your Entity Name",
)

# Create metadata dictionary
cm_dict = CustomMetadataDict(name="Genie_Space_Metadata")
cm_dict["Space_ID"] = "space_123"
cm_dict["Tables_Count"] = 42

# Attach and save
entity_updater.set_custom_metadata(custom_metadata=cm_dict)
response = client.asset.save_merging_cm(entity_updater)  # ✅ CRITICAL!
```

## 🎉 RESULTS
With this approach:
- ✅ Metadata shows in the UI sidebar
- ✅ Metadata shows in the Overview panel
- ✅ Fields are properly typed (string, int, boolean, etc.)
- ✅ Values are editable in UI
- ✅ Works with CustomEntity assets

## ⚠️ IMPORTANT NOTES

### Save Methods
- `save_merging_cm()` - Adds/updates metadata while preserving existing
- `save_replacing_cm()` - Replaces ALL metadata on the asset
- `save()` - NEVER use for custom metadata (it won't work!)

### Multi-valued Fields
```python
# Even single values must be in a list for multi-valued fields
cm_dict["Groups"] = ["group1"]  # Not "group1"
```

### Name Matching
The name in `CustomMetadataDict(name="...")` must EXACTLY match the display_name used when creating the metadata structure.

## 🔧 FIXES NEEDED IN MAIN PROJECT

1. **Update all sync scripts** to use `CustomMetadataDict` and `save_merging_cm()`
2. **Remove all direct business_attributes assignments**
3. **Create metadata globally** before creating any assets
4. **Update documentation** to reflect correct approach

## 🚀 NEXT STEPS

1. Apply this fix to the main Genie Spaces connector
2. Test in partner-sandbox environment
3. Update all existing assets with proper metadata
4. Clean up old test files and failed attempts
5. Document in main README

## 💡 LESSON LEARNED

The PyAtlan SDK has specific methods for handling custom metadata that MUST be used. Direct attribute assignment or regular save() will appear to work but metadata won't display in the UI. Always use:
- `CustomMetadataDict` class
- `set_custom_metadata()` method
- `save_merging_cm()` or `save_replacing_cm()`

This was the missing piece that made everything work!