#!/bin/bash

# Test script for all client emails with Phase 2, 3, 4 implementation
# Tests: pjb34428@gmail.com, jksanger49@yahoo.com, lindajbodien@gmail.com,
#        mvcanonica@hotmail.com, j.k.galton3@gmail.com, bonnieedholm@gmail.com

set -e

CLIENTS=(
    "pjb34428@gmail.com"
    "jksanger49@yahoo.com"
    "lindajbodien@gmail.com"
    "mvcanonica@hotmail.com"
    "j.k.galton3@gmail.com"
    "bonnieedholm@gmail.com"
)

echo "======================================================"
echo "TESTING ALL CLIENTS WITH PHASE 2, 3, 4 IMPLEMENTATION"
echo "======================================================"
echo ""

for client_email in "${CLIENTS[@]}"; do
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo "Testing: $client_email"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo ""

    # Trigger compass creation
    echo "⏳ Creating compass..."
    response=$(curl -s -X POST http://localhost:8000/api/v1/compass-pipeline/create \
        -H "Content-Type: application/json" \
        -d "{\"client_email\": \"$client_email\"}")

    execution_id=$(echo "$response" | jq -r '.execution_id')

    if [ "$execution_id" == "null" ]; then
        echo "❌ Failed to create compass for $client_email"
        echo "Response: $response"
        echo ""
        continue
    fi

    echo "✅ Execution ID: $execution_id"
    echo ""

    # Wait for completion
    echo "⏳ Waiting for extraction to complete..."
    sleep 12

    # Get results
    echo "📊 Fetching results..."
    status_response=$(curl -s "http://localhost:8000/api/v1/compass-pipeline/status/$execution_id")

    status=$(echo "$status_response" | jq -r '.status')

    if [ "$status" != "SUCCEEDED" ]; then
        echo "❌ Extraction failed or still running"
        echo "Status: $status"
        error=$(echo "$status_response" | jq -r '.error')
        if [ "$error" != "null" ]; then
            echo "Error: $error"
        fi
        echo ""
        continue
    fi

    echo "✅ Extraction successful!"
    echo ""

    # Display Phase 1 & 2 fields
    echo "📋 Phase 1 & 2 Fields:"
    echo "$status_response" | jq -r '.result.demographics | {
        client_name,
        spouse_name,
        email,
        phone,
        address: (.address.street + ", " + .address.city // ""),
        referral_source,
        marital_status,
        gender,
        servicing_advisor,
        writing_advisor,
        status
    }'
    echo ""

    # Display Phase 3 (Family)
    echo "👨‍👩‍👧‍👦 Phase 3 - Family Members:"
    family_count=$(echo "$status_response" | jq -r '.result.demographics.family_members | length')
    echo "   Found: $family_count family member(s)"

    if [ "$family_count" != "null" ] && [ "$family_count" -gt 0 ]; then
        echo "$status_response" | jq -r '.result.demographics.family_members[] | "   - \(.full_name) (\(.relationship_name // "Primary"))"'

        spouse=$(echo "$status_response" | jq -r '.result.demographics.spouse_from_family')
        if [ "$spouse" != "null" ]; then
            spouse_name=$(echo "$spouse" | jq -r '.full_name')
            echo "   ✅ Spouse identified: $spouse_name"
        fi
    fi
    echo ""

    # Display Phase 4 (Notes)
    echo "📝 Phase 4 - Recent Notes:"
    notes_count=$(echo "$status_response" | jq -r '.result.demographics.recent_notes | length')
    echo "   Found: $notes_count recent note(s)"

    if [ "$notes_count" != "null" ] && [ "$notes_count" -gt 0 ]; then
        echo "$status_response" | jq -r '.result.demographics.recent_notes[] | "   - [\(.type)] \(.category) (\(.createdAt))"' | head -3
    fi
    echo ""

    # Database verification
    echo "💾 Database Verification:"
    report_id=$(echo "$status_response" | jq -r '.report_id')
    if [ "$report_id" != "null" ]; then
        echo "   Report ID: $report_id"

        # Check household data in DB
        db_result=$(docker-compose exec -T postgres psql -U user -d evexia -c \
            "SELECT h.name, h.referral_source, h.marital_status, h.gender, h.servicing_advisor
             FROM external_data.households h
             WHERE h.primary_email = '$client_email' LIMIT 1;" -t 2>/dev/null || echo "")

        if [ -n "$db_result" ]; then
            echo "   ✅ Data persisted to database"
        fi
    fi
    echo ""

    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo ""

    # Brief pause between clients
    sleep 2
done

echo "======================================================"
echo "TESTING COMPLETE"
echo "======================================================"
