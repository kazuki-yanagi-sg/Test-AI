import { useEffect, useRef, useState, useCallback } from 'react'

interface SpeechRecognitionOptions {
  onResult?: (transcript: string) => void
  onError?: (error: string) => void
  continuous?: boolean
  interimResults?: boolean
  lang?: string
}

declare global {
  interface Window {
    webkitSpeechRecognition: any
    SpeechRecognition: any
  }
}

export const useSpeechRecognition = (options: SpeechRecognitionOptions = {}) => {
  const [isListening, setIsListening] = useState(false)
  const [transcript, setTranscript] = useState('')
  const [interimTranscript, setInterimTranscript] = useState('')
  const recognitionRef = useRef<any>(null)

  useEffect(() => {
    if (!('webkitSpeechRecognition' in window) && !('SpeechRecognition' in window)) {
      console.error('Speech recognition not supported')
      options.onError?.('Speech recognition not supported in this browser')
      return
    }

    const SpeechRecognition = window.webkitSpeechRecognition || window.SpeechRecognition
    const recognition = new SpeechRecognition()
    
    recognition.continuous = options.continuous ?? true
    recognition.interimResults = options.interimResults ?? true
    recognition.lang = options.lang ?? 'ja-JP'
    
    recognition.onstart = () => {
      console.log('Speech recognition started')
      setIsListening(true)
    }
    
    recognition.onend = () => {
      console.log('Speech recognition ended')
      setIsListening(false)
    }
    
    recognition.onerror = (event: any) => {
      console.error('Speech recognition error:', event.error)
      options.onError?.(event.error)
      setIsListening(false)
    }
    
    recognition.onresult = (event: any) => {
      let interimText = ''
      let finalText = ''
      
      for (let i = event.resultIndex; i < event.results.length; i++) {
        const result = event.results[i]
        if (result.isFinal) {
          finalText += result[0].transcript
        } else {
          interimText += result[0].transcript
        }
      }
      
      if (finalText) {
        const newTranscript = transcript + finalText
        setTranscript(newTranscript)
        setInterimTranscript('')
        options.onResult?.(finalText)
      } else {
        setInterimTranscript(interimText)
      }
    }
    
    recognitionRef.current = recognition
    
    return () => {
      if (recognitionRef.current && isListening) {
        recognitionRef.current.stop()
      }
    }
  }, [options.continuous, options.interimResults, options.lang])

  const start = useCallback(() => {
    if (recognitionRef.current && !isListening) {
      try {
        recognitionRef.current.start()
        setTranscript('')
        setInterimTranscript('')
      } catch (error) {
        console.error('Failed to start recognition:', error)
      }
    }
  }, [isListening])

  const stop = useCallback(() => {
    if (recognitionRef.current && isListening) {
      recognitionRef.current.stop()
    }
  }, [isListening])

  const reset = useCallback(() => {
    setTranscript('')
    setInterimTranscript('')
  }, [])

  return {
    isListening,
    transcript,
    interimTranscript,
    start,
    stop,
    reset
  }
}