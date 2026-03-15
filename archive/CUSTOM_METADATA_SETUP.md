# Custom Metadata Setup Guide for Genie Spaces

## Quick Start Workflow

### Step 1: Create Custom Metadata Fields in Atlan UI

1. Log into your Atlan instance
2. Navigate to: **Admin → Metadata → Custom Metadata**
3. Create a new Custom Metadata set called: `GenieSpaceMetadata`
4. Add these 10 fields with EXACT names:

| Field Name | Type | Description |
|------------|------|-------------|
| `spaceId` | Text | Unique Genie Space identifier |
| `warehouseId` | Text | Databricks warehouse ID |
| `category` | Text | Space category (free text) |
| `tableCount` | Number | Number of tables in space |
| `hasInstructions` | Boolean | Has AI instructions |
| `createdBy` | Text | Creator email |
| `totalQueries` | Number | Total queries executed |
| `uniqueUsers` | Number | Count of unique users |
| `lastAccessed` | Date | Last access timestamp |
| `avgResponseTime` | Number | Average query response time (ms) |

**IMPORTANT**: Use these exact field names - they're case-sensitive!

### Step 2: Fetch the Hashed Field Names

After creating the fields in Atlan UI:

```bash
python 05_fetch_metadata_hashes.py
```

This will:
- Connect to Atlan
- Find your `GenieSpaceMetadata` set
- Extract the hashed attribute names
- Save to `metadata_field_mapping.json`

### Step 3: Run the Enhanced Sync

```bash
python 03_sync_genie_spaces_v2.py
```

This enhanced version will:
- Read the field mapping
- Set custom metadata on each Genie Space
- Generate rich README documentation
- Put ONLY the description in the description field

## File Overview

### Scripts

1. **`05_fetch_metadata_hashes.py`**
   - Fetches hashed attribute names from Atlan
   - Creates `metadata_field_mapping.json`
   - Run AFTER creating fields in UI

2. **`03_sync_genie_spaces_v2.py`**
   - Enhanced sync script with custom metadata
   - Reads `metadata_field_mapping.json`
   - Sets custom metadata using hashed names
   - Generates README documentation

### Data Files

1. **`metadata_field_mapping.json`**
   - Maps field names to hashed IDs
   - Created by script 05
   - Used by script 03_v2

2. **`metadata_field_mapping_sample.json`**
   - Sample showing expected structure
   - Contains fake hashes for reference
   - Replace with real file from script 05

3. **`genie_spaces_full_mock_data.json`**
   - Complete mock data with all fields
   - Used for testing
   - Replace with real Databricks API calls

## What Gets Set Where

### In Custom Metadata (Searchable/Filterable)
- Space ID, Warehouse ID
- Category, Table Count
- Created By, Has Instructions
- Usage metrics (queries, users, response time)
- Last accessed date

### In README (Rich Documentation)
- Full descriptions
- Detailed table information
- AI instructions and sample questions
- Permissions matrix
- Usage analytics with formatting
- Quick action links

### In Standard Fields
- `name`: Space title
- `user_description`: Just the space description
- `qualified_name`: Includes space_id

## Troubleshooting

### "Custom metadata set not found"
- Make sure you created it in Atlan UI first
- Check the name matches exactly (`GenieSpaceMetadata`)

### "Field not found in mapping"
- Verify field names match exactly (case-sensitive)
- Re-run `05_fetch_metadata_hashes.py`

### "Custom metadata not showing in UI"
- Check that `metadata_field_mapping.json` exists
- Verify the hashed names are correct
- Ensure values are properly formatted (strings, not objects)

## Complete Workflow Summary

```bash
# One-time setup
python 01_register_databricks_genie_connector.py  # Register connector type
python 02_create_wide_world_connection.py         # Create connection

# After creating fields in Atlan UI
python 05_fetch_metadata_hashes.py                # Get hashed field names

# Regular sync (can be scheduled)
python 03_sync_genie_spaces_v2.py                 # Sync with custom metadata

# Optional: Set custom icon
python 04_set_genie_spaces_icon.py                # Set sparkles icon
```

## Next Steps

1. Create the custom metadata fields in Atlan UI
2. Run script 05 to get the hashes
3. Test the enhanced sync
4. Schedule regular syncs
5. Replace mock data with real Databricks API calls