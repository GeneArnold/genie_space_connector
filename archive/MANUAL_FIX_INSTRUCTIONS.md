# URGENT: Manual Fix Required for Metadata Fields

## The Problem (Confirmed from Screenshot)
- Only "tables" field shows in the Genie Spaces Details sidebar
- All other fields are pointing to the WRONG connection
- Your assets are under: `default/genie-spaces/1772227846`
- Most fields point to: `default/databricks-genie-spaces/1772737488371`

## Quick Manual Fix (5 minutes)

### Go to: Atlan UI → Governance → Custom Metadata → "Genie Spaces Details"

### For EACH of these fields:
- spaceId
- warehouseId
- tableCount
- hasInstructions
- category
- createdBy
- totalQueries
- uniqueUsers
- lastAccessed
- avgResponseTime

### Do this:
1. Click **Edit** on the field
2. Under **"Applicable Connections"**:
   - Click the X to remove `default/databricks-genie-spaces/1772737488371`
   - Click "Add connection"
   - Search for and select: `genie-spaces` or `Test Genie Connection`
   - This should add: `default/genie-spaces/1772227846`
3. Under **"Applicable Asset Types"**:
   - Should show: `Genie Space`
   - If not, add it
4. Click **Save**

### Skip the "tables" field - it's already correct!

## After Fixing All Fields:

1. Hard refresh the browser (Ctrl+F5 or Cmd+Shift+R)
2. Go back to any Genie Space asset
3. All fields should now appear in the right sidebar!

## Why This Will Work:

- The "tables" field WORKS because it points to the OLD connection
- Once all fields point to the OLD connection, they'll ALL work
- The metadata IS saved (we verified via API)
- It's just a connection mismatch preventing display

## Alternative: Update Both MetaTest Fields Too

If you created "MetaTest" metadata, update those fields the same way:
- Remove any existing connections
- Add: `default/genie-spaces/1772227846`
- Save

Then MetaTest should also appear on your assets.