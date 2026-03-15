#!/usr/bin/env python3
"""
Script 21: Add README to Genie Space Assets
Purpose: Updates all Genie Space assets with rich README content
Author: Claude
Date: March 2025
"""

import os
from datetime import datetime
from dotenv import load_dotenv
from pyatlan.client.atlan import AtlanClient
from pyatlan.model.assets import CustomEntity, Readme
from pyatlan.model.fluent_search import FluentSearch

print("="*60)
print("ADD README TO GENIE SPACE ASSETS")
print("="*60)

load_dotenv()
client = AtlanClient(
    base_url=os.getenv("ATLAN_BASE_URL"),
    api_key=os.getenv("ATLAN_API_KEY")
)

def generate_readme_content(space_data):
    """Generate rich README content for a Genie Space"""

    # Default values if not in space_data
    space_id = space_data.get('space_id', 'N/A')
    warehouse_id = space_data.get('warehouse_id', 'N/A')
    description = space_data.get('description', 'AI-powered analytics workspace')
    category = space_data.get('category', 'Analytics')
    created_by = space_data.get('created_by', 'Unknown')

    # Tables
    tables = space_data.get('tables', [])
    table_count = len(tables) if tables else 0

    # Usage metrics
    total_queries = space_data.get('total_queries', 0)
    unique_users = space_data.get('unique_users', 0)
    avg_response_time = space_data.get('avg_response_time_ms', 0)
    last_accessed = space_data.get('last_accessed', 'N/A')

    # Instructions
    has_instructions = space_data.get('has_instructions', False)
    text_instructions = space_data.get('text_instructions', '')
    sample_questions = space_data.get('sample_questions', [])

    # Build README content
    readme = f"""# 🚀 Databricks Genie Space

## Overview
{description}

**Category:** {category}
**Created By:** {created_by}
**Space ID:** `{space_id}`
**Warehouse:** `{warehouse_id}`

---

## 📊 Data Sources

This Genie Space analyzes **{table_count} tables**:

"""

    if tables:
        for table in tables[:10]:  # Limit to first 10
            readme += f"- `{table}`\n"
        if len(tables) > 10:
            readme += f"\n*... and {len(tables) - 10} more tables*\n"
    else:
        readme += "- No tables configured yet\n"

    readme += "\n---\n\n"

    # AI Configuration
    readme += "## 🤖 AI Configuration\n\n"

    if has_instructions and text_instructions:
        readme += f"### Custom Instructions\n> {text_instructions}\n\n"

    if sample_questions:
        readme += "### Sample Questions You Can Ask\n"
        for question in sample_questions[:5]:
            readme += f"- {question}\n"
        readme += "\n"

    # Usage Analytics
    readme += "## 📈 Usage Analytics\n\n"
    readme += f"| Metric | Value |\n"
    readme += f"|--------|-------|\n"
    readme += f"| **Total Queries** | {total_queries:,} |\n"
    readme += f"| **Unique Users** | {unique_users} |\n"
    readme += f"| **Avg Response Time** | {avg_response_time}ms |\n"
    readme += f"| **Last Accessed** | {last_accessed} |\n\n"

    # Access Information
    readme += "## 🔗 Quick Links\n\n"
    readme += f"- [Open in Databricks](https://dbc-8d941db8-48cd.cloud.databricks.com/genie/spaces/{space_id})\n"
    readme += f"- [View Warehouse](https://dbc-8d941db8-48cd.cloud.databricks.com/sql/warehouses/{warehouse_id})\n\n"

    readme += "---\n\n"
    readme += "*This is an AI-powered analytics workspace that enables natural language queries across connected data sources.*\n"

    return readme

# Get all Genie Space assets
print("\nFinding all Genie Space assets...")

NEW_CONNECTION = "default/databricks-genie-spaces/1772737488371"

search = (
    FluentSearch()
    .where(CustomEntity.CONNECTION_QUALIFIED_NAME.eq(NEW_CONNECTION))
    .page_size(100)
).to_request()

results = client.asset.search(search)
assets = results.current_page()

print(f"Found {len(assets)} assets to update\n")

# Mock data for demo (since we don't have real Databricks data)
mock_data = {
    "FinServ Compliance Demo": {
        "space_id": "01f0f23ea57f1254b88479b429e6d774",
        "warehouse_id": "2b6f29859d604d29",
        "description": "Financial services compliance analytics with ML-powered risk scoring",
        "category": "Finance",
        "created_by": "compliance-team",
        "tables": ["transactions", "accounts", "customers", "risk_scores", "compliance_rules"],
        "has_instructions": True,
        "text_instructions": "Focus on regulatory compliance and risk metrics. Flag any suspicious patterns.",
        "sample_questions": [
            "What are the high-risk transactions this month?",
            "Show me customer accounts with unusual activity",
            "Which compliance rules were triggered most often?",
            "Generate a risk score summary report"
        ],
        "total_queries": 1847,
        "unique_users": 23,
        "avg_response_time_ms": 450,
        "last_accessed": "2024-03-05 14:30:00"
    },
    "Marketing Campaign Analytics": {
        "space_id": "02g1g34fb68g2365c99580c530f7e885",
        "warehouse_id": "3c7g30960e605e40",
        "description": "Marketing campaign performance analysis and attribution modeling",
        "category": "Marketing",
        "created_by": "marketing-analytics",
        "tables": ["campaigns", "impressions", "clicks", "conversions", "customers"],
        "total_queries": 2341,
        "unique_users": 31,
        "avg_response_time_ms": 380,
        "last_accessed": "2024-03-05 16:45:00"
    },
    "Supply Chain Optimization": {
        "space_id": "03h2h45gc79h3476d00691d641g8f996",
        "warehouse_id": "4d8h41071f716f51",
        "description": "Supply chain analytics for inventory and logistics optimization",
        "category": "Operations",
        "created_by": "ops-team",
        "tables": ["inventory", "orders", "shipments", "suppliers", "warehouses"],
        "total_queries": 892,
        "unique_users": 15,
        "avg_response_time_ms": 520,
        "last_accessed": "2024-03-05 09:15:00"
    }
}

# Update each asset with README
updated = 0
failed = 0

for asset in assets:
    try:
        print(f"Updating: {asset.name}")

        # Get mock data or use defaults
        space_data = mock_data.get(asset.name, {
            "space_id": asset.guid[:8],
            "warehouse_id": "default-warehouse",
            "description": asset.user_description or "Genie Space for data analysis",
            "category": "General",
            "created_by": "admin",
            "tables": [],
            "total_queries": 0,
            "unique_users": 0,
            "avg_response_time_ms": 0,
            "last_accessed": "N/A"
        })

        # Generate README content
        readme_content = generate_readme_content(space_data)

        # Create Readme object
        readme_obj = Readme()
        readme_obj.description = readme_content

        # Update the asset
        update = CustomEntity()
        update.guid = asset.guid
        update.qualified_name = asset.qualified_name
        update.name = asset.name

        # Set the README
        update.readme = readme_obj

        # Save
        response = client.asset.save(update)

        if response:
            updated += 1
            print(f"  ✅ README added")
        else:
            failed += 1
            print(f"  ❌ Failed to add README")

    except Exception as e:
        failed += 1
        print(f"  ❌ Error: {e}")

print("\n" + "="*60)
print("SUMMARY")
print("="*60)

print(f"\nTotal assets: {len(assets)}")
print(f"Successfully updated: {updated}")
print(f"Failed: {failed}")

print("\n✅ READMEs have been added!")
print("\nCheck the Atlan UI:")
print("1. Go to any Genie Space asset")
print("2. Look for the README section")
print("3. You should see rich formatted content with:")
print("   - Overview and metrics")
print("   - Data sources")
print("   - AI configuration")
print("   - Usage analytics")
print("   - Quick links")

print(f"\nCompleted at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")