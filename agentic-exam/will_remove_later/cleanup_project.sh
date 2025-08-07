#!/bin/bash
# Project Cleanup Script
# Run this to clean up unnecessary files

echo "🧹 Starting project cleanup..."

# Keep only the essential test file
echo "📋 Keeping comprehensive_system_test.py, removing others..."
find . -name "*test*.py" -not -name "comprehensive_system_test.py" -not -path "./backend/*" -delete

# Remove archive folder  
echo "📦 Removing archive folder..."
rm -rf ./archive

# Remove temporary files
echo "🗑️ Removing temporary files..."
rm -rf ./__pycache__
find . -name "*.pyc" -delete
find . -name "__pycache__" -type d -exec rm -rf {} +
rm -rf ./temp
rm -rf ./workflow_checkpoints

# Remove specific cleanup files
echo "🗑️ Removing specific unwanted files..."
rm -f day*_test.py
rm -f system_readiness_test.py
rm -f ultimate_system_test.py
rm -f final_verification.py
rm -f complete_integration_test.py
rm -f test_fixed_implementation.py
rm -f day*_compatibility_fix.py

echo "✅ Cleanup complete!"
echo "📊 Checking new size..."
du -sh .
echo "📁 Files remaining:"
find . -type f | wc -l
