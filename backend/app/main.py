from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uuid
import json
import traceback
from app.config import config
from app.api.websocket_handler import manager
from app.logger import logger

app = FastAPI(title="AI Chat with WebSocket and VAD", debug=True)

app.add_middleware(
    CORSMiddleware,
    allow_origins=config.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup_event():
    logger.info("="*50)
    logger.info("Application starting up...")
    logger.info(f"Debug Mode: {config.DEBUG}")
    logger.info(f"Log Level: {config.LOG_LEVEL}")
    logger.info(f"Server: {config.HOST}:{config.PORT}")
    logger.info(f"CORS Origins: {config.CORS_ORIGINS}")
    logger.info(f"OpenAI Model: {config.OPENAI_MODEL}")
    logger.info(f"Max Tokens: {config.MAX_TOKENS}")
    logger.info(f"Temperature: {config.TEMPERATURE}")
    
    # Validate configuration
    is_valid, errors = config.validate()
    if not is_valid:
        logger.error("Configuration validation failed:")
        for error in errors:
            logger.error(f"  - {error}")
        logger.error("Please check your .env file and environment variables")
    else:
        logger.info("Configuration validated successfully")
        logger.info(f"OpenAI API Key: {'***' + config.OPENAI_API_KEY[-4:] if config.OPENAI_API_KEY else 'Not Set'}")
    
    logger.info("="*50)

@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    logger.error(f"Unhandled exception: {exc}")
    logger.error(f"Traceback: {traceback.format_exc()}")
    return JSONResponse(
        status_code=500,
        content={"detail": str(exc), "type": type(exc).__name__}
    )

@app.get("/")
async def root():
    logger.debug("Root endpoint accessed")
    return {"message": "AI Chat Server with WebSocket and VAD support"}

@app.get("/health")
async def health_check():
    logger.debug("Health check endpoint accessed")
    try:
        has_openai_key = bool(config.OPENAI_API_KEY)
        return {
            "status": "healthy",
            "openai_configured": has_openai_key,
            "cors_origins": config.CORS_ORIGINS
        }
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    client_id = str(uuid.uuid4())
    logger.info(f"WebSocket connection attempt from client: {client_id}")
    
    try:
        await manager.connect(websocket, client_id)
        logger.info(f"Client {client_id} connected successfully")
        
        while True:
            data = await websocket.receive_text()
            logger.debug(f"Received from {client_id}: {data[:100]}...")
            
            try:
                message = json.loads(data)
                message_type = message.get("type")
                logger.debug(f"Message type from {client_id}: {message_type}")
                
                if message_type == "text":
                    content = message.get("content", "")
                    logger.info(f"Text message from {client_id}: {content[:50]}...")
                    await manager.handle_text_message(content, client_id)
                    
                elif message_type == "audio":
                    logger.debug(f"Audio message from {client_id}")
                    audio_data = message.get("audio_data", "")
                    await manager.handle_audio_message(audio_data, client_id)
                    
                elif message_type == "reset":
                    logger.info(f"Reset conversation for {client_id}")
                    manager.openai_services[client_id].reset_conversation()
                    await manager.send_message({
                        "type": "system",
                        "content": "Conversation reset"
                    }, client_id)
                else:
                    logger.warning(f"Unknown message type from {client_id}: {message_type}")
                    
            except json.JSONDecodeError as e:
                logger.error(f"JSON decode error from {client_id}: {e}")
                await manager.send_message({
                    "type": "error",
                    "content": "Invalid JSON format"
                }, client_id)
            except KeyError as e:
                logger.error(f"Missing required field from {client_id}: {e}")
                await manager.send_message({
                    "type": "error",
                    "content": f"Missing required field: {e}"
                }, client_id)
                
    except WebSocketDisconnect:
        logger.info(f"Client {client_id} disconnected")
        manager.disconnect(client_id)
    except Exception as e:
        logger.error(f"WebSocket error for client {client_id}: {e}")
        logger.error(f"Traceback: {traceback.format_exc()}")
        try:
            await manager.send_message({
                "type": "error",
                "content": f"Server error: {str(e)}"
            }, client_id)
        except:
            pass
        manager.disconnect(client_id)