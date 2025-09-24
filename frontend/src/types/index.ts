export interface Message {
  id: string
  type: 'text' | 'audio' | 'system'
  content: string
  sender: 'user' | 'assistant' | 'system'
  timestamp: Date
}

export interface WebSocketMessage {
  type: 'text' | 'audio' | 'reset' | 'stream_start' | 'stream_chunk' | 'stream_end' | 'vad_result' | 'speech_detected' | 'system' | 'error'
  content?: string
  audio_data?: string
  sender?: 'user' | 'assistant' | 'system'
  data?: any
  message?: string
}