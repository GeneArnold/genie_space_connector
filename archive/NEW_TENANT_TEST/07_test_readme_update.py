#!/usr/bin/env python3
"""
Test script to update README for a CustomEntity (Genie Space)
Testing on the asset we just created with working metadata
"""

from pyatlan.client.atlan import AtlanClient
from pyatlan.model.assets import Readme, CustomEntity
from pathlib import Path
from dotenv import load_dotenv
import os
from datetime import datetime

# Load environment
script_dir = Path(__file__).parent
env_path = script_dir / ".env"
load_dotenv(env_path, override=True)

def update_genie_space_readme():
    """Update README for our test Genie Space."""

    # Initialize client
    print("🔌 Connecting to Atlan...")
    client = AtlanClient(
        base_url=os.getenv("ATLAN_BASE_URL"),
        api_key=os.getenv("ATLAN_API_KEY")
    )
    print(f"✅ Connected to {os.getenv('ATLAN_BASE_URL')}\n")

    # =========================================================================
    # STEP 1: Define README content (MUST BE HTML!)
    # =========================================================================
    print("📝 Creating README content...")

    readme_content = """
    <h1>🚀 Demo Genie Space With Metadata</h1>

    <h2>✨ Overview</h2>
    <p>This is a <strong>test Genie Space</strong> created to demonstrate the CORRECT way to apply custom metadata to CustomEntity assets in Atlan.</p>

    <h2>🎯 Purpose</h2>
    <p>This asset was created as part of testing the fix for custom metadata display issues. It proves that CustomEntity assets <em>can</em> display custom metadata when using the proper PyAtlan SDK methods.</p>

    <h2>🔑 Key Achievements</h2>
    <ul>
        <li>✅ Successfully displays as "Genie Space" (not "Custom")</li>
        <li>✅ Custom metadata appears in UI sidebar</li>
        <li>✅ Custom metadata appears in Overview panel</li>
        <li>✅ All metadata fields are properly typed and editable</li>
    </ul>

    <h2>📊 Test Metadata Values</h2>
    <table border="1" style="border-collapse: collapse; width: 100%;">
        <thead>
            <tr style="background-color: #f0f0f0;">
                <th style="padding: 8px;">Field</th>
                <th style="padding: 8px;">Value</th>
                <th style="padding: 8px;">Type</th>
            </tr>
        </thead>
        <tbody>
            <tr>
                <td style="padding: 8px;"><strong>Space_ID</strong></td>
                <td style="padding: 8px;"><code>space_12345</code></td>
                <td style="padding: 8px;">String</td>
            </tr>
            <tr>
                <td style="padding: 8px;"><strong>Warehouse_ID</strong></td>
                <td style="padding: 8px;"><code>warehouse_67890</code></td>
                <td style="padding: 8px;">String</td>
            </tr>
            <tr>
                <td style="padding: 8px;"><strong>Owner</strong></td>
                <td style="padding: 8px;">jsmith</td>
                <td style="padding: 8px;">User</td>
            </tr>
            <tr>
                <td style="padding: 8px;"><strong>Tables_Count</strong></td>
                <td style="padding: 8px;">42</td>
                <td style="padding: 8px;">Integer</td>
            </tr>
            <tr>
                <td style="padding: 8px;"><strong>Is_Published</strong></td>
                <td style="padding: 8px;">Yes</td>
                <td style="padding: 8px;">Boolean</td>
            </tr>
        </tbody>
    </table>

    <h2>🔧 Technical Implementation</h2>
    <p>This asset was created using the following approach:</p>
    <ol>
        <li>Created global custom metadata structure using <code>CustomMetadataDef</code></li>
        <li>Created CustomEntity with <code>sub_type = "Genie Space"</code></li>
        <li>Applied metadata using <code>CustomMetadataDict</code> class</li>
        <li>Saved with <code>save_merging_cm()</code> instead of regular <code>save()</code></li>
    </ol>

    <h3>Critical Code Snippet</h3>
    <pre style="background-color: #f5f5f5; padding: 10px; border-radius: 5px;"><code># The fix that made it work!
from pyatlan.model.custom_metadata import CustomMetadataDict

entity_updater = CustomEntity.updater(
    qualified_name=entity_qn,
    name=entity.name,
)

cm_dict = CustomMetadataDict(name="Genie_Space_Metadata_Fixed")
cm_dict["Space_ID"] = "space_12345"
# ... set other fields

entity_updater.set_custom_metadata(custom_metadata=cm_dict)
response = client.asset.save_merging_cm(entity_updater)  # ✅ Critical!</code></pre>

    <h2>📅 Timeline</h2>
    <ul>
        <li><strong>Created:</strong> March 5, 2025</li>
        <li><strong>README Updated:</strong> {datetime.now().strftime('%B %d, %Y at %I:%M %p')}</li>
    </ul>

    <h2>📚 Documentation</h2>
    <p>For more information, see:</p>
    <ul>
        <li><a href="#">CRITICAL_LEARNINGS_CUSTOM_METADATA_FIX.md</a></li>
        <li><a href="#">ATLAN_CUSTOM_METADATA_GUIDE.md</a></li>
        <li><a href="#">Atlan Developer Documentation</a></li>
    </ul>

    <h2>🎉 Success Story</h2>
    <blockquote style="border-left: 4px solid #00A680; padding-left: 10px; color: #555;">
        <p><em>"After hours of troubleshooting, we discovered that the key was using <code>save_merging_cm()</code> instead of regular <code>save()</code>. This simple change made all the custom metadata appear in the UI!"</em></p>
    </blockquote>

    <hr>
    <p style="text-align: center; color: #888;">
        <small>This README was auto-generated to demonstrate README functionality for CustomEntity assets.</small>
    </p>
    """

    # =========================================================================
    # STEP 2: Specify the asset to update
    # =========================================================================

    # Using the GUID of the asset you were just looking at
    asset_guid = "d04997e0-2afb-4dac-b118-8f51fc4cf2b0"
    asset_name = "Demo_Genie_Space_With_Metadata_1772755517"

    print(f"🎯 Target asset: {asset_name}")
    print(f"   GUID: {asset_guid}\n")

    # =========================================================================
    # STEP 3: Create the README object
    # =========================================================================

    print("📦 Creating README object...")

    # Create README using CustomEntity reference
    readme = Readme.creator(
        asset=CustomEntity.ref_by_guid(guid=asset_guid),
        content=readme_content,
        asset_name=asset_name
    )

    # =========================================================================
    # STEP 4: Save the README
    # =========================================================================

    print("💾 Saving README to asset...")

    try:
        response = client.asset.save(readme)  # Note: Regular save() for README

        # Check results
        if response.assets_created(asset_type=Readme):
            print("✅ README created successfully!")
            created_readme = response.assets_created(asset_type=Readme)[0]
            print(f"   README GUID: {created_readme.guid}")

        if response.assets_updated(asset_type=CustomEntity):
            print("✅ CustomEntity updated with README!")
            updated_asset = response.assets_updated(asset_type=CustomEntity)[0]
            print(f"   Asset: {updated_asset.name}")

        print("\n" + "="*70)
        print("🎉 SUCCESS! README has been added to the Genie Space!")
        print("="*70)

        print(f"\n🌐 CHECK THE UI NOW:")
        print(f"   {os.getenv('ATLAN_BASE_URL')}/assets/{asset_guid}/overview")

        print("\n📋 WHAT TO LOOK FOR:")
        print("[ ] README section appears below the Overview")
        print("[ ] HTML formatting is properly rendered")
        print("[ ] Table displays correctly")
        print("[ ] Code snippets are formatted")
        print("[ ] Links are clickable")

        return True

    except Exception as e:
        print(f"❌ Error updating README: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Starting README Update Test...\n")

    success = update_genie_space_readme()

    if success:
        print("\n💡 KEY INSIGHTS:")
        print("1. README uses regular save(), not save_merging_cm()")
        print("2. Content must be HTML, not plain text")
        print("3. README can be added to CustomEntity assets")
        print("4. This approach works for any asset type")
    else:
        print("\n⚠️ README update failed. Check error messages above.")