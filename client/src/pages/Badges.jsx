import API_URL from "../config";
import { useState, useEffect } from 'react';
import axios from 'axios';
import { format } from 'date-fns';

export default function Badges() {
    const [data, setData] = useState([]);
    const [loading, setLoading] = useState(true);
    const [page, setPage] = useState(1);

    useEffect(() => {
        setLoading(true);
        axios.get(`${API_URL}/api/badges?page=${page}&limit=20`)
            .then(res => {
                setData(res.data.data);
                setLoading(false);
            });
    }, [page]);

    return (
        <div className="bg-white rounded-xl shadow-sm border border-gray-100 overflow-hidden">
            <div className="p-4 border-b border-gray-100 flex justify-between items-center">
                <h2 className="text-lg font-bold">Letture Badge</h2>
                <div className="flex gap-2">
                    <button onClick={() => setPage(p => Math.max(1, p - 1))} className="px-3 py-1 bg-gray-100 rounded">Precedente</button>
                    <span className="py-1">Pagina {page}</span>
                    <button onClick={() => setPage(p => p + 1)} className="px-3 py-1 bg-gray-100 rounded">Successiva</button>
                </div>
            </div>
            <table className="w-full text-left">
                <thead className="bg-gray-50 text-gray-500 text-sm">
                    <tr>
                        <th className="p-4">Data/Ora</th>
                        <th className="p-4">Nome</th>
                        <th className="p-4">Cognome</th>
                        <th className="p-4">Dipartimento</th>
                        <th className="p-4">Lettore</th>
                        <th className="p-4">Card ID</th>
                    </tr>
                </thead>
                <tbody className="divide-y divide-gray-100">
                    {data.map(item => (
                        <tr key={item.id} className="hover:bg-gray-50">
                            <td className="p-4">{format(new Date(item.timestamp), 'dd/MM/yyyy HH:mm:ss')}</td>
                            <td className="p-4 font-bold">{item.firstName}</td>
                            <td className="p-4 font-bold">{item.lastName}</td>
                            <td className="p-4 text-gray-500">{item.department}</td>
                            <td className="p-4">{item.reader}</td>
                            <td className="p-4 font-mono">{item.cardId}</td>
                        </tr>
                    ))}
                </tbody>
            </table>
        </div>
    );
}
