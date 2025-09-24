from pydantic import BaseModel
from typing import Optional, Literal
from datetime import datetime

class Message(BaseModel):
    type: Literal["text", "audio", "system"]
    content: str
    timestamp: datetime = datetime.now()
    sender: Literal["user", "assistant", "system"]
    metadata: Optional[dict] = None
    
class AudioMessage(BaseModel):
    audio_data: str  # Base64 encoded audio
    sample_rate: int = 16000
    format: str = "wav"