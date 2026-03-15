# Test Flow Explanation

## Visual Flow Diagram

```
STEP 1: Register Connector TYPE
├── Creates: "databricks-genie-spaces-test" as a valid connector type
└── Result: Type available for creating connections

↓

STEP 2: Create Connection INSTANCE
├── Uses: The connector type from Step 1
├── Creates: Actual connection "Test Genie Spaces"
└── Result: connection_qualified_name = "default/databricks-genie-spaces-test/123456"

↓

STEP 3: Create Custom Metadata
├── Uses: connection_qualified_name from Step 2
├── Creates: "Test Genie Metadata" metadata set
├── Binds to: Connection from Step 2 via applicableConnections
└── Result: Metadata that only shows on assets under that specific connection

↓

STEP 4: Create Test Asset
├── Uses: connection_qualified_name from Step 2
├── Uses: metadata set name from Step 3
├── Creates: CustomEntity under the connection
└── Sets: business_attributes with the metadata values
```

## Why This Order?

1. **Connector Type First**: Like registering "Ford" as a car manufacturer
2. **Connection Second**: Like creating a specific "Ford Dealership"
3. **Metadata Third**: Like creating inspection forms that only apply to cars from that dealership
4. **Asset Last**: Like adding a specific car to that dealership with the inspection form filled out

## The Binding Magic

When we create the metadata in Step 3, we say:
```python
"applicableConnections": ["default/databricks-genie-spaces-test/123456"]
```

This means: "This metadata ONLY shows up on assets that have this exact connection"

When we create the asset in Step 4:
```python
test_asset.connection_qualified_name = "default/databricks-genie-spaces-test/123456"
```

Since the connection matches, the metadata fields should appear!

## Common Confusion Points

### Q: How does metadata know about the connection before the connection exists?
**A**: It doesn't! The connection is created FIRST (Step 2), THEN we create metadata that references it (Step 3).

### Q: Can we create metadata without binding to a connection?
**A**: Yes! Just omit `applicableConnections` and it applies to ALL assets of the specified type.

### Q: What if we create the asset before the metadata?
**A**: The metadata fields won't show. The metadata definition must exist first.

## The Test Goal

We're testing if:
1. Connection gets created ✓
2. Metadata gets created and bound to that connection ✓
3. Asset gets created under that connection ✓
4. **Metadata shows in the UI** ← This is what we're testing!

If it works in fs3.atlan.com but not in partner-sandbox, it's a tenant issue.
If it fails in both, it's a CustomEntity platform limitation.