import React, { useState } from 'react'
import { Send, Mic, MicOff, RotateCcw } from 'lucide-react'

interface MessageInputProps {
  onSendMessage: (message: string) => void
  onStartRecording: () => void
  onStopRecording: () => void
  onReset: () => void
  isRecording: boolean
  isConnected: boolean
}

export const MessageInput: React.FC<MessageInputProps> = ({
  onSendMessage,
  onStartRecording,
  onStopRecording,
  onReset,
  isRecording,
  isConnected
}) => {
  const [input, setInput] = useState('')

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    if (input.trim() && isConnected) {
      onSendMessage(input)
      setInput('')
    }
  }

  const toggleRecording = () => {
    if (isRecording) {
      onStopRecording()
    } else {
      onStartRecording()
    }
  }

  return (
    <form onSubmit={handleSubmit} className="flex items-center gap-2 p-4 border-t bg-white">
      <input
        type="text"
        value={input}
        onChange={(e) => setInput(e.target.value)}
        placeholder={isConnected ? "メッセージを入力..." : "接続中..."}
        disabled={!isConnected}
        className="flex-1 px-4 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:bg-gray-100"
      />
      
      <button
        type="button"
        onClick={toggleRecording}
        disabled={!isConnected}
        className={`p-2 rounded-lg transition-colors ${
          isRecording 
            ? 'bg-red-500 hover:bg-red-600 text-white' 
            : 'bg-gray-200 hover:bg-gray-300 text-gray-700'
        } disabled:opacity-50 disabled:cursor-not-allowed`}
      >
        {isRecording ? <MicOff size={20} /> : <Mic size={20} />}
      </button>
      
      <button
        type="submit"
        disabled={!isConnected || !input.trim()}
        className="p-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
      >
        <Send size={20} />
      </button>
      
      <button
        type="button"
        onClick={onReset}
        disabled={!isConnected}
        className="p-2 bg-gray-200 text-gray-700 rounded-lg hover:bg-gray-300 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
      >
        <RotateCcw size={20} />
      </button>
    </form>
  )
}