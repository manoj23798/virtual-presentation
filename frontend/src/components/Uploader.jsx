import { useState } from 'react'
import axios from 'axios'
import { Upload, FileType, CheckCircle, AlertCircle } from 'lucide-react'

export default function Uploader({ apiUrl, token, onUploadComplete }) {
    const [files, setFiles] = useState([])
    const [uploading, setUploading] = useState(false)
    const [error, setError] = useState(null)

    const handleFileChange = (e) => {
        setFiles(Array.from(e.target.files))
        setError(null)
    }

    const handleUpload = async () => {
        if (files.length === 0) return

        const formData = new FormData()
        files.forEach(file => {
            formData.append('files', file)
        })

        setUploading(true)
        try {
            await axios.post(`${apiUrl}/api/upload-multiple`, formData, {
                headers: {
                    'Content-Type': 'multipart/form-data',
                    'Authorization': `Bearer ${token}`
                }
            })
            onUploadComplete()
        } catch (e) {
            setError("Failed to upload files. Check backend connection.")
            console.error(e)
        } finally {
            setUploading(false)
        }
    }

    return (
        <div className="bg-gray-800 p-8 rounded-2xl shadow-2xl w-full max-w-md border border-gray-700">
            <div className="flex flex-col items-center gap-6">
                <div className="w-16 h-16 bg-blue-500/10 rounded-full flex items-center justify-center">
                    <Upload className="w-8 h-8 text-blue-400" />
                </div>

                <h2 className="text-2xl font-bold text-gray-100">Upload Presentation</h2>
                <p className="text-gray-400 text-center">
                    Select your slide images (JPG, PNG). The system will sort them by name length/alphabetically.
                </p>

                <div className="w-full">
                    <label className="flex flex-col items-center justify-center w-full h-32 border-2 border-gray-600 border-dashed rounded-lg cursor-pointer hover:bg-gray-700/50 transition-colors">
                        <div className="flex flex-col items-center justify-center pt-5 pb-6">
                            <FileType className="w-8 h-8 mb-2 text-gray-400" />
                            <p className="mb-2 text-sm text-gray-400">
                                <span className="font-semibold">Click to upload</span> or drag and drop
                            </p>
                        </div>
                        <input
                            type="file"
                            className="hidden"
                            multiple
                            accept="image/*"
                            onChange={handleFileChange}
                        />
                    </label>
                </div>

                {files.length > 0 && (
                    <div className="w-full bg-gray-900/50 p-3 rounded-lg flex items-center gap-2">
                        <CheckCircle className="w-5 h-5 text-green-400" />
                        <span className="text-sm text-gray-300">{files.length} files selected</span>
                    </div>
                )}

                {error && (
                    <div className="w-full bg-red-900/20 p-3 rounded-lg flex items-center gap-2 text-red-400">
                        <AlertCircle className="w-5 h-5" />
                        <span className="text-sm">{error}</span>
                    </div>
                )}

                <button
                    onClick={handleUpload}
                    disabled={uploading || files.length === 0}
                    className={`w-full py-3 px-4 rounded-xl font-semibold transition-all ${uploading || files.length === 0
                        ? 'bg-gray-700 text-gray-500 cursor-not-allowed'
                        : 'bg-blue-600 hover:bg-blue-500 text-white shadow-lg shadow-blue-600/20'
                        }`}
                >
                    {uploading ? 'Uploading...' : 'Start Presentation'}
                </button>
            </div>
        </div>
    )
}
