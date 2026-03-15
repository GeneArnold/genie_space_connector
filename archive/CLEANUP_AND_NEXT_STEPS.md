# 🧹 Cleanup and Next Steps

## Files to Clean Up / Archive

### NEW_TENANT_TEST Directory (Keep for reference)
- ✅ **KEEP**: `06_fixed_metadata_demo.py` - THE WORKING SOLUTION
- ✅ **KEEP**: `ATLAN_CUSTOM_METADATA_GUIDE.md` - Critical documentation
- Archive: `01_complete_setup.py` - Old approach
- Archive: `02_create_metadata_only.py` - Old approach
- Archive: `03_update_asset_with_metadata.py` - Uses wrong save method
- Archive: `04_retry_metadata.py` - Failed attempts
- Archive: `05_diagnose_metadata.py` - Diagnostic only

### Main Genie Spaces Directory
- **UPDATE IMMEDIATELY**: `03_sync_genie_spaces_v2.py` - Apply the fix
- Archive: All scripts using direct business_attributes assignment
- Archive: Scripts using regular save() instead of save_merging_cm()

## 🔥 Priority Actions

### 1. Fix Main Sync Script (HIGHEST PRIORITY)
Update `/Users/gene.arnold/WorkSpace/genie_space_connector/03_sync_genie_spaces_v2.py`:

```python
# OLD (BROKEN) CODE - REMOVE THIS:
entity_to_update.business_attributes = {
    metadata_set_name: custom_metadata
}
response = client.asset.save(entity_to_update)

# NEW (WORKING) CODE - REPLACE WITH:
from pyatlan.model.custom_metadata import CustomMetadataDict

# Create updater
entity_updater = CustomEntity.updater(
    qualified_name=entity.qualified_name,
    name=entity.name,
)

# Create metadata dict
cm_dict = CustomMetadataDict(name="Genie Spaces Details")
cm_dict["spaceId"] = space_data.get("spaceId")
cm_dict["warehouseId"] = space_data.get("warehouseId")
# ... add all fields

# Apply and save
entity_updater.set_custom_metadata(custom_metadata=cm_dict)
response = client.asset.save_merging_cm(entity_updater)
```

### 2. Re-sync All Genie Spaces
Once the script is fixed:
1. Run the updated sync script
2. Verify metadata appears for ALL spaces in UI
3. Confirm metadata shows in both sidebar AND overview

### 3. Update Documentation
- Update main README with correct approach
- Add troubleshooting section about save_merging_cm()
- Document the CustomMetadataDict requirement

### 4. Clean Up Test Artifacts
- Archive all test scripts that use wrong approach
- Keep only working examples
- Remove duplicate metadata definitions

## ✅ Success Criteria

The project is complete when:
1. All Genie Spaces show custom metadata in Atlan UI
2. Metadata appears in both sidebar and overview
3. All fields are properly typed and editable
4. Documentation reflects correct approach
5. No legacy code using wrong save methods remains

## 📚 Reference Implementation

The working implementation is in:
- `/Users/gene.arnold/WorkSpace/genie_space_connector/NEW_TENANT_TEST/06_fixed_metadata_demo.py`

This should be the template for all future CustomEntity metadata operations.

## 🎯 Final Goal

Transform the Genie Spaces connector from broken (metadata not showing) to fully functional with all metadata properly displayed in the Atlan UI using the correct PyAtlan SDK methods.