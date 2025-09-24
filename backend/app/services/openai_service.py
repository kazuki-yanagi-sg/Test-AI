import openai
from typing import List, Dict, AsyncGenerator, Optional
import json
import traceback
from app.config import config
from app.logger import logger

class OpenAIService:
    def __init__(self):
        if not config.OPENAI_API_KEY:
            logger.error("OpenAI API key is not configured!")
            raise ValueError("OpenAI API key is required")
        
        try:
            self.client = openai.AsyncOpenAI(api_key=config.OPENAI_API_KEY)
            logger.info("OpenAI client initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize OpenAI client: {e}")
            raise
        
        self.conversation_history: List[Dict] = []
    
    def add_message(self, role: str, content: str):
        self.conversation_history.append({"role": role, "content": content})
        if len(self.conversation_history) > 20:
            self.conversation_history = self.conversation_history[-20:]
    
    async def get_chat_response(self, message: str) -> AsyncGenerator[str, None]:
        self.add_message("user", message)
        logger.debug(f"Processing message: {message[:100]}...")
        
        try:
            logger.debug(f"Sending request to OpenAI with {len(self.conversation_history)} messages in history")
            
            stream = await self.client.chat.completions.create(
                model=config.OPENAI_MODEL,
                messages=[
                    {"role": "system", "content": "You are a helpful assistant in a voice conversation. Keep responses concise and natural."},
                    *self.conversation_history
                ],
                stream=True,
                temperature=config.TEMPERATURE,
                max_tokens=config.MAX_TOKENS
            )
            
            logger.info("OpenAI stream started successfully")
            full_response = ""
            
            async for chunk in stream:
                if chunk.choices[0].delta.content:
                    content = chunk.choices[0].delta.content
                    full_response += content
                    yield content
            
            self.add_message("assistant", full_response)
            logger.info(f"OpenAI response completed. Length: {len(full_response)} chars")
            
        except openai.APIError as e:
            error_msg = f"OpenAI API Error: {e}"
            logger.error(error_msg)
            logger.error(f"API Error Details: status={e.status_code}, message={e.message}")
            yield f"Error: OpenAI API issue - {e.message}"
            
        except openai.AuthenticationError as e:
            error_msg = "OpenAI Authentication Error - Check your API key"
            logger.error(f"{error_msg}: {e}")
            yield f"Error: {error_msg}"
            
        except openai.RateLimitError as e:
            error_msg = "OpenAI Rate Limit exceeded"
            logger.error(f"{error_msg}: {e}")
            yield f"Error: {error_msg} - Please try again later"
            
        except Exception as e:
            error_msg = f"Unexpected error in OpenAI service: {str(e)}"
            logger.error(error_msg)
            logger.error(f"Traceback: {traceback.format_exc()}")
            yield f"Error: {str(e)}"
    
    def reset_conversation(self):
        self.conversation_history = []