# Databricks Genie Spaces to Atlan Connector - Project Status

## Executive Summary
**Status**: ✅ **WORKING** - Successfully extracts ALL Genie Spaces data from Databricks and syncs to Atlan
**Last Tested**: March 2025
**Environment**: Production Databricks instance connected to Atlan

## What This Project Does
This connector syncs Databricks Genie Spaces (AI-powered analytics workspaces) into Atlan as CustomEntity assets, enabling organizations to catalog and govern their Genie Spaces alongside other data assets.

## Where Is All The Code?

**Total: 98 Python Scripts** organized in two directories:
- **`archive/` folder**: 89 Python files (historical development + working scripts)
- **`from_glean/` folder**: 9 Python files (latest production implementation)

See `CODE_INVENTORY.md` for complete list and descriptions of all scripts.

## Current Working Components

### ✅ **1. Databricks Integration (FULLY WORKING)**
- **File**: `archive/explore_genie_spaces_detailed.py`
- **Status**: Successfully extracts ALL metadata from Databricks
- **Features**:
  - Authenticates with Databricks using Personal Access Token
  - Fetches all Genie Spaces via `/api/2.0/genie/spaces` endpoint
  - Downloads COMPLETE metadata using `?include_serialized_space=true` parameter
  - Extracts:
    - Table structures with full column configurations
    - Column-level metadata (format assistance, entity matching)
    - Business instructions (text_instructions)
    - Sample questions for natural language queries
    - SQL components (filters, measures, dimensions)
    - Join specifications
- **Output**:
  - `genie_spaces_detailed_analysis.json` - Complete raw data
  - `genie_spaces_atlan_preview.json` - Formatted for Atlan

**Last Run Results**: Found 6 Genie Spaces with complete metadata extraction

### ✅ **2. Atlan Sync Implementation (WORKING)**
- **Latest Version**: `from_glean/03_sync_genie_spaces.py`
- **Features**:
  - Creates CustomEntity assets in Atlan
  - Applies custom metadata fields
  - Generates rich README documentation
  - Handles both creation and updates
- **Dependencies**:
  - Requires connection setup (`01_create_genie_connection.py`)
  - Requires metadata setup (`02_setup_genie_metadata.py`)

### ✅ **3. Three-Script Workflow (PRODUCTION READY)**
Located in `from_glean/` directory:

1. **`01_create_genie_connection.py`** - Creates custom connector and connection
2. **`02_setup_genie_metadata.py`** - Sets up custom metadata fields
3. **`03_sync_genie_spaces.py`** - Syncs Genie Spaces to Atlan

## Quick Start for Your Co-Worker

### 1. Environment Setup
```bash
# Clone the repository
cd genie_space_connector

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Credentials
Create `.env` file:
```env
# Databricks
DATABRICKS_TOKEN=your_personal_access_token
DATABRICKS_HOST=https://your-workspace.cloud.databricks.com

# Atlan
ATLAN_BASE_URL=https://your-instance.atlan.com
ATLAN_API_KEY=your_api_key
```

### 3. Extract Genie Spaces Data
```bash
# Run the comprehensive extraction
python archive/explore_genie_spaces_detailed.py

# This creates:
# - genie_spaces_detailed_analysis.json (all data)
# - genie_spaces_atlan_preview.json (Atlan format)
```

### 4. Sync to Atlan (Optional)
```bash
cd from_glean/

# Step 1: Create connection (one-time)
python 01_create_genie_connection.py

# Step 2: Setup metadata (one-time)
python 02_setup_genie_metadata.py

# Step 3: Sync spaces
python 03_sync_genie_spaces.py
```

## Key Files to Review

### Core Implementation
- `archive/explore_genie_spaces_detailed.py` - Main extraction script (BEST VERSION)
- `archive/fetch_databricks_spaces.py` - Simpler extraction (basic info only)
- `from_glean/03_sync_genie_spaces.py` - Atlan sync implementation

### Documentation
- `archive/GENIE_SPACES_CONNECTOR_GUIDE.md` - Complete technical guide
- `archive/CLAUDE.md` - Development notes and patterns

### Sample Data
- `genie_spaces_full_mock_data.json` - Example of complete JSON structure
- `genie_spaces_detailed_analysis.json` - Real extraction from last run

## What's Included in Extracted Data

### Per Genie Space:
- **Basic Info**: space_id, title, warehouse_id
- **Tables**: Full list with qualified names
- **Column Configurations**:
  - Column names
  - Format assistance flags
  - Entity matching settings
- **Business Context**:
  - Text instructions for AI
  - Sample questions users can ask
- **Technical Details**:
  - SQL snippets, filters, measures
  - Join specifications
  - Data source configurations

## Known Working Features
✅ Databricks authentication
✅ Genie Spaces API integration
✅ Complete metadata extraction
✅ JSON export with all details
✅ Atlan CustomEntity creation
✅ Custom metadata application
✅ README generation

## Dependencies
```
pyatlan>=2.0.0
requests>=2.31.0
python-dotenv>=1.0.0
rich>=13.0.0
```

## Support Files
- `.env` - Credentials (not in git)
- `requirements.txt` - Python dependencies
- `connection_info.txt` - Atlan connection details (generated)

## Notes for Your Co-Worker

1. **The extraction script works independently** - They can run `explore_genie_spaces_detailed.py` without Atlan to just get the JSON data

2. **Key API Insight**: The magic parameter is `?include_serialized_space=true` - this gets ALL the metadata, not just basic info

3. **Two JSON outputs are intentional**:
   - `detailed_analysis.json` = raw/complete data for analysis
   - `atlan_preview.json` = cleaned/formatted for Atlan import

4. **Test data available**: The script handles missing Databricks token gracefully and uses test data

5. **Production tested**: Successfully extracted 6 real Genie Spaces from production Databricks

## Contact
Project developed by Gene Arnold with assistance from Claude
Last updated: March 2025