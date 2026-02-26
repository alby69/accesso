import { useState } from 'react';
import axios from 'axios';
import { Upload as UploadIcon, FileText, CheckCircle, AlertCircle } from 'lucide-react';
import API_URL from '../config';

export default function Upload() {
    const [file, setFile] = useState(null);
    const [uploading, setUploading] = useState(false);
    const [message, setMessage] = useState(null);

    const handleUpload = async () => {
        if (!file) return;
        setUploading(true);
        const formData = new FormData();
        formData.append('file', file);

        try {
            await axios.post(`${API_URL}/api/upload`, formData);
            setMessage({ type: 'success', text: 'File caricato con successo!' });
            setFile(null);
        } catch (err) {
            setMessage({ type: 'error', text: 'Errore durante il caricamento.' });
        } finally {
            setUploading(false);
        }
    };

    return (
        <div className="max-w-2xl mx-auto flex flex-col gap-6">
            <div className="bg-white p-8 rounded-xl shadow-sm border border-gray-100 flex flex-col items-center gap-6">
                <div className="w-20 h-20 bg-blue-50 rounded-full flex items-center justify-center text-blue-500">
                    <UploadIcon size={40} />
                </div>
                <div className="text-center">
                    <h2 className="text-xl font-bold">Carica Documenti</h2>
                    <p className="text-gray-500">Seleziona un file .txt o .csv per importare nuovi dati</p>
                </div>

                <label className="w-full flex flex-col items-center px-4 py-6 bg-white rounded-lg shadow-lg tracking-wide uppercase border border-blue cursor-pointer hover:bg-blue-50 hover:text-blue-600 transition-all duration-200">
                    <FileText size={32} />
                    <span className="mt-2 text-base leading-normal">{file ? file.name : 'Seleziona un file'}</span>
                    <input type='file' className="hidden" onChange={(e) => setFile(e.target.files[0])} />
                </label>

                <button
                    disabled={!file || uploading}
                    onClick={handleUpload}
                    className={`w-full py-3 rounded-lg font-bold text-white transition-all ${!file || uploading ? 'bg-gray-300 cursor-not-allowed' : 'bg-blue-600 hover:bg-blue-700'}`}
                >
                    {uploading ? 'Caricamento in corso...' : 'Inizia Importazione'}
                </button>

                {message && (
                    <div className={`flex items-center gap-2 p-4 rounded-lg w-full ${message.type === 'success' ? 'bg-green-50 text-green-700' : 'bg-red-50 text-red-700'}`}>
                        {message.type === 'success' ? <CheckCircle size={20} /> : <AlertCircle size={20} />}
                        {message.text}
                    </div>
                )}
            </div>
        </div>
    );
}
