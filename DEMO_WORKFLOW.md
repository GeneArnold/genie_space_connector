# Databricks Genie Spaces to Atlan - Demo Workflow

## Quick Start

### Automated Demo
```bash
./RUN_DEMO.sh
```
This will prompt you to choose between two workflow options.

### Manual Execution

## Option 1: Two-Step Process (Separate Extraction & Sync)

This approach separates extraction from sync, useful when you want to:
- Review the extracted data before syncing
- Run extraction once and sync multiple times
- Debug issues separately

```bash
# Step 1: Extract from Databricks to JSON
python 00_extract_genie_spaces.py

# Step 2: Create Atlan connection (one-time setup)
python 01_create_genie_connection.py

# Step 3: Setup custom metadata (one-time setup)
python 02_setup_genie_metadata.py

# Step 4: Sync from JSON to Atlan
python 03_sync_genie_spaces.py

# Step 5: Create lineage (optional)
python 04_create_lineage_wide_world.py
```

**Output Files:**
- `genie_spaces_detailed_analysis.json` - Complete extracted data
- `genie_spaces_atlan_preview.json` - Formatted for Atlan
- `connection_info.txt` - Connection details

## Option 2: Streamlined Process (Combined Extraction & Sync)

This approach combines extraction and sync into one step, useful for:
- Production deployments
- Automated workflows
- Simpler operation

```bash
# Step 1: Create Atlan connection (one-time setup)
python 01_create_genie_connection.py

# Step 2: Setup custom metadata (one-time setup)
python 02_setup_genie_metadata.py

# Step 3: Extract from Databricks AND sync to Atlan (combined)
python 03_extract_and_sync_genie_spaces.py

# Step 4: Create lineage (optional)
python 04_create_lineage_wide_world.py
```

**Output Files:**
- `genie_spaces_detailed_analysis.json` - Complete extracted data (for reference)
- `connection_info.txt` - Connection details

## File Descriptions

| Script | Purpose | When to Run |
|--------|---------|-------------|
| `00_extract_genie_spaces.py` | Extracts all Genie Spaces from Databricks to JSON | Every sync (Option 1 only) |
| `01_create_genie_connection.py` | Creates custom connector and connection in Atlan | Once per Atlan instance |
| `02_setup_genie_metadata.py` | Creates custom metadata attributes | Once per Atlan instance |
| `03_sync_genie_spaces.py` | Syncs from JSON file to Atlan | Every sync (Option 1 only) |
| `03_extract_and_sync_genie_spaces.py` | Combined extraction and sync | Every sync (Option 2 only) |
| `04_create_lineage_wide_world.py` | Creates lineage relationships | As needed |

## What Gets Created in Atlan

1. **Custom Connector Type**: "Databricks Genie Spaces"
2. **Connection**: Workspace connection for Genie Spaces
3. **Custom Entities**: One per Genie Space with:
   - Space details (ID, warehouse, title)
   - Custom metadata (tables, questions, instructions)
   - README documentation
   - Databricks URL link
4. **Lineage**: Relationships between Genie Spaces and data assets

## Required Environment Variables

Create a `.env` file with:
```env
# Databricks Configuration
DATABRICKS_TOKEN=your_personal_access_token
DATABRICKS_HOST=https://your-workspace.cloud.databricks.com

# Atlan Configuration
ATLAN_BASE_URL=https://your-instance.atlan.com
ATLAN_API_KEY=your_api_key
```

## Demo Features

The demo will showcase:
- ✅ Automatic extraction of all Genie Spaces
- ✅ Complete metadata capture (tables, columns, questions, instructions)
- ✅ Custom entity creation in Atlan
- ✅ Rich README documentation generation
- ✅ Custom metadata population
- ✅ Lineage relationship creation

## Troubleshooting

### If Databricks token is missing
The scripts will use demo data automatically

### If connection already exists
Scripts will reuse the existing connection

### If custom metadata already exists
Scripts will use the existing metadata configuration

### To reset and start fresh
```bash
# Remove connection info
rm connection_info.txt

# Remove extracted data
rm genie_spaces_*.json

# Then run the workflow again
```

## My Recommendation

**For demos**: Use Option 2 (Streamlined) - simpler and cleaner
**For production**: Use Option 1 (Two-step) - more control and debugging capability

---

Last Updated: March 2025
Author: Gene Arnold