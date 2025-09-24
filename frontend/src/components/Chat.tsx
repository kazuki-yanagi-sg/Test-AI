'use client'

import React, { useState, useEffect, useRef, useCallback } from 'react'
import { Message, WebSocketMessage } from '@/types'
import { MessageDisplay } from './MessageDisplay'
import { MessageInput } from './MessageInput'
import { useWebSocket } from '@/hooks/useWebSocket'
import { useSpeechRecognition } from '@/hooks/useSpeechRecognition'

export const Chat: React.FC = () => {
  const [messages, setMessages] = useState<Message[]>([])
  const [streamingMessage, setStreamingMessage] = useState<string>('')
  const messagesEndRef = useRef<HTMLDivElement>(null)
  
  const { isConnected, lastMessage, sendMessage } = useWebSocket('ws://localhost:8000/ws')
  
  const handleSpeechResult = useCallback((transcript: string) => {
    console.log('Speech recognized:', transcript)
    if (transcript.trim()) {
      const newMessage: Message = {
        id: Date.now().toString(),
        type: 'text',
        content: transcript,
        sender: 'user',
        timestamp: new Date()
      }
      setMessages(prev => [...prev, newMessage])
      
      sendMessage({
        type: 'text',
        content: transcript
      })
    }
  }, [sendMessage])
  
  const { 
    isListening, 
    transcript, 
    interimTranscript, 
    start: startRecognition, 
    stop: stopRecognition 
  } = useSpeechRecognition({
    onResult: handleSpeechResult,
    onError: (error) => {
      console.error('Speech recognition error:', error)
      const errorMessage: Message = {
        id: Date.now().toString(),
        type: 'system',
        content: `音声認識エラー: ${error}`,
        sender: 'system',
        timestamp: new Date()
      }
      setMessages(prev => [...prev, errorMessage])
    },
    lang: 'ja-JP'
  })
  
  const toggleRecording = useCallback(() => {
    if (isListening) {
      stopRecognition()
    } else {
      startRecognition()
    }
  }, [isListening, startRecognition, stopRecognition])
  
  useEffect(() => {
    if (!lastMessage) return
    
    switch (lastMessage.type) {
      case 'stream_start':
        setStreamingMessage('')
        break
        
      case 'stream_chunk':
        setStreamingMessage(prev => prev + (lastMessage.content || ''))
        break
        
      case 'stream_end':
        const newAssistantMessage: Message = {
          id: Date.now().toString(),
          type: 'text',
          content: lastMessage.content || streamingMessage,
          sender: 'assistant',
          timestamp: new Date()
        }
        setMessages(prev => [...prev, newAssistantMessage])
        setStreamingMessage('')
        break
        
      case 'system':
        const systemMessage: Message = {
          id: Date.now().toString(),
          type: 'system',
          content: lastMessage.content || '',
          sender: 'system',
          timestamp: new Date()
        }
        setMessages(prev => [...prev, systemMessage])
        break
        
      case 'error':
        const errorMessage: Message = {
          id: Date.now().toString(),
          type: 'system',
          content: `エラー: ${lastMessage.content || '不明なエラーが発生しました'}`,
          sender: 'system',
          timestamp: new Date()
        }
        setMessages(prev => [...prev, errorMessage])
        setStreamingMessage('')
        console.error('Server error:', lastMessage.content)
        break
        
    }
  }, [lastMessage, streamingMessage])
  
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, streamingMessage])
  
  const handleSendMessage = (text: string) => {
    const newMessage: Message = {
      id: Date.now().toString(),
      type: 'text',
      content: text,
      sender: 'user',
      timestamp: new Date()
    }
    setMessages(prev => [...prev, newMessage])
    
    sendMessage({
      type: 'text',
      content: text
    })
  }
  
  const handleReset = () => {
    sendMessage({ type: 'reset' })
    setMessages([])
    setStreamingMessage('')
  }
  
  return (
    <div className="flex flex-col h-screen max-w-4xl mx-auto">
      <div className="flex items-center justify-between p-4 border-b bg-white">
        <h1 className="text-2xl font-bold">AI Chat with Voice</h1>
        <div className="flex items-center gap-2">
          <div className={`w-3 h-3 rounded-full ${isConnected ? 'bg-green-500' : 'bg-red-500'}`} />
          <span className="text-sm text-gray-600">
            {isConnected ? '接続済み' : '未接続'}
          </span>
        </div>
      </div>
      
      <div className="flex-1 overflow-y-auto p-4 bg-gray-50">
        {messages.map(message => (
          <MessageDisplay key={message.id} message={message} />
        ))}
        
        {streamingMessage && (
          <div className="flex justify-start mb-4">
            <div className="max-w-xs lg:max-w-md px-4 py-2 rounded-lg bg-gray-300 text-black">
              <p className="text-sm">{streamingMessage}</p>
              <span className="inline-block w-2 h-4 bg-gray-600 animate-pulse ml-1" />
            </div>
          </div>
        )}
        
        {(interimTranscript || transcript) && (
          <div className="flex justify-end mb-4">
            <div className="max-w-xs lg:max-w-md px-4 py-2 rounded-lg bg-blue-100 text-black">
              <p className="text-sm italic">
                {interimTranscript || transcript}
                {interimTranscript && <span className="inline-block w-2 h-4 bg-blue-400 animate-pulse ml-1" />}
              </p>
            </div>
          </div>
        )}
        
        <div ref={messagesEndRef} />
      </div>
      
      <MessageInput
        onSendMessage={handleSendMessage}
        onStartRecording={toggleRecording}
        onStopRecording={toggleRecording}
        onReset={handleReset}
        isRecording={isListening}
        isConnected={isConnected}
      />
    </div>
  )
}