# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is an Atlan App Framework project for building applications with Temporal workflow orchestration. The project starts as a learning exercise and evolves into a Data Quality (DQ) enrichment application.

## Development Commands

### Initial Setup
```bash
# Install Atlan CLI (macOS)
brew tap atlanhq/atlan
brew install atlan

# Initialize project with helloworld sample
atlan app init --output your_app_name --sample helloworld

# Navigate to project
cd your_app_name
```

### Running the Application
```bash
# Start the application (includes Temporal, Dapr, and UI)
atlan app run

# Access points:
# - Application UI: http://localhost:8000/
# - Temporal UI: http://localhost:8233/
```

### CLI Options for Project Initialization
```bash
# Download generic template
atlan app init --output app_name --template generic

# Install only tools (Dapr, Temporal, UV, Node)
atlan app init tools

# Install only dependencies
atlan app init dependencies
```

## Architecture

### Core Components

1. **Temporal Workflows** (`workflow.py`)
   - Orchestrates the execution of activities
   - Triggered by UI events (e.g., form submission)
   - Defines the business logic flow

2. **Temporal Activities** (`activities.py`)
   - Individual units of business logic
   - Called by workflows
   - Can be invoked multiple times within a workflow

3. **UI Layer** (`ui/` directory)
   - Node.js/JavaScript frontend
   - Triggers workflows through user interactions
   - Accessible at localhost:8000

### Technology Stack

- **Python**: Backend logic (Temporal workflows and activities)
- **Temporal**: Workflow orchestration engine
- **Dapr**: Distributed application runtime
- **UV**: Python package manager
- **Node.js**: Frontend UI and tooling

### Exercise Progression

The repository follows a three-part learning path:

1. **Part 1**: Set up helloworld sample app with CLI
2. **Part 2**: Extend the workflow by adding a "Goodbye" activity
3. **Part 3**: Transform the app into a DQ Enrichment application with at least 2 activities

### Key Implementation Details

When working with Temporal workflows:
- Workflows require triggers to start execution
- UI form submissions act as workflow triggers
- Activities contain the actual business logic
- The workflow coordinates activity execution

Sample app structure after initialization:
```
your_app_name/
├── workflow.py      # Workflow orchestration
├── activities.py    # Activity implementations
├── ui/             # Frontend code
└── [dependencies]  # Python and Node packages
```

## Important Notes

- The project initially contains only documentation (PDF guide)
- Actual code is generated via `atlan app init` command
- The helloworld sample serves as the foundation for building the DQ enrichment app
- Temporal workflows provide robust, platform-agnostic execution
- Future building blocks will be available as Temporal-native components

## Databricks Genie Spaces Connector

### Project Goal
Build a connector that syncs Databricks Genie Spaces into Atlan as custom assets, allowing organizations to catalog and govern their AI/BI workspaces alongside other data assets.

### Custom Asset Type Design
Based on Atlan's CustomEntity pattern:

1. **Custom Connector Type**: `genie-spaces`
2. **Connection**: "Databricks Genie Spaces - [Environment]"
3. **Entity Type Label**: "Genie Space" (replaces generic "Custom" in UI)

### Key Implementation Patterns
```python
# Create custom connector type (one-time setup)
AtlanConnectorType.CREATE_CUSTOM(
    name="GENIE_SPACES",
    value="genie-spaces"
)

# Create connection
connection = Connection.creator(
    name="Databricks Genie Spaces",
    connector_type=AtlanConnectorType.GENIE_SPACES,
    admin_roles=[admin_role_guid]
)

# Create Genie Space entity
entity = CustomEntity.creator(
    name=genie_space_name,
    connection_qualified_name=connection_qn
)
entity.asset_user_defined_type = "Genie Space"
entity.user_description = space_description
```

### Workflow Components
- **Authentication Activity**: Databricks API authentication
- **Discovery Activity**: List Genie Spaces via Databricks API
- **Extraction Activity**: Fetch detailed metadata for each space
- **Asset Creation Activity**: Create/update CustomEntity assets in Atlan
- **Orchestration Workflow**: Temporal workflow coordinating all activities

### Reference Examples
- IOT Device Example: `/Users/gene.arnold/WorkSpace/Atlan_CustomEntity/release/iot_device_example.py`
- Simple CustomEntity: `/Users/gene.arnold/WorkSpace/Atlan_CustomEntity/release/simple_custom_entity_example.py`