# Databricks Genie Spaces to Atlan Connector

A Python connector that extracts Databricks Genie Spaces metadata and syncs it to Atlan as CustomEntity assets.

## Getting Started (From GitHub)

### 1. Clone the Repository
```bash
git clone https://github.com/GeneArnold/genie_space_connector.git
cd genie_space_connector
```

### 2. Set Up Python Environment
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 3. Configure Environment Variables
Create a `.env` file in the project root:
```env
DATABRICKS_TOKEN=your_token
DATABRICKS_HOST=https://your-workspace.cloud.databricks.com
ATLAN_BASE_URL=https://your-instance.atlan.com
ATLAN_API_KEY=your_api_key
```

### 4. Run the Demo

#### Option A: Automated Demo (Recommended)
```bash
./RUN_DEMO.sh
```
This interactive script will guide you through the complete workflow.

#### Option B: Manual Execution
```bash
# Extract from Databricks and sync to Atlan
python 01_create_genie_connection.py      # One-time setup
python 02_setup_genie_metadata.py          # One-time setup
python 03_extract_and_sync_genie_spaces.py # Extract and sync
python 04_create_lineage_wide_world.py     # Create lineage (optional)
```

See `DEMO_WORKFLOW.md` for detailed workflow options.

## What It Extracts

- **Genie Space Details**: ID, title, warehouse, descriptions
- **Table Structures**: Full table list with column configurations
- **Column Metadata**: Names, types, format assistance flags
- **Business Context**: Instructions, sample questions
- **Technical Details**: SQL components, joins, filters

## Project Structure

```
genie_space_connector/
├── archive/
│   ├── explore_genie_spaces_detailed.py  # Main extraction script
│   ├── fetch_databricks_spaces.py        # Basic extraction
│   └── sync_genie_spaces_production.py   # Production sync
├── from_glean/
│   ├── 01_create_genie_connection.py     # Atlan connection setup
│   ├── 02_setup_genie_metadata.py        # Metadata configuration
│   └── 03_sync_genie_spaces.py           # Sync to Atlan
├── .env                                   # Credentials (create this)
├── requirements.txt                       # Python dependencies
└── PROJECT_STATUS.md                      # Detailed status report
```

## Key Features

✅ **Complete Metadata Extraction** - Gets ALL Genie Space details, not just basic info
✅ **Production Tested** - Successfully extracted from real Databricks instances
✅ **Atlan Integration** - Creates CustomEntity assets with custom metadata
✅ **JSON Export** - Saves everything to JSON for analysis or integration

## Documentation

- See `PROJECT_STATUS.md` for detailed project status
- See `CODE_INVENTORY.md` for complete list of all 98 Python scripts
- See `archive/GENIE_SPACES_CONNECTOR_GUIDE.md` for complete technical guide

## Last Tested

- **Date**: March 2025
- **Result**: Successfully extracted 6 Genie Spaces with complete metadata
- **Files Generated**: ~50KB detailed analysis, ~35KB Atlan preview

## Author

Gene Arnold with assistance from Claude