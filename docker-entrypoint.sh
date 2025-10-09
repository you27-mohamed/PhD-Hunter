#!/bin/bash
set -e

# Docker entrypoint script for PhD-Hunter
# GPL-3.0 Licensed

echo "🎓 PhD-Hunter v1.0.0"
echo "📄 Licensed under GPL-3.0"
echo "🙏 Attribution: joeyism/linkedin_scraper, Aghababaei/PhD-Seeker"
echo ""

# Set Chrome options for headless operation
export CHROME_OPTIONS="${CHROME_OPTIONS:---headless --no-sandbox --disable-dev-shm-usage --disable-gpu}"

# Create output directories if they don't exist
mkdir -p "${OUTPUT_DIR:-/app/output}"
mkdir -p "${LOG_DIR:-/app/logs}"

# Function to handle shutdown gracefully
cleanup() {
    echo "🛑 Shutting down gracefully..."
    # Kill any background processes
    jobs -p | xargs -r kill
    exit 0
}

# Set up signal handlers
trap cleanup SIGTERM SIGINT

# Check if Chrome is available
if ! command -v google-chrome &> /dev/null; then
    echo "❌ Google Chrome not found. Please install Chrome for LinkedIn functionality."
    exit 1
fi

# Check if ChromeDriver is available
if ! command -v chromedriver &> /dev/null; then
    echo "❌ ChromeDriver not found. Please install ChromeDriver for LinkedIn functionality."
    exit 1
fi

# Validate Python environment
python -c "
import sys
print(f'🐍 Python {sys.version}')

try:
    import phd_hunter
    print('✅ PhD-Hunter package loaded successfully')
except ImportError as e:
    print(f'❌ Failed to import package: {e}')
    sys.exit(1)

# Check required dependencies
required_packages = [
    'selenium', 'beautifulsoup4', 'requests', 'pandas', 'rich'
]

missing_packages = []
for package in required_packages:
    try:
        __import__(package.replace('-', '_'))
    except ImportError:
        missing_packages.append(package)

if missing_packages:
    print(f'❌ Missing required packages: {missing_packages}')
    sys.exit(1)
else:
    print('✅ All required dependencies available')
"

# If no arguments provided, show help
if [ $# -eq 0 ]; then
    echo "💡 No arguments provided. Showing help:"
    echo ""
fi

# Execute the command
echo "🚀 Running: $@"
echo ""

exec "$@"