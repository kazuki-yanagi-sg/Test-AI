import React from 'react'
import { Message } from '@/types'

interface MessageDisplayProps {
  message: Message
}

export const MessageDisplay: React.FC<MessageDisplayProps> = ({ message }) => {
  const isUser = message.sender === 'user'
  
  return (
    <div className={`flex ${isUser ? 'justify-end' : 'justify-start'} mb-4`}>
      <div
        className={`max-w-xs lg:max-w-md px-4 py-2 rounded-lg ${
          isUser
            ? 'bg-blue-500 text-white'
            : message.sender === 'system'
            ? 'bg-gray-200 text-gray-700'
            : 'bg-gray-300 text-black'
        }`}
      >
        <p className="text-sm">{message.content}</p>
        <p className="text-xs opacity-70 mt-1">
          {new Date(message.timestamp).toLocaleTimeString()}
        </p>
      </div>
    </div>
  )
}