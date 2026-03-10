import { useRef, useEffect, useState, useCallback } from 'react'
import { ChevronLeft, ChevronRight, PenTool, Hand, ArrowLeftCircle, ArrowRightCircle, Trash2, Video, VideoOff } from 'lucide-react'

export default function Presenter({ apiUrl, token, onBack }) {
    const videoRef = useRef(null)
    const canvasRef = useRef(null)
    const offscreenCanvasRef = useRef(null)
    const socketRef = useRef(null)
    const [status, setStatus] = useState("Connecting to AI...")

    // API State
    const [slides, setSlides] = useState([])
    const [slideIndex, setSlideIndex] = useState(0)
    const [slideUrl, setSlideUrl] = useState(null)
    const [gesture, setGesture] = useState(null)
    const [isModelReady, setIsModelReady] = useState(false)
    const [telemetry, setTelemetry] = useState({ gesture: 'Waiting...', confidence: 0 })

    // UI State
    const [isCameraOn, setIsCameraOn] = useState(true)

    // Game Loop State (Simplified for CNN)
    const gameState = useRef({
        lastGestureTime: 0,
        slideIndex: 0,
        isThrottled: false
    })

    // Sync State
    useEffect(() => {
        gameState.current.slideIndex = slideIndex
        if (slides.length > 0) {
            // Use local API URL for slides
            setSlideUrl(`${apiUrl}/slides/${slides[slideIndex]}`)
        }
    }, [slideIndex, slides, apiUrl])

    // Load Slides (Secured)
    useEffect(() => {
        fetch(`${apiUrl}/api/current-state`, {
            headers: { Authorization: `Bearer ${token}` }
        })
            .then(res => res.json())
            .then(data => {
                if (data.slides?.length > 0) setSlides(data.slides)
                else setStatus("Upload slides first")
            })
            .catch(err => setStatus("Backend connection failed"))
    }, [apiUrl, token])

    // Setup WebSocket and Camera
    useEffect(() => {
        // WebSocket setup
        const wsUrl = apiUrl.replace("http", "ws") + "/ws/predict"
        const socket = new WebSocket(wsUrl)
        socketRef.current = socket

        socket.onopen = () => {
            console.log("🔌 WebSocket Connected")
            setStatus("AI Connected")
            setIsModelReady(true)
        }

        socket.onmessage = (event) => {
            const result = JSON.parse(event.data)
            handleGestureResult(result)
        }

        socket.onclose = () => {
            console.log("🔌 WebSocket Disconnected")
            setStatus("AI Reconnecting...")
            setIsModelReady(false)
        }

        socket.onerror = (err) => {
            console.error("🔌 WebSocket Error:", err)
            setStatus("AI Error")
        }

        // Camera setup
        if (isCameraOn) {
            startCamera()
        }

        return () => {
            if (socketRef.current) socketRef.current.close()
            stopCamera()
        }
    }, [apiUrl, isCameraOn])

    const startCamera = async () => {
        try {
            const stream = await navigator.mediaDevices.getUserMedia({
                video: { width: 640, height: 480, frameRate: 15 }
            })
            if (videoRef.current) {
                videoRef.current.srcObject = stream
                // Start capture loop once metadata is loaded
                videoRef.current.onloadedmetadata = () => {
                    requestAnimationFrame(captureLoop)
                }
            }
        } catch (err) {
            console.error("🎥 Camera Error:", err)
            setStatus("Camera Access Denied")
        }
    }

    const stopCamera = () => {
        if (videoRef.current && videoRef.current.srcObject) {
            const tracks = videoRef.current.srcObject.getTracks()
            tracks.forEach(track => track.stop())
        }
    }

    const captureLoop = () => {
        if (!isCameraOn || !socketRef.current || socketRef.current.readyState !== WebSocket.OPEN) {
            if (isCameraOn) requestAnimationFrame(captureLoop)
            return
        }

        const video = videoRef.current
        const canvas = offscreenCanvasRef.current
        if (!video || !canvas || video.paused || video.ended) {
            requestAnimationFrame(captureLoop)
            return
        }

        const ctx = canvas.getContext('2d')
        // Draw video frame to small canvas (64x64 for CNN)
        ctx.drawImage(video, 0, 0, canvas.width, canvas.height)

        // Get base64 (without prefix)
        const frameData = canvas.toDataURL('image/jpeg', 0.8).split(',')[1]

        // Send to backend
        socketRef.current.send(frameData)

        // Repeat (approx 10fps for stability)
        setTimeout(() => {
            requestAnimationFrame(captureLoop)
        }, 100)
    }

    const handleGestureResult = (result) => {
        const { action, gesture, confidence } = result
        const timeNow = Date.now()
        const cooldown = 1500 // 1.5s gesture cooldown

        // Always update telemetry so user sees AI is working
        setTelemetry({ gesture: gesture.toUpperCase(), confidence: Math.round(confidence * 100) })

        if (confidence < 0.70 || action === "idle" || action === "none") return
        // Lowered threshold to 0.70 to improve responsiveness
        if (timeNow - gameState.current.lastGestureTime < cooldown) return

        gameState.current.lastGestureTime = timeNow
        setGesture(gesture.toUpperCase().replace(/\d+_/, "")) // Clean name (e.g. 05_thumb -> THUMB)

        console.log(`🎯 Gesture: ${gesture}, Action: ${action}, Confidence: ${confidence}`)

        if (action === "next_slide") {
            setSlideIndex(prev => Math.min(prev + 1, slides.length - 1))
        } else if (action === "prev_slide") {
            setSlideIndex(prev => Math.max(prev - 1, 0))
        } else if (action === "undo") {
            setGesture("UNDO ACTION")
            // Since we don't have coordinates, we just show the intention for now
            console.log("🛠️ Gesture requested: UNDO")
        } else if (action === "draw") {
            setGesture("DRAWING MODE")
            console.log("🛠️ Gesture requested: DRAW")
        }

        setTimeout(() => setGesture(null), 1200)
    }

    const manualPrev = () => setSlideIndex(prev => Math.max(prev - 1, 0))
    const manualNext = () => setSlideIndex(prev => Math.min(prev + 1, slides.length - 1))

    return (
        <div className="relative w-full h-full flex flex-col overflow-hidden bg-black select-none">
            {/* Offscreen canvas for frame processing */}
            <canvas ref={offscreenCanvasRef} width={64} height={64} className="hidden" />

            {/* HEADER */}
            <div className="h-16 bg-gray-900 flex items-center justify-between px-4 z-20 border-b border-gray-800">
                <div className="flex items-center gap-4">
                    <div className="flex items-center gap-2 px-4 py-2 bg-purple-600 rounded-lg font-bold text-white shadow-[0_0_15px_rgba(147,51,234,0.3)]">
                        <Video className="w-5 h-5 text-purple-200" />
                        AI GESTURE MODE
                    </div>
                    <span className={`text-sm ${isModelReady ? 'text-green-400' : 'text-yellow-500'} animate-pulse`}>
                        {status}
                    </span>
                </div>

                <div className="flex gap-6 text-gray-400 text-sm hidden lg:flex">
                    <div className="flex items-center gap-2 bg-gray-800/50 px-3 py-1 rounded-full border border-gray-700">
                        <ArrowLeftCircle className="w-4 h-4 text-blue-400" />
                        <span>Thumb: Prev</span>
                    </div>
                    <div className="flex items-center gap-2 bg-gray-800/50 px-3 py-1 rounded-full border border-gray-700">
                        <ArrowRightCircle className="w-4 h-4 text-emerald-400" />
                        <span>Index: Next</span>
                    </div>
                    <div className="flex items-center gap-2 bg-gray-800/50 px-3 py-1 rounded-full border border-gray-700">
                        <Hand className="w-4 h-4 text-orange-400" />
                        <span>Palm: Undo</span>
                    </div>
                    <div className="flex items-center gap-2 bg-gray-800/50 px-3 py-1 rounded-full border border-gray-700">
                        <PenTool className="w-4 h-4 text-purple-400" />
                        <span>OK Sign: Draw</span>
                    </div>
                </div>

                <button onClick={onBack} className="text-sm bg-gray-800 hover:bg-gray-700 px-4 py-1.5 rounded-lg transition text-white border border-gray-700">
                    Exit
                </button>
            </div>

            {/* STAGE */}
            <div className="flex-1 relative bg-gray-950 flex items-center justify-center">
                <div className="w-full h-full flex items-center justify-center p-4">
                    {slideUrl ? (
                        <img
                            src={slideUrl}
                            className="max-w-full max-h-full object-contain pointer-events-none rounded-sm shadow-2xl border border-gray-800"
                            alt="Current Slide"
                        />
                    ) : (
                        <div className="text-gray-600 animate-pulse text-lg">No slides loaded...</div>
                    )}
                </div>

                <canvas ref={canvasRef} width={1280} height={720} className="absolute inset-0 w-full h-full pointer-events-none" />

                {gesture && (
                    <div className="absolute top-12 left-1/2 -translate-x-1/2 z-50 bg-black/80 text-white px-10 py-5 rounded-3xl text-3xl font-black backdrop-blur-xl animate-bounce border border-white/10 shadow-[0_0_50px_rgba(255,255,255,0.1)]">
                        {gesture}
                    </div>
                )}

                <button onClick={manualPrev} className="absolute left-6 top-1/2 -translate-y-1/2 bg-black/40 hover:bg-black/80 text-white p-5 rounded-2xl backdrop-blur-md transition-all hover:scale-110 active:scale-95 border border-white/5 z-40">
                    <ChevronLeft className="w-10 h-10" />
                </button>
                <button onClick={manualNext} className="absolute right-6 top-1/2 -translate-y-1/2 bg-black/40 hover:bg-black/80 text-white p-5 rounded-2xl backdrop-blur-md transition-all hover:scale-110 active:scale-95 border border-white/5 z-40">
                    <ChevronRight className="w-10 h-10" />
                </button>

                {/* Webcam Preview Overlay */}
                <div className="absolute bottom-6 right-6 group">
                    <video
                        ref={videoRef}
                        className="w-56 h-42 object-cover rounded-2xl border-2 border-white/10 shadow-2xl z-10 transition-transform group-hover:scale-105"
                        autoPlay
                        muted
                        playsInline
                        style={{ transform: 'scaleX(-1)' }}
                    />
                    <div className="absolute top-2 left-2 bg-black/60 px-2 py-0.5 rounded-md text-[10px] text-white opacity-0 group-hover:opacity-100 transition-opacity uppercase tracking-widest font-bold">
                        Live Preview
                    </div>
                    {/* Telemetry Overlay */}
                    <div className="absolute bottom-2 left-2 right-2 bg-black/80 px-3 py-2 rounded-lg text-xs flex justify-between items-center border border-white/10 shadow-xl backdrop-blur-md">
                        <span className="text-purple-400 font-bold truncate">{telemetry.gesture}</span>
                        <span className={`font-mono ${telemetry.confidence >= 70 ? 'text-green-400' : 'text-yellow-500'}`}>
                            {telemetry.confidence}%
                        </span>
                    </div>
                </div>
            </div>
        </div>
    )
}
