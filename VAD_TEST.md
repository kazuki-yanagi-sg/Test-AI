# VAD (Voice Activity Detection) Test Guide

## Testing Steps

1. Open browser at http://localhost:3000
2. Open browser developer console (F12 or right-click → Inspect → Console)
3. Look for these console messages:
   - "VAD library not loaded" or "VAD started" (after ~1 second)
   - "Speech detection started" (when clicking microphone button)
4. Click the microphone button (🎤) to start recording
5. Speak into your microphone
6. Expected behavior:
   - Console shows: "Speech started" when you start speaking
   - Console shows: "Speech ended, audio length: [number]" when you stop speaking
   - Chat shows: "音声を検出しました" message when speech is detected

## Current Implementation

- Using @ricky0123/vad-web library via CDN
- Client-side voice activity detection
- Threshold: 0.8 for positive speech detection
- Minimum speech frames: 5
- Pre-speech padding: 10 frames

## Troubleshooting

If VAD not working:
1. Check browser console for errors
2. Ensure microphone permissions are granted
3. Check that CDN scripts are loaded (view page source)
4. Verify WebSocket connection (green dot shows "接続済み")

## Status
- ✅ CDN scripts loaded
- ✅ WebSocket connection working
- ✅ Backend API healthy
- 🔄 VAD functionality testing in progress