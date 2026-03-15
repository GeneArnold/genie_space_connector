# Databricks Genie Spaces to Atlan Connector - Complete Guide

## Table of Contents
1. [Overview](#overview)
2. [Setup & Configuration](#setup--configuration)
3. [Architecture](#architecture)
4. [Three-Script Workflow](#three-script-workflow)
5. [Available Genie Space Fields](#available-genie-space-fields)
6. [Atlan Field Mapping](#atlan-field-mapping)
7. [API Documentation](#api-documentation)
8. [Lessons Learned](#lessons-learned)
9. [Troubleshooting](#troubleshooting)
10. [Next Steps](#next-steps)

---

## Overview

This connector syncs Databricks Genie Spaces into Atlan as CustomEntity assets, allowing organizations to catalog and govern their AI-powered analytics workspaces alongside other data assets. Genie Spaces are Databricks' natural language query interface for data exploration.

### Project Goals
- ✅ Register custom connector type in Atlan
- ✅ Create workspace connections
- ✅ Sync Genie Spaces as CustomEntity assets
- 🔄 Map comprehensive metadata fields
- 📊 Generate rich documentation and lineage

### Current Status
- **Phase 1**: ✅ Directory cleanup completed
- **Phase 2**: ✅ Documentation consolidated
- **Phase 3**: 🔄 Field discovery in progress
- **Phase 4**: 📋 Mock data extension planned

---

## Setup & Configuration

### Prerequisites

1. **Environment Variables** (`.env` file):
```bash
# Atlan Configuration
ATLAN_BASE_URL=https://your-instance.atlan.com
ATLAN_API_KEY=your-api-key-here

# Databricks Configuration
DATABRICKS_TOKEN=your-databricks-token
DATABRICKS_HOST=https://your-workspace.cloud.databricks.com
```

2. **Python Dependencies** (`requirements.txt`):
```
pyatlan>=2.0.0
requests>=2.31.0
python-dotenv>=1.0.0
rich>=13.0.0  # Optional, for better console output
```

3. **Installation**:
```bash
# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

---

## Architecture

### System Design

```
Databricks                     Atlan
┌─────────────┐               ┌──────────────┐
│ Genie       │               │ Custom       │
│ Spaces API  │──────────────▶│ Connector    │
│             │               │ Type         │
└─────────────┘               └──────────────┘
      │                              │
      │                              ▼
      │                       ┌──────────────┐
      │                       │ Connection   │
      └──────────────────────▶│ (Workspace)  │
                              └──────────────┘
                                     │
                                     ▼
                              ┌──────────────┐
                              │ CustomEntity │
                              │ (Genie Space)│
                              └──────────────┘
```

### Key Components

1. **Custom Connector Type**: `databricks-genie-spaces`
   - Registered once per Atlan instance
   - Defines the integration type

2. **Connection**: Represents a Databricks workspace
   - One connection per workspace
   - Contains workspace URL and metadata

3. **CustomEntity**: Individual Genie Space
   - One entity per Genie Space
   - Contains all space metadata

---

## Four-Script Workflow

### 1️⃣ Register Connector (`01_register_databricks_genie_connector.py`)

**Purpose**: Creates the custom connector type in Atlan (run ONCE EVER)

```python
# Creates connector with:
CONNECTOR_NAME = "DATABRICKS_GENIE_SPACES"  # Internal name
CONNECTOR_VALUE = "databricks-genie-spaces"  # Qualified name value
```

**When to run**: Only once per Atlan instance

### 2️⃣ Create Connection (`02_create_wide_world_connection.py`)

**Purpose**: Creates a connection for each Databricks workspace

```python
# Creates connection with:
CONNECTION_NAME = "wide_world_importers"
WORKSPACE_URL = "https://dbc-xxx.cloud.databricks.com/"
```

**When to run**: Once per Databricks workspace you want to connect

**Output**: `connection_info.txt` containing:
```
CONNECTION_NAME=wide_world_importers
CONNECTION_QN=default/databricks-genie-spaces/timestamp
WORKSPACE_URL=https://dbc-xxx.cloud.databricks.com/
```

### 3️⃣ Sync Spaces (`03_sync_genie_spaces.py`)

**Purpose**: Fetches Genie Spaces and creates/updates CustomEntity assets

**When to run**: Regularly (e.g., daily via cron)

**Process**:
1. Reads connection info
2. Fetches spaces from Databricks
3. Creates/updates CustomEntity for each space
4. Handles incremental updates

### 4️⃣ Set Custom Icon (`04_set_genie_spaces_icon.py`) 🆕

**Purpose**: Sets a custom icon on the connection that all Genie Spaces inherit

**When to run**: Once after creating connection (optional but recommended)

**Key Concept**: Icons are set at the CONNECTION level and inherited by all child entities

**Icon Options**:
- Sparkles (AI/Magic): `https://unpkg.com/ionicons@7.1.0/dist/svg/sparkles-outline.svg`
- Analytics: `https://unpkg.com/ionicons@7.1.0/dist/svg/analytics-outline.svg`
- Cube: `https://unpkg.com/ionicons@7.1.0/dist/svg/cube-outline.svg`
- Custom: Upload your own SVG/PNG to a CDN

---

## Available Genie Space Fields

Based on Databricks API exploration and testing, here are all available fields:

### Basic Fields (Currently Implemented)
| Field | Type | Description | Example |
|-------|------|-------------|---------|
| `space_id` | String | Unique identifier | "01f10ea33fc010dcb2dc604b75ac4336" |
| `title` | String | Display name | "Revenue Analytics Demo" |
| `description` | String | Space description | "Analysis for Q4 revenue" |
| `warehouse_id` | String | Compute warehouse ID | "2b6f29859d604d29" |

### Advanced Fields (Discovered from API)
| Field | Type | Description | Example |
|-------|------|-------------|---------|
| `serialized_space` | JSON | Complete space configuration | See below |
| `tables` | Array | List of data sources | ["dim_customer", "fact_orders"] |
| `table_count` | Integer | Number of tables | 4 |
| `column_configs` | Array | Column metadata per table | Column settings |
| `text_instructions` | String | Custom AI instructions | "Focus on revenue metrics" |
| `sample_questions` | Array | Example queries | ["What is total revenue?"] |
| `has_instructions` | Boolean | Instructions flag | true/false |
| `created_at` | Timestamp | Creation date | "2024-03-05T10:00:00Z" |
| `updated_at` | Timestamp | Last modified | "2024-03-05T15:30:00Z" |
| `created_by` | String | Creator user ID | "user@company.com" |
| `permissions` | Object | Access controls | {"read": [], "write": []} |

### Table Configuration Fields
Each table in `tables` array contains:
| Field | Type | Description |
|-------|------|-------------|
| `identifier` | String | Full table path |
| `column_configs` | Array | Column-level settings |
| `enable_format_assistance` | Boolean | AI formatting help |
| `enable_entity_matching` | Boolean | Entity recognition |

### Potential Additional Fields (To Investigate)
- Query history and usage metrics
- Performance statistics
- Linked dashboards/visualizations
- Data lineage information
- Tags and categories

---

## Atlan Field Mapping

### Standard CustomEntity Fields (No Custom Setup Required)
| Genie Field | Atlan Field | Type | Notes |
|-------------|-------------|------|-------|
| `title` | `name` | String | Display name |
| `description` | `user_description` | String | Full description |
| `space_id` | Part of `qualified_name` | String | Unique identifier |
| N/A | `connector_name` | String | "databricks-genie-spaces" |
| N/A | `connection_qualified_name` | String | From connection |

### Custom Metadata Fields (Require Atlan Setup)

You'll need to create these custom fields in Atlan:

| Field Name | Atlan Type | Genie Source | Purpose |
|------------|------------|--------------|---------|
| `spaceId` | Text | `space_id` | Unique identifier |
| `warehouseId` | Text | `warehouse_id` | Compute warehouse |
| `tableCount` | Integer | `table_count` | Number of tables |
| `tables` | Rich Text/JSON | `tables` array | Table list with details |
| `hasInstructions` | Boolean | `has_instructions` | Custom instructions flag |
| `instructions` | Long Text | `text_instructions` | AI instructions |
| `sampleQuestions` | JSON Array | `sample_questions` | Example queries |
| `workspaceUrl` | URL | Constructed | Direct link to space |
| `lastSyncedAt` | Timestamp | Current time | Sync tracking |

### README Template Fields
For rich documentation in Atlan's README section:

```markdown
## Genie Space: {{title}}

{{description}}

### Data Sources
- **Tables**: {{table_count}} tables
{{#each tables}}
- `{{identifier}}`
{{/each}}

### Sample Questions
{{#each sample_questions}}
- {{this}}
{{/each}}

### Instructions
{{instructions}}

### Metadata
- **Space ID**: {{space_id}}
- **Warehouse**: {{warehouse_id}}
- **Last Synced**: {{last_synced}}
- **Workspace**: [Open in Databricks]({{workspace_url}})
```

---

## API Documentation

### Databricks Genie Spaces API

#### List All Spaces
```http
GET /api/2.0/genie/spaces
Authorization: Bearer {{DATABRICKS_TOKEN}}
```

Response:
```json
{
  "spaces": [
    {
      "space_id": "...",
      "title": "...",
      "warehouse_id": "..."
    }
  ]
}
```

#### Get Space Details
```http
GET /api/2.0/genie/spaces/{space_id}?include_serialized_space=true
Authorization: Bearer {{DATABRICKS_TOKEN}}
```

Response includes `serialized_space` with full configuration.

#### Direct Space URL Pattern
```
https://{{workspace}}/sql/editor/spaces/{{space_id}}
```

### Atlan API Usage

The connector uses pyatlan SDK which handles:
- Authentication
- Asset creation/updates
- Batch operations
- Error handling

---

## Lessons Learned

### ✅ What Works

1. **Manual Entity Creation for Custom Connectors**
   ```python
   # DON'T use creator for custom connectors
   # entity = CustomEntity.creator(...)  # ❌ Fails

   # DO manually create the entity
   entity = CustomEntity()  # ✅ Works
   entity.name = space_title
   entity.qualified_name = f"{connection_qn}/{space_id}"
   entity.connection_qualified_name = connection_qn
   entity.connector_name = "databricks-genie-spaces"
   ```

2. **Batch Operations**
   - Always batch save operations for better performance
   - Use `client.asset.save(entity_list)` not individual saves

3. **Qualified Name Pattern**
   - Format: `{connection_qn}/{unique_identifier}`
   - Must be unique across the instance

### ❌ Common Pitfalls

1. **asset_user_defined_type Field**
   - Only available with `CustomEntity.creator()`
   - Not available for custom connector types
   - Falls back to generic "Custom" in UI

2. **Custom Metadata Timing**
   - Must create custom metadata structure in Atlan UI first
   - Cannot programmatically create new metadata fields

3. **Connection Creation**
   - Requires admin role GUID
   - Must set category (e.g., `AtlanConnectionCategory.BI`)

### 🔧 Workarounds

1. **Rich Descriptions**: Since custom fields may not be available immediately, pack metadata into `user_description`

2. **README for Complex Data**: Use README field for structured documentation

3. **JSON in Text Fields**: Store complex objects as JSON strings in text fields

---

## Troubleshooting

### Common Issues

#### 1. "Invalid connection_qualified_name" Error
**Cause**: Using `CustomEntity.creator()` with custom connector type
**Solution**: Manually create entity (see Lessons Learned)

#### 2. "AssetMutationResponse.assets_created() missing argument"
**Cause**: Incorrect method signature
**Solution**:
```python
# Correct usage
created = response.assets_created(asset_type=CustomEntity)
```

#### 3. Connection Not Visible in UI
**Cause**: Missing admin roles or category
**Solution**: Set `admin_roles` and `category` when creating connection

#### 4. 413 Request Too Large
**Cause**: Too much context in conversation/files
**Solution**: Start fresh conversation, reference only needed files

### Debug Commands

```bash
# Check connection
python -c "from pyatlan.client.atlan import AtlanClient; client = AtlanClient(); print('Connected')"

# Test Databricks API
curl -H "Authorization: Bearer $DATABRICKS_TOKEN" \
  https://your-workspace.cloud.databricks.com/api/2.0/genie/spaces

# Verify environment
python -c "import os; print(os.getenv('ATLAN_BASE_URL'))"
```

---

## Next Steps

### Immediate Tasks
1. **Create Custom Metadata Structure in Atlan**
   - Define fields for all discovered attributes
   - Set appropriate data types

2. **Extend Mock Data**
   - Add all discovered fields to sample data
   - Create realistic examples for testing

3. **Implement Full Field Sync**
   - Update sync script to handle all fields
   - Add proper type conversions

### Future Enhancements
1. **Real Databricks API Integration**
   - Replace mock data with actual API calls
   - Handle pagination for large workspaces

2. **Incremental Sync**
   - Track last_modified timestamps
   - Only update changed spaces

3. **Lineage Integration**
   - Connect Genie Spaces to underlying tables
   - Show data flow relationships

4. **Usage Analytics**
   - Track query patterns
   - Monitor space performance

5. **Automation**
   - Schedule via Airflow/cron
   - Add monitoring and alerting
   - Implement retry logic

### Production Checklist
- [ ] Replace sample data with real API calls
- [ ] Add comprehensive error handling
- [ ] Implement logging (not just print)
- [ ] Add configuration file support
- [ ] Create deployment documentation
- [ ] Set up monitoring/alerting
- [ ] Add unit tests
- [ ] Implement CI/CD pipeline

---

## Appendix

### Sample Data Structure

Complete Genie Space object:
```json
{
  "space_id": "01f0f305ce961a58a48e91737a868b11",
  "title": "POV Use-case - Genie",
  "description": "Genie Space for Sales Wide View POV analysis",
  "warehouse_id": "2b6f29859d604d29",
  "serialized_space": {
    "version": 2,
    "data_sources": {
      "tables": [...]
    },
    "text_instructions": "Focus on sales metrics and customer behavior",
    "sample_questions": [
      "What are the top 10 customers by revenue?",
      "Show monthly sales trends",
      "Which products have the highest margin?"
    ]
  },
  "created_at": "2024-02-15T10:30:00Z",
  "updated_at": "2024-03-05T14:20:00Z",
  "created_by": "analyst@company.com"
}
```

### References
- [Atlan CustomEntity Documentation](https://developer.atlan.com/concepts/entity/)
- [Databricks Genie Spaces Overview](https://docs.databricks.com/genie-spaces/)
- [PyAtlan SDK](https://github.com/atlanhq/atlan-python)

---

*Last Updated: March 2024*
*Version: 1.0*