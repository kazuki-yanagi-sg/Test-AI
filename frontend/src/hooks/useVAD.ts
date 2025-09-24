import { useEffect, useRef, useState, useCallback } from 'react'

declare global {
  interface Window {
    vad: any;
  }
}

interface VADOptions {
  onSpeechStart?: () => void;
  onSpeechEnd?: (audio: Float32Array) => void;
  onVADMisfire?: () => void;
}

export const useVAD = (options: VADOptions = {}) => {
  const [isListening, setIsListening] = useState(false)
  const [isInitialized, setIsInitialized] = useState(false)
  const vadRef = useRef<any>(null)

  const initialize = useCallback(async () => {
    if (!window.vad) {
      console.error('VAD library not loaded')
      return
    }

    try {
      const myvad = await window.vad.MicVAD.new({
        onSpeechStart: () => {
          console.log('Speech started')
          options.onSpeechStart?.()
        },
        onSpeechEnd: (audio: Float32Array) => {
          console.log('Speech ended, audio length:', audio.length)
          options.onSpeechEnd?.(audio)
        },
        onVADMisfire: () => {
          console.log('VAD misfire')
          options.onVADMisfire?.()
        },
        positiveSpeechThreshold: 0.8,
        negativeSpeechThreshold: 0.8 - 0.15,
        minSpeechFrames: 5,
        preSpeechPadFrames: 10,
        redemptionFrames: 10,
      })

      vadRef.current = myvad
      setIsInitialized(true)
    } catch (error) {
      console.error('Failed to initialize VAD:', error)
    }
  }, [options])

  const start = useCallback(async () => {
    if (!vadRef.current || isListening) return

    try {
      await vadRef.current.start()
      setIsListening(true)
      console.log('VAD started')
    } catch (error) {
      console.error('Failed to start VAD:', error)
    }
  }, [isListening])

  const pause = useCallback(() => {
    if (!vadRef.current || !isListening) return

    vadRef.current.pause()
    setIsListening(false)
    console.log('VAD paused')
  }, [isListening])

  const destroy = useCallback(() => {
    if (vadRef.current) {
      vadRef.current.destroy()
      vadRef.current = null
      setIsInitialized(false)
      setIsListening(false)
    }
  }, [])

  useEffect(() => {
    // Initialize on mount
    const timer = setTimeout(() => {
      initialize()
    }, 1000) // Wait for CDN scripts to load

    return () => {
      clearTimeout(timer)
      destroy()
    }
  }, [])

  return {
    isInitialized,
    isListening,
    initialize,
    start,
    pause,
    destroy
  }
}