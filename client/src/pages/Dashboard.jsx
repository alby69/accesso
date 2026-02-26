import { useState, useEffect } from 'react';
import axios from 'axios';
import { Car, Scale, Contact, AlertCircle } from 'lucide-react';
import API_URL from '../config';

export default function Dashboard() {
    const [stats, setStats] = useState({ plates: 0, weighings: 0, badges: 0 });

    useEffect(() => {
        axios.get(`${API_URL}/api/stats`)
            .then(res => setStats(res.data))
            .catch(err => console.error(err));
    }, []);

    const formatNum = (num) => {
        if (num >= 1000) return (num / 1000).toFixed(1) + 'k';
        return num;
    };

    return (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
            <StatCard title="Transiti Telecamere" value={formatNum(stats.plates)} icon={<Car className="text-blue-500" />} />
            <StatCard title="Pesate Totali" value={formatNum(stats.weighings)} icon={<Scale className="text-green-500" />} />
            <StatCard title="Letture Badge" value={formatNum(stats.badges)} icon={<Contact className="text-purple-500" />} />
            <StatCard title="Errori Match" value="--" icon={<AlertCircle className="text-red-500" />} />
        </div>
    );
}

function StatCard({ title, value, icon }) {
    return (
        <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-100 flex items-center gap-4">
            <div className="p-3 bg-gray-50 rounded-lg">
                {icon}
            </div>
            <div>
                <p className="text-sm text-gray-500 font-medium">{title}</p>
                <p className="text-2xl font-bold text-gray-900">{value}</p>
            </div>
        </div>
    );
}
