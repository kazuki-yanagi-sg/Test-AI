import webrtcvad
import numpy as np
import base64
from typing import Optional

class VADService:
    def __init__(self, mode: int = 3, sample_rate: int = 16000):
        self.vad = webrtcvad.Vad(mode)
        self.sample_rate = sample_rate
        self.frame_duration = 30  # ms
        self.frame_size = int(self.sample_rate * self.frame_duration / 1000) * 2
    
    def is_speech(self, audio_bytes: bytes) -> bool:
        try:
            return self.vad.is_speech(audio_bytes, self.sample_rate)
        except Exception:
            return False
    
    def process_audio_chunk(self, audio_base64: str) -> Optional[dict]:
        try:
            audio_bytes = base64.b64decode(audio_base64)
            
            if len(audio_bytes) < self.frame_size:
                audio_bytes = audio_bytes.ljust(self.frame_size, b'\x00')
            elif len(audio_bytes) > self.frame_size:
                audio_bytes = audio_bytes[:self.frame_size]
            
            is_speech = self.is_speech(audio_bytes)
            
            return {
                "is_speech": is_speech,
                "audio_length": len(audio_bytes),
                "frame_size": self.frame_size
            }
        except Exception as e:
            return {
                "error": str(e),
                "is_speech": False
            }