import { useRef, useState, useCallback } from 'react'
import RecordRTC from 'recordrtc'

export const useAudioRecorder = (onDataAvailable: (audioData: string) => void) => {
  const [isRecording, setIsRecording] = useState(false)
  const recorderRef = useRef<RecordRTC | null>(null)
  const streamRef = useRef<MediaStream | null>(null)
  const intervalRef = useRef<NodeJS.Timeout | null>(null)

  const startRecording = useCallback(async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
      streamRef.current = stream
      
      const recorder = new RecordRTC(stream, {
        type: 'audio',
        mimeType: 'audio/wav',
        recorderType: RecordRTC.StereoAudioRecorder,
        numberOfAudioChannels: 1,
        desiredSampRate: 16000,
        timeSlice: 100,
        ondataavailable: async (blob: Blob) => {
          const reader = new FileReader()
          reader.onloadend = () => {
            const base64 = (reader.result as string).split(',')[1]
            onDataAvailable(base64)
          }
          reader.readAsDataURL(blob)
        }
      })
      
      recorder.startRecording()
      recorderRef.current = recorder
      setIsRecording(true)
      
      intervalRef.current = setInterval(() => {
        if (recorderRef.current) {
          recorderRef.current.getDataURL((dataURL: string) => {
            const base64 = dataURL.split(',')[1]
            onDataAvailable(base64)
          })
        }
      }, 500)
      
    } catch (error) {
      console.error('Failed to start recording:', error)
    }
  }, [onDataAvailable])

  const stopRecording = useCallback(() => {
    if (intervalRef.current) {
      clearInterval(intervalRef.current)
      intervalRef.current = null
    }
    
    if (recorderRef.current) {
      recorderRef.current.stopRecording(() => {
        if (streamRef.current) {
          streamRef.current.getTracks().forEach(track => track.stop())
          streamRef.current = null
        }
        recorderRef.current = null
      })
    }
    setIsRecording(false)
  }, [])

  return {
    isRecording,
    startRecording,
    stopRecording
  }
}