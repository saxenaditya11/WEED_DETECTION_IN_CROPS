#!/usr/bin/env bash
# zip_project.sh — create a clean, shareable zip of the Weed Detection project
#
# Usage:  ./zip_project.sh
# Output: WeedDetection.zip  (in the parent directory)
#
# This excludes generated caches and output files while keeping all source code,
# models, test videos, and test images.
set -e

cd "$(dirname "$0")"
PROJECT_DIR="$(basename "$(pwd)")"

cd ..

echo "📦 Creating clean zip of '$PROJECT_DIR'..."
echo ""

zip -r "WeedDetection.zip" "$PROJECT_DIR/" \
  -x "$PROJECT_DIR/.venv/*"                  \
  -x "$PROJECT_DIR/venv/*"                   \
  -x "$PROJECT_DIR/__pycache__/*"            \
  -x "$PROJECT_DIR/.hf_cache/*"              \
  -x "$PROJECT_DIR/.DS_Store"                \
  -x "$PROJECT_DIR/*/.DS_Store"              \
  -x "$PROJECT_DIR/*/*/.DS_Store"            \
  -x "$PROJECT_DIR/static/output/*.mp4"      \
  -x "$PROJECT_DIR/static/output/*.jpg"      \
  -x "$PROJECT_DIR/static/output/*.avi"      \
  -x "$PROJECT_DIR/static/output/*.mov"      \
  -x "$PROJECT_DIR/static/output/*.png"      \
  -x "$PROJECT_DIR/runs/*"                   \
  -x "$PROJECT_DIR/*.engine"                 \
  -x "$PROJECT_DIR/.git/*"                   \
  -x "$PROJECT_DIR/*.zip"                    \
  -x "*.pyc"

echo ""
ZIP_SIZE=$(du -sh "WeedDetection.zip" | cut -f1)
echo "✅ Created WeedDetection.zip ($ZIP_SIZE)"
echo "   The zip contains all source code, models, test videos, and test images."
echo "   To use: unzip WeedDetection.zip && cd '$PROJECT_DIR' && ./run.sh"
