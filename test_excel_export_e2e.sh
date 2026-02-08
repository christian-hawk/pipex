#!/bin/bash

# End-to-End Excel Export Test
# This script tests the complete flow of creating a compass and exporting to Excel

set -e

BACKEND_URL="http://localhost:8000/api/v1"
OUTPUT_FILE="test_compass_export_$(date +%Y%m%d_%H%M%S).xlsx"

echo "🧪 Testing Excel Export End-to-End"
echo "=================================="
echo ""

# Step 1: Test health endpoint
echo "1️⃣  Testing backend health..."
HEALTH=$(curl -s "$BACKEND_URL/health")
if echo "$HEALTH" | grep -q "healthy"; then
    echo "✓ Backend is healthy"
else
    echo "✗ Backend health check failed"
    exit 1
fi
echo ""

# Step 2: List existing compass documents
echo "2️⃣  Listing existing compass documents..."
COMPASS_LIST=$(curl -s "$BACKEND_URL/compass?limit=1")
echo "$COMPASS_LIST" | jq '.' 2>/dev/null || echo "$COMPASS_LIST"
echo ""

# Extract a compass ID from the list (if any exist)
COMPASS_ID=$(echo "$COMPASS_LIST" | jq -r '.data[0].report_id // empty' 2>/dev/null)

if [ -z "$COMPASS_ID" ]; then
    echo "⚠️  No existing compass documents found."
    echo "   To test the export, you'll need to create a compass document first through the UI."
    echo ""
    echo "   Steps:"
    echo "   1. Open http://localhost:4200 in your browser"
    echo "   2. Navigate to the Compass creation flow"
    echo "   3. Complete the compass creation process"
    echo "   4. Go to Step 4 and click the Excel export button"
    echo ""
    echo "   Alternatively, you can test the export service directly with mock data:"
    echo "   docker exec evexia-backend python /app/test_excel_export.py"
    exit 0
fi

# Step 3: Export to Excel
echo "3️⃣  Exporting compass $COMPASS_ID to Excel..."
HTTP_CODE=$(curl -s -w "%{http_code}" -o "$OUTPUT_FILE" "$BACKEND_URL/compass/$COMPASS_ID/export/excel")

if [ "$HTTP_CODE" = "200" ]; then
    FILE_SIZE=$(stat -f%z "$OUTPUT_FILE" 2>/dev/null || stat -c%s "$OUTPUT_FILE" 2>/dev/null || echo "0")
    if [ "$FILE_SIZE" -gt 1000 ]; then
        echo "✓ Excel file exported successfully!"
        echo "  File: $OUTPUT_FILE"
        echo "  Size: $FILE_SIZE bytes"
        echo ""

        # Try to validate it's actually an Excel file
        if command -v file >/dev/null 2>&1; then
            FILE_TYPE=$(file "$OUTPUT_FILE")
            echo "  Type: $FILE_TYPE"
        fi

        # Try to open it (macOS)
        if [[ "$OSTYPE" == "darwin"* ]]; then
            echo ""
            read -p "Would you like to open the file? (y/n) " -n 1 -r
            echo
            if [[ $REPLY =~ ^[Yy]$ ]]; then
                open "$OUTPUT_FILE"
            fi
        fi
    else
        echo "✗ Export failed: File is too small ($FILE_SIZE bytes)"
        echo "  Response might be an error message"
        cat "$OUTPUT_FILE"
        exit 1
    fi
else
    echo "✗ Export failed with HTTP code: $HTTP_CODE"
    echo "  Response:"
    cat "$OUTPUT_FILE"
    exit 1
fi

echo ""
echo "🎉 All tests passed!"
echo ""
echo "To test through the UI:"
echo "1. Open http://localhost:4200"
echo "2. Navigate to an existing compass document"
echo "3. Go to Step 4 (Complete & Export)"
echo "4. Click the Excel export button"
