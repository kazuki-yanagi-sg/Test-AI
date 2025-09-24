#!/usr/bin/env python3
"""
WebSocket接続とエラーログのテストスクリプト
"""
import asyncio
import websockets
import json
import sys

async def test_websocket():
    uri = "ws://localhost:8000/ws"
    
    print("=" * 50)
    print("WebSocket Connection Test")
    print("=" * 50)
    
    try:
        async with websockets.connect(uri) as websocket:
            print(f"✓ Connected to {uri}")
            
            # Test 1: Send a text message
            print("\n[Test 1] Sending text message...")
            test_message = {
                "type": "text",
                "content": "Hello, this is a test message"
            }
            await websocket.send(json.dumps(test_message))
            print("✓ Message sent")
            
            # Receive response
            response_count = 0
            while True:
                try:
                    response = await asyncio.wait_for(websocket.recv(), timeout=5.0)
                    data = json.loads(response)
                    response_count += 1
                    
                    if data.get("type") == "stream_start":
                        print("✓ Stream started")
                    elif data.get("type") == "stream_chunk":
                        print(".", end="", flush=True)
                    elif data.get("type") == "stream_end":
                        print("\n✓ Stream completed")
                        print(f"Response: {data.get('content', '')[:100]}...")
                        break
                    elif data.get("type") == "error":
                        print(f"\n✗ Error: {data.get('content', 'Unknown error')}")
                        break
                        
                except asyncio.TimeoutError:
                    if response_count > 0:
                        break
                    print("\n✗ Timeout waiting for response")
                    break
            
            # Test 2: Send reset message
            print("\n[Test 2] Sending reset message...")
            reset_message = {"type": "reset"}
            await websocket.send(json.dumps(reset_message))
            
            response = await asyncio.wait_for(websocket.recv(), timeout=2.0)
            data = json.loads(response)
            if data.get("type") == "system":
                print(f"✓ Reset confirmed: {data.get('content')}")
            
            # Test 3: Send invalid message to trigger error
            print("\n[Test 3] Sending invalid message to test error handling...")
            invalid_message = {"invalid": "message"}
            await websocket.send(json.dumps(invalid_message))
            
            try:
                response = await asyncio.wait_for(websocket.recv(), timeout=2.0)
                data = json.loads(response)
                if data.get("type") == "error":
                    print(f"✓ Error handling works: {data.get('content')}")
            except:
                pass
            
            print("\n" + "=" * 50)
            print("All tests completed!")
            print("=" * 50)
            
    except ConnectionRefusedError:
        print("✗ Connection refused. Is the server running?")
        print("  Run: docker-compose up -d")
        sys.exit(1)
    except Exception as e:
        print(f"✗ Connection failed: {e}")
        print("\nPossible issues:")
        print("1. Server not running (run: docker-compose up -d)")
        print("2. Port 8000 is blocked")
        print("3. Check backend logs: docker-compose logs backend")
        sys.exit(1)

if __name__ == "__main__":
    print("Starting WebSocket test...")
    print("Make sure the server is running: docker-compose up -d")
    print("")
    asyncio.run(test_websocket())