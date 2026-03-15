#!/bin/bash
# Databricks Genie Spaces to Atlan - Demo Workflow
# Author: Gene Arnold

echo "=================================================="
echo "Databricks Genie Spaces to Atlan Connector Demo"
echo "=================================================="
echo ""

# Check for virtual environment
if [ ! -d ".venv" ]; then
    echo "⚠️  Virtual environment not found. Creating..."
    python3 -m venv .venv
fi

echo "📦 Activating virtual environment..."
source .venv/bin/activate

echo "📋 Checking dependencies..."
pip install -q -r requirements.txt

echo ""
echo "=================================================="
echo "WORKFLOW OPTIONS"
echo "=================================================="
echo ""
echo "Option 1: TWO-STEP PROCESS (Separate extraction and sync)"
echo "  Step 1: python 00_extract_genie_spaces.py    # Extract from Databricks to JSON"
echo "  Step 2: python 01_create_genie_connection.py  # Create Atlan connection (one-time)"
echo "  Step 3: python 02_setup_genie_metadata.py     # Setup metadata (one-time)"
echo "  Step 4: python 03_sync_genie_spaces.py        # Sync from JSON to Atlan"
echo "  Step 5: python 04_create_lineage_wide_world.py # Create lineage"
echo ""
echo "Option 2: STREAMLINED PROCESS (Combined extraction and sync)"
echo "  Step 1: python 01_create_genie_connection.py  # Create Atlan connection (one-time)"
echo "  Step 2: python 02_setup_genie_metadata.py     # Setup metadata (one-time)"
echo "  Step 3: python 03_extract_and_sync_genie_spaces.py # Extract AND sync in one step"
echo "  Step 4: python 04_create_lineage_wide_world.py # Create lineage"
echo ""
echo "=================================================="
echo ""

# Prompt user for choice
read -p "Which option would you like to run? (1 or 2): " choice

if [ "$choice" == "1" ]; then
    echo ""
    echo "Running TWO-STEP PROCESS..."
    echo ""

    echo "Step 1: Extracting from Databricks..."
    python 00_extract_genie_spaces.py
    if [ $? -ne 0 ]; then
        echo "❌ Extraction failed!"
        exit 1
    fi

    echo ""
    echo "Step 2: Creating Atlan connection..."
    python 01_create_genie_connection.py
    if [ $? -ne 0 ]; then
        echo "❌ Connection creation failed!"
        exit 1
    fi

    echo ""
    echo "Step 3: Setting up metadata..."
    python 02_setup_genie_metadata.py
    if [ $? -ne 0 ]; then
        echo "❌ Metadata setup failed!"
        exit 1
    fi

    echo ""
    echo "Step 4: Syncing to Atlan..."
    python 03_sync_genie_spaces.py
    if [ $? -ne 0 ]; then
        echo "❌ Sync failed!"
        exit 1
    fi

    echo ""
    echo "Step 5: Creating lineage..."
    python 04_create_lineage_wide_world.py
    if [ $? -ne 0 ]; then
        echo "⚠️  Lineage creation failed (optional step)"
    fi

elif [ "$choice" == "2" ]; then
    echo ""
    echo "Running STREAMLINED PROCESS..."
    echo ""

    echo "Step 1: Creating Atlan connection..."
    python 01_create_genie_connection.py
    if [ $? -ne 0 ]; then
        echo "❌ Connection creation failed!"
        exit 1
    fi

    echo ""
    echo "Step 2: Setting up metadata..."
    python 02_setup_genie_metadata.py
    if [ $? -ne 0 ]; then
        echo "❌ Metadata setup failed!"
        exit 1
    fi

    echo ""
    echo "Step 3: Extracting and syncing (combined)..."
    python 03_extract_and_sync_genie_spaces.py
    if [ $? -ne 0 ]; then
        echo "❌ Extract and sync failed!"
        exit 1
    fi

    echo ""
    echo "Step 4: Creating lineage..."
    python 04_create_lineage_wide_world.py
    if [ $? -ne 0 ]; then
        echo "⚠️  Lineage creation failed (optional step)"
    fi

else
    echo "Invalid choice. Please run the script again and choose 1 or 2."
    exit 1
fi

echo ""
echo "=================================================="
echo "✅ DEMO COMPLETE!"
echo "=================================================="
echo ""
echo "Check your Atlan instance to see:"
echo "  • Genie Spaces Connection"
echo "  • Custom Entities for each Genie Space"
echo "  • Custom Metadata populated"
echo "  • README documentation"
echo "  • Lineage relationships (if applicable)"
echo ""