# Custom Metadata Fix Solution

## Issue Identified

The custom metadata "Genie Spaces Details" is not showing for most fields because of a **connection mismatch**:

### Root Cause
- **Assets exist under**: `default/genie-spaces/1772227846` (OLD connection)
- **Metadata fields bound to**: `default/databricks-genie-spaces/1772737488371` (NEW connection)
- **Exception**: The "tables" field is still bound to the OLD connection, which is why it works!

### Evidence
From our investigation:
1. Asset "FinServ Compliance Demo" is under `default/genie-spaces/1772227846`
2. Only the "tables" field shows because it's bound to the same connection
3. All other fields (spaceId, warehouseId, category, etc.) are bound to the new connection

## Solutions

### Solution 1: Update Metadata Fields in UI (Quickest)

1. Go to Atlan UI → **Governance** → **Custom Metadata**
2. Click on **"Genie Spaces Details"**
3. For each field EXCEPT "tables":
   - Click **Edit** on the field
   - Under **"Applicable Connections"**:
     - Remove: `default/databricks-genie-spaces/1772737488371`
     - Add: `default/genie-spaces/1772227846`
   - Click **Save**
4. Refresh the asset pages - all metadata should now appear!

**Pros**: Quick fix, no code needed
**Cons**: New assets under new connection won't show metadata

### Solution 2: Migrate Assets to New Connection

Run the migration script:
```bash
python 09_migrate_assets_to_new_connection.py
```

This will:
1. Find all assets under the old connection
2. Create copies under the new connection
3. Preserve all metadata
4. Delete the old assets

**Pros**: Clean solution, everything uses new connection
**Cons**: Requires running migration script

### Solution 3: Update Metadata to Support Both Connections

In Atlan UI, update each metadata field to support BOTH connections:
1. Go to each field in "Genie Spaces Details"
2. Add BOTH connections:
   - `default/genie-spaces/1772227846` (for existing assets)
   - `default/databricks-genie-spaces/1772737488371` (for new assets)

**Pros**: Works for both old and new assets
**Cons**: Maintains two connections

## Verification

After applying any solution:
1. Go to any Genie Space asset
2. Check that it shows "Genie Space" (not "Custom")
3. Check the "Genie Spaces Details" tab
4. Verify all fields are visible:
   - spaceId
   - warehouseId
   - category
   - tableCount
   - tables
   - hasInstructions
   - createdBy
   - totalQueries
   - uniqueUsers
   - lastAccessed
   - avgResponseTime

## Why This Happened

This issue occurred because:
1. Initially created assets under `genie-spaces` connection
2. Later created new `databricks-genie-spaces` connection
3. When updating metadata fields, they got re-bound to the new connection
4. The "tables" field wasn't updated, so it stayed with the old connection
5. Result: Metadata fields and assets are on different connections

## Prevention

To prevent this in the future:
- Always verify connection QN consistency
- When changing connections, migrate all assets
- Update metadata field bindings when changing connections
- Use the migration script when switching connections

## Files Created

- `07_debug_metadata_binding.py` - Investigates metadata configuration
- `08_check_bound_asset.py` - Checks specific asset details
- `09_migrate_assets_to_new_connection.py` - Migrates assets between connections
- `06_fix_asset_types.py` - Fixes asset sub_type field

## Next Steps

1. Choose one of the three solutions above
2. Apply the fix
3. Verify metadata is showing correctly
4. For future syncs, ensure consistent connection usage