#!/bin/bash

echo "======================================"
echo "System Health Check"
echo "======================================"
echo ""

# Check if backend is running
echo "[1] Checking backend container..."
if docker-compose ps backend | grep -q "Up"; then
    echo "✓ Backend container is running"
else
    echo "✗ Backend container is not running"
    echo "  Run: docker-compose up -d backend"
fi

# Check if frontend is running
echo ""
echo "[2] Checking frontend container..."
if docker-compose ps frontend | grep -q "Up"; then
    echo "✓ Frontend container is running"
else
    echo "✗ Frontend container is not running"
    echo "  Run: docker-compose up -d frontend"
fi

# Check backend health endpoint
echo ""
echo "[3] Checking backend health endpoint..."
response=$(curl -s http://localhost:8000/health || echo "failed")
if [[ "$response" == *"healthy"* ]]; then
    echo "✓ Backend is healthy"
    echo "  Response: $response"
else
    echo "✗ Backend health check failed"
    echo "  Check logs: docker-compose logs backend"
fi

# Check if OpenAI key is configured
echo ""
echo "[4] Checking OpenAI configuration..."
if [[ "$response" == *"\"openai_configured\":true"* ]]; then
    echo "✓ OpenAI API key is configured"
elif [[ "$response" == *"\"openai_configured\":false"* ]]; then
    echo "✗ OpenAI API key is NOT configured"
    echo "  Add your key to backend/.env file"
else
    echo "? Could not determine OpenAI configuration status"
fi

# Check frontend
echo ""
echo "[5] Checking frontend..."
frontend_response=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:3000 || echo "failed")
if [[ "$frontend_response" == "200" ]]; then
    echo "✓ Frontend is accessible"
else
    echo "✗ Frontend is not accessible (HTTP: $frontend_response)"
    echo "  Check logs: docker-compose logs frontend"
fi

# Show recent backend logs
echo ""
echo "======================================"
echo "Recent Backend Logs (last 10 lines):"
echo "======================================"
docker-compose logs --tail=10 backend 2>/dev/null || echo "Could not retrieve logs"

echo ""
echo "======================================"
echo "Troubleshooting Commands:"
echo "======================================"
echo "• View all backend logs:  docker-compose logs backend"
echo "• View all frontend logs: docker-compose logs frontend"
echo "• Follow logs in real-time: docker-compose logs -f"
echo "• Restart services: docker-compose restart"
echo "• Stop services: docker-compose down"
echo "• Start services: docker-compose up -d"