# Code Inventory - Databricks Genie Spaces Connector

## Overview
**Total Python Scripts**: 98 files
- **Archive folder**: 89 Python files
- **From_glean folder**: 9 Python files

All production code is organized in two main directories:
- `archive/` - Historical development and working scripts
- `from_glean/` - Latest production-ready implementation

---

## 🎯 PRIMARY WORKING SCRIPTS

### Main Extraction Script (USE THIS ONE!)
```bash
archive/explore_genie_spaces_detailed.py
```
- **Size**: 16KB
- **Purpose**: Extracts ALL Genie Spaces metadata from Databricks
- **Features**:
  - Complete metadata extraction with serialized_space
  - Outputs two JSON files (raw + Atlan format)
  - Production tested and working

### Simple Extraction Script
```bash
archive/fetch_databricks_spaces.py
```
- **Size**: 3.7KB
- **Purpose**: Basic Genie Spaces extraction
- **Features**: Simple API call, basic info only

### Production Sync Script
```bash
archive/sync_genie_spaces_production.py
```
- **Size**: 21KB
- **Purpose**: Full production sync to Atlan
- **Features**: Complete sync with error handling and logging

---

## 📁 ARCHIVE FOLDER (89 Files)

### Setup & Configuration Scripts (01-02 series)
- `01_register_databricks_genie_connector.py` - Register custom connector
- `01_setup_genie_connector.py` - Initial setup
- `02_check_custom_metadata.py` - Verify metadata setup
- `02_create_custom_metadata.py` - Create custom metadata
- `02_create_wide_world_connection.py` - Create specific connection

### Sync Scripts (03-07 series)
- `03_simple_sync.py` (12KB) - Basic sync implementation
- `03_sync_genie_spaces.py` (13KB) - Main sync script
- `03_sync_genie_spaces_v2.py` (20KB) - Enhanced version
- `05_full_sync_*.py` (multiple versions) - Complete sync implementations
- `06_final_sync_*.py` - Final production versions
- `07_final_business_metadata_sync.py` - Business metadata sync

### Exploration Scripts
- `explore_genie_spaces.py` (9.4KB) - Initial exploration
- `explore_genie_spaces_detailed.py` (16KB) - **BEST VERSION**
- `explore_genie_lineage.py` (14KB) - Lineage exploration

### Utility Scripts
- `check_*.py` - Various checking utilities
- `create_*.py` - Asset creation scripts
- `delete_*.py` - Cleanup scripts
- `fix_*.py` - Fix and patch scripts
- `test_*.py` - Testing scripts
- `update_*.py` - Update utilities

---

## 📁 FROM_GLEAN FOLDER (Latest Implementation)

### Three-Script Workflow (Production Ready)
1. `01_create_genie_connection.py` (2.8KB) - Create connection
2. `02_setup_genie_metadata.py` (6.4KB) - Setup metadata
3. `03_sync_genie_spaces.py` (14KB) - Sync to Atlan

### Extraction Script
- `explore_genie_spaces_detailed.py` (19KB) - Latest extraction version

### Support Scripts
- `00_cleanup.py` - Clean up utilities
- `04_create_lineage_wide_world.py` - Lineage creation
- `fix_connector_icon.py` - Icon fixes
- `fix_delete_metadata.py` - Metadata cleanup
- `readme_test.py` - README generation test

---

## 🔑 KEY SCRIPTS BY FUNCTION

### For Databricks Extraction
**Use**: `archive/explore_genie_spaces_detailed.py`
- Most comprehensive extraction
- Gets ALL metadata including serialized_space
- Creates JSON outputs

### For Atlan Sync
**Use**: `from_glean/` folder scripts in order:
1. `01_create_genie_connection.py`
2. `02_setup_genie_metadata.py`
3. `03_sync_genie_spaces.py`

### For Production Deployment
**Use**: `archive/sync_genie_spaces_production.py`
- Complete production-ready implementation
- Full error handling and logging

---

## 📊 Script Evolution

The project evolved through several iterations:

1. **Initial Phase** (01-02 series): Basic setup and exploration
2. **Development Phase** (03-04 series): Initial sync implementations
3. **Enhancement Phase** (05-06 series): Full sync with metadata
4. **Production Phase** (07 series + production scripts): Final implementations
5. **Refactor Phase** (from_glean folder): Clean, organized implementation

---

## 💡 For Your Co-Worker

### Quick Guide:
1. **To extract Genie Spaces data**: Use `archive/explore_genie_spaces_detailed.py`
2. **To sync to Atlan**: Use scripts in `from_glean/` folder (01, 02, 03 in order)
3. **For production**: Use `archive/sync_genie_spaces_production.py`

### Why So Many Files?
- The project went through multiple iterations and improvements
- Each version was preserved for reference and rollback capability
- Different scripts handle different aspects (setup, sync, metadata, etc.)
- The `archive/` folder contains all historical development
- The `from_glean/` folder is the cleaned-up, production-ready version

### Which Version to Use?
- **For extraction only**: `archive/explore_genie_spaces_detailed.py`
- **For complete workflow**: Use `from_glean/` folder scripts
- **For understanding evolution**: Review files chronologically (01, 02, 03, etc.)

---

## 📝 Notes

- All scripts use the same `.env` configuration
- Most scripts have detailed docstrings explaining their purpose
- The numbering (01, 02, 03) indicates execution order
- Scripts with `_v2`, `_fixed`, `_final` suffixes are improved versions
- Test scripts are clearly marked with `test_` prefix

---

Last Updated: March 2025