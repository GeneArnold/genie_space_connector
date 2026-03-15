# New Tenant Test Instructions

## Purpose
Test if CustomEntity metadata display issues are tenant-specific or platform-wide.

## Prerequisites
1. Access to a different Atlan tenant (sandbox, dev, or another instance)
2. API key with admin permissions in that tenant
3. About 5 minutes to run the test

## Setup Steps

### 1. Configure Environment
```bash
cd NEW_TENANT_TEST/
cp .env.template .env
# Edit .env with your new tenant details:
# - ATLAN_BASE_URL=https://your-new-tenant.atlan.com
# - ATLAN_API_KEY=your-api-key
```

### 2. Run Complete Setup
```bash
python 01_complete_setup.py
```

This will:
- Create custom connector type: `databricks-genie-spaces-test`
- Create connection: "Test Genie Spaces" with sparkle icon
- Create custom metadata set: "Test Genie Metadata" with 3 fields
- Create test asset with metadata values
- Save configuration to `new_tenant_test_results.json`

### 3. Verify in UI
Open the URL shown at the end of the script.

Check if:
- [ ] Asset shows as "Genie Space" (not "Custom")
- [ ] "Test Genie Metadata" tab appears in right sidebar
- [ ] Metadata fields show with values:
  - testField1 = "Test Value 123"
  - testField2 = 42
  - testField3 = true

### 4. Run Verification Script
```bash
python 02_verify_metadata.py
```

This confirms metadata exists in backend.

## Results Interpretation

### Scenario 1: Metadata SHOWS in new tenant
- **Conclusion**: Original tenant has an issue
- **Possible causes**:
  - Tenant configuration problem
  - Corrupted metadata definitions
  - Permission issues
  - Cache problems
- **Solution**: Contact Atlan support about original tenant

### Scenario 2: Metadata DOESN'T show in new tenant
- **Conclusion**: Platform-wide CustomEntity limitation
- **This means**: CustomEntity doesn't properly support custom metadata UI display
- **Solutions**:
  - Use different asset type (DataProduct, Dataset)
  - Contact Atlan support about CustomEntity bug
  - Use CSV import as workaround

## What This Test Creates

1. **Connector Type**: `databricks-genie-spaces-test`
2. **Connection**: "Test Genie Spaces" with sparkle icon
3. **Metadata Set**: "Test Genie Metadata"
   - testField1 (string)
   - testField2 (integer)
   - testField3 (boolean)
4. **Test Asset**: "Test Genie Space" with all metadata populated

## Clean Up (Optional)

After testing, you can delete:
1. The test asset
2. The connection
3. The custom metadata set (in Governance → Custom Metadata)

## Files Created

- `new_tenant_test_results.json` - Configuration and GUIDs of created items
- `.env` - Your tenant credentials (not committed to git)