import API_URL from "../config";
import { useState, useEffect } from 'react';
import axios from 'axios';
import { format } from 'date-fns';

export default function Match() {
    const [data, setData] = useState([]);
    const [loading, setLoading] = useState(false);
    const [date, setDate] = useState('2025-01-02');

    useEffect(() => {
        if (!date) return;
        setLoading(true);
        axios.get(`${API_URL}/api/match?start=${date}&end=${date}`)
            .then(res => {
                setData(res.data);
                setLoading(false);
            });
    }, [date]);

    return (
        <div className="flex flex-col gap-6">
            <div className="bg-white p-4 rounded-xl shadow-sm border border-gray-100 flex items-center gap-4">
                <span className="font-bold">Seleziona Data:</span>
                <input
                    type="date"
                    value={date}
                    onChange={(e) => setDate(e.target.value)}
                    className="border border-gray-300 rounded px-2 py-1"
                />
            </div>

            <div className="bg-white rounded-xl shadow-sm border border-gray-100 overflow-hidden">
                <div className="p-4 border-b border-gray-100 font-bold">Analisi Corrispondenze (Peso vs Telecamere)</div>
                <table className="w-full text-left">
                    <thead className="bg-gray-50 text-gray-500 text-sm">
                        <tr>
                            <th className="p-4">Ordine</th>
                            <th className="p-4">Motrice</th>
                            <th className="p-4">Rimorchio</th>
                            <th className="p-4">Ingresso PESO</th>
                            <th className="p-4">Ingresso TELE</th>
                            <th className="p-4">Uscita PESO</th>
                            <th className="p-4">Uscita TELE</th>
                            <th className="p-4">Stato</th>
                        </tr>
                    </thead>
                    <tbody className="divide-y divide-gray-100">
                        {data.map((item, idx) => {
                            const hasIngressoError = !item.plateTara && item.tara;
                            const hasUscitaError = !item.plateLordo && item.lordo;

                            return (
                                <tr key={idx} className="hover:bg-gray-50">
                                    <td className="p-4 text-xs">{item.orderId}</td>
                                    <td className="p-4 font-bold">{item.motorPlate}</td>
                                    <td className="p-4 font-bold">{item.trailerPlate}</td>
                                    <td className="p-4">{item.tara ? format(new Date(item.tara), 'HH:mm:ss') : '-'}</td>
                                    <td className={`p-4 ${hasIngressoError ? 'bg-red-50 text-red-600' : ''}`}>
                                        {item.plateTara ? format(new Date(item.plateTara.timestamp), 'HH:mm:ss') : '-'}
                                    </td>
                                    <td className="p-4">{item.lordo ? format(new Date(item.lordo), 'HH:mm:ss') : '-'}</td>
                                    <td className={`p-4 ${hasUscitaError ? 'bg-red-50 text-red-600' : ''}`}>
                                        {item.plateLordo ? format(new Date(item.plateLordo.timestamp), 'HH:mm:ss') : '-'}
                                    </td>
                                    <td className="p-4">
                                        { (hasIngressoError || hasUscitaError) ?
                                            <span className="text-red-600 font-bold text-xs uppercase">Errore</span> :
                                            <span className="text-green-600 font-bold text-xs uppercase">OK</span>
                                        }
                                    </td>
                                </tr>
                            );
                        })}
                    </tbody>
                </table>
            </div>
        </div>
    );
}
