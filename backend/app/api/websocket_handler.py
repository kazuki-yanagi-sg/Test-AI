from fastapi import WebSocket, WebSocketDisconnect
import json
import asyncio
import traceback
from typing import Dict
from app.services.openai_service import OpenAIService
from app.services.vad_service import VADService
from app.models.message import Message
from app.logger import logger

class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
        self.openai_services: Dict[str, OpenAIService] = {}
        self.vad_services: Dict[str, VADService] = {}

    async def connect(self, websocket: WebSocket, client_id: str):
        try:
            await websocket.accept()
            self.active_connections[client_id] = websocket
            
            try:
                self.openai_services[client_id] = OpenAIService()
                logger.info(f"OpenAI service initialized for client {client_id}")
            except Exception as e:
                logger.error(f"Failed to initialize OpenAI service for {client_id}: {e}")
                await websocket.send_json({
                    "type": "error",
                    "content": f"Failed to initialize AI service: {str(e)}"
                })
                raise
            
            self.vad_services[client_id] = VADService()
            logger.info(f"Client {client_id} fully connected")
        except Exception as e:
            logger.error(f"Connection failed for {client_id}: {e}")
            raise

    def disconnect(self, client_id: str):
        logger.info(f"Disconnecting client {client_id}")
        if client_id in self.active_connections:
            del self.active_connections[client_id]
        if client_id in self.openai_services:
            del self.openai_services[client_id]
        if client_id in self.vad_services:
            del self.vad_services[client_id]
        logger.info(f"Client {client_id} disconnected successfully")

    async def send_message(self, message: dict, client_id: str):
        if client_id in self.active_connections:
            try:
                await self.active_connections[client_id].send_json(message)
                logger.debug(f"Sent message to {client_id}: {message.get('type')}")
            except Exception as e:
                logger.error(f"Failed to send message to {client_id}: {e}")
                raise

    async def handle_text_message(self, message: str, client_id: str):
        try:
            if client_id not in self.openai_services:
                logger.error(f"No OpenAI service for client {client_id}")
                await self.send_message({
                    "type": "error",
                    "content": "Service not initialized"
                }, client_id)
                return
            
            openai_service = self.openai_services[client_id]
            logger.info(f"Processing text message from {client_id}")
            
            await self.send_message({
                "type": "stream_start",
                "sender": "assistant"
            }, client_id)
            
            full_response = ""
            error_occurred = False
            
            async for chunk in openai_service.get_chat_response(message):
                if chunk.startswith("Error:"):
                    error_occurred = True
                    logger.error(f"Error in OpenAI response: {chunk}")
                
                full_response += chunk
                await self.send_message({
                    "type": "stream_chunk",
                    "content": chunk,
                    "sender": "assistant"
                }, client_id)
            
            await self.send_message({
                "type": "stream_end",
                "content": full_response,
                "sender": "assistant"
            }, client_id)
            
            if not error_occurred:
                logger.info(f"Successfully processed message for {client_id}")
                
        except Exception as e:
            logger.error(f"Error handling text message for {client_id}: {e}")
            logger.error(f"Traceback: {traceback.format_exc()}")
            await self.send_message({
                "type": "error",
                "content": f"Failed to process message: {str(e)}"
            }, client_id)
    
    async def handle_audio_message(self, audio_data: str, client_id: str):
        vad_service = self.vad_services[client_id]
        
        result = vad_service.process_audio_chunk(audio_data)
        
        await self.send_message({
            "type": "vad_result",
            "data": result
        }, client_id)
        
        if result and result.get("is_speech"):
            await self.send_message({
                "type": "speech_detected",
                "message": "Speech detected in audio"
            }, client_id)

manager = ConnectionManager()