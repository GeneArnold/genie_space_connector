# CSV Import Instructions for Genie Spaces

## Files Created
1. `connection.csv` - The Databricks Genie Spaces connection
2. `genie_spaces_assets.csv` - All Genie Space assets with metadata
3. `genie_glossary.csv` - Optional glossary terms

## How to Import

### Method 1: Asset Import UI
1. Go to Atlan UI → **Discovery** → **Asset Import**
2. Click **"New Import"**
3. Upload the CSV files in this order:
   - First: `connection.csv`
   - Then: `genie_spaces_assets.csv`
4. Review the preview
5. Click **Import**

### Method 2: Bulk Import
1. Combine all CSVs into a ZIP file
2. Go to **Asset Import**
3. Upload the ZIP file
4. Review and import

## Important Notes

- The `subType` field is set to "Genie Space" so assets display correctly
- Custom metadata fields use the format: `customMetadata.{SetName}.{FieldName}`
- The connection must exist before importing assets
- READMEs are included in Markdown format
- HTML is supported in the tables field

## Advantages of CSV Import

1. **Bypasses API limitations** with CustomEntity metadata
2. **Bulk operations** are faster
3. **Easy to modify** - just edit the CSV
4. **Version control** - track changes in Git
5. **Shareable** - send CSVs to other teams

## Troubleshooting

If metadata doesn't show:
1. Check that "Genie Spaces Details" metadata exists in Governance
2. Ensure field names match exactly (case-sensitive)
3. Verify the connection QN matches

## Re-importing

To update existing assets:
1. Use the same `qualifiedName` values
2. Atlan will update instead of creating duplicates
3. Only include changed fields to speed up import
