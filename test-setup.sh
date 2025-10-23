#!/bin/bash

# Document Management System Setup Test Script
# This script tests basic functionality of the DMS Docker environment

echo "🚀 Testing Document Management System Setup..."

# Check if Docker and Docker Compose are installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

echo "✅ Docker and Docker Compose are installed"

# Check if docker-compose.yml exists
if [ ! -f "docker-compose.yml" ]; then
    echo "❌ docker-compose.yml not found in current directory"
    exit 1
fi

echo "✅ docker-compose.yml found"

# Check if required directories exist
if [ ! -d "dms/frontend" ]; then
    echo "❌ Frontend directory not found"
    exit 1
fi

if [ ! -d "dms/backend" ]; then
    echo "❌ Backend directory not found"
    exit 1
fi

echo "✅ Required directories exist"

# Check if Dockerfiles exist
if [ ! -f "dms/frontend/Dockerfile" ]; then
    echo "❌ Frontend Dockerfile not found"
    exit 1
fi

if [ ! -f "dms/backend/Dockerfile" ]; then
    echo "❌ Backend Dockerfile not found"
    exit 1
fi

echo "✅ Dockerfiles exist"

# Check if environment example exists
if [ ! -f ".env.example" ]; then
    echo "❌ .env.example file not found"
    exit 1
fi

echo "✅ Environment template exists"

# Validate docker-compose.yml syntax
if ! docker-compose config > /dev/null 2>&1; then
    echo "❌ docker-compose.yml has syntax errors"
    exit 1
fi

echo "✅ docker-compose.yml syntax is valid"

# Check if services are defined correctly
services=("frontend" "backend" "worker" "database" "cache")
for service in "${services[@]}"; do
    if ! docker-compose config | grep -q "name: dms-$service"; then
        echo "⚠️  Service $service may not be properly configured"
    else
        echo "✅ Service $service is configured"
    fi
done

echo ""
echo "🎉 Basic setup validation complete!"
echo ""
echo "Next steps:"
echo "1. Copy .env.example to .env and configure your environment"
echo "2. Run 'docker-compose up --build -d' to start all services"
echo "3. Check 'docker-compose ps' to verify services are running"
echo "4. Visit http://localhost:8000 for the frontend"
echo "5. Visit http://localhost:8001/docs for API documentation"
echo ""
echo "For detailed commands, see README.md"