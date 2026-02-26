#!/bin/bash

# Build Verification Script
# This script verifies that all components are properly built

echo "🔍 WoundWatch AI - Build Verification"
echo "======================================"
echo ""

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if Docker is running
echo "Checking Docker..."
if ! docker info > /dev/null 2>&1; then
    echo -e "${RED}❌ Docker is not running${NC}"
    exit 1
fi
echo -e "${GREEN}✅ Docker is running${NC}"
echo ""

# Check if docker-compose is available
echo "Checking Docker Compose..."
if ! docker-compose version > /dev/null 2>&1; then
    echo -e "${RED}❌ docker-compose not found${NC}"
    exit 1
fi
echo -e "${GREEN}✅ Docker Compose available${NC}"
echo ""

# Check required files
echo "Checking project structure..."
REQUIRED_FILES=(
    "infra/docker-compose.yml"
    "services/api/main.py"
    "services/api/Dockerfile"
    "services/inference/main.py"
    "services/inference/Dockerfile"
    "services/worker/worker.py"
    "services/worker/Dockerfile"
    "apps/clinician-web/package.json"
    "apps/clinician-web/Dockerfile"
)

for file in "${REQUIRED_FILES[@]}"; do
    if [ -f "$file" ]; then
        echo -e "${GREEN}✅ $file${NC}"
    else
        echo -e "${RED}❌ $file missing${NC}"
    fi
done
echo ""

# Check if services can be built
echo "Testing Docker builds..."
cd infra

echo "Building API service..."
if docker-compose build api > /dev/null 2>&1; then
    echo -e "${GREEN}✅ API service builds successfully${NC}"
else
    echo -e "${RED}❌ API service build failed${NC}"
fi

echo "Building Inference service..."
if docker-compose build inference > /dev/null 2>&1; then
    echo -e "${GREEN}✅ Inference service builds successfully${NC}"
else
    echo -e "${RED}❌ Inference service build failed${NC}"
fi

echo "Building Worker service..."
if docker-compose build worker > /dev/null 2>&1; then
    echo -e "${GREEN}✅ Worker service builds successfully${NC}"
else
    echo -e "${RED}❌ Worker service build failed${NC}"
fi

echo "Building Web service..."
if docker-compose build web > /dev/null 2>&1; then
    echo -e "${GREEN}✅ Web service builds successfully${NC}"
else
    echo -e "${RED}❌ Web service build failed${NC}"
fi

echo ""
echo "======================================"
echo -e "${GREEN}Build verification complete!${NC}"
echo ""
echo "To start all services, run:"
echo "  cd infra && docker-compose up -d"
echo ""
