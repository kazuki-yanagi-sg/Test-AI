#!/bin/bash

echo "======================================"
echo "AI Chat System Startup Script"
echo "======================================"
echo ""

# Check if .env exists
if [ ! -f backend/.env ]; then
    echo "Creating .env file from template..."
    cp backend/.env.example backend/.env
    echo "✓ Created backend/.env"
    echo ""
    echo "⚠️  IMPORTANT: Please edit backend/.env and add your OpenAI API key"
    echo "   Then run this script again."
    exit 1
fi

# Check if OpenAI key is set
if grep -q "OPENAI_API_KEY=your_openai_api_key_here" backend/.env; then
    echo "⚠️  WARNING: OpenAI API key is not configured!"
    echo "   Please edit backend/.env and add your actual API key"
    echo ""
    read -p "Do you want to continue anyway? (y/n) " -n 1 -r
    echo ""
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# Start services
echo "Starting services..."
docker-compose up -d

# Wait for services to start
echo ""
echo "Waiting for services to start..."
sleep 5

# Check health
echo ""
./check_health.sh

echo ""
echo "======================================"
echo "System is starting up!"
echo "======================================"
echo ""
echo "• Frontend: http://localhost:3000"
echo "• Backend API: http://localhost:8000"
echo "• Backend Health: http://localhost:8000/health"
echo ""
echo "Commands:"
echo "• View logs: docker-compose logs -f"
echo "• Stop system: docker-compose down"
echo "• Test connection: python test_connection.py"
echo ""