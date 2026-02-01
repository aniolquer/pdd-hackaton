#!/bin/bash

# Step 10: Validate pdd sync --dry-run for all modules

echo "========================================="
echo "PDD Sync Validation Test"
echo "========================================="
echo ""

# Extract basenames from architecture.json
BASENAMES=$(cat architecture.json | jq -r '.[].filename' | sed 's/_[A-Za-z]*\.prompt$//' | sort -u)

# Track results
TOTAL=0
SUCCESS=0
FAILED=0
FAILED_MODULES=()

echo "Testing pdd sync --dry-run for all modules..."
echo ""

for basename in $BASENAMES; do
    TOTAL=$((TOTAL + 1))
    echo "=== Testing: $basename ==="

    # Run dry-run and capture output
    OUTPUT=$(pdd sync "$basename" --dry-run 2>&1)
    EXIT_CODE=$?

    echo "$OUTPUT"

    # Check if it succeeded (exit code 0)
    if [ $EXIT_CODE -eq 0 ]; then
        SUCCESS=$((SUCCESS + 1))
        echo "✓ PASSED: $basename"
    else
        FAILED=$((FAILED + 1))
        FAILED_MODULES+=("$basename")
        echo "✗ FAILED: $basename (exit code: $EXIT_CODE)"
    fi

    echo ""
done

echo "========================================="
echo "Summary"
echo "========================================="
echo "Total modules tested: $TOTAL"
echo "Successful: $SUCCESS"
echo "Failed: $FAILED"

if [ $FAILED -gt 0 ]; then
    echo ""
    echo "Failed modules:"
    for mod in "${FAILED_MODULES[@]}"; do
        echo "  - $mod"
    done
    exit 1
else
    echo ""
    echo "✓ All modules passed dry-run validation!"
    exit 0
fi
