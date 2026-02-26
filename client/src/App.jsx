import { BrowserRouter as Router, Routes, Route, Link } from 'react-router-dom';
import { LayoutDashboard, Car, Scale, Contact, ArrowLeftRight, Upload as UploadIcon } from 'lucide-react';
import Plates from './pages/Plates';
import Weighings from './pages/Weighings';
import Badges from './pages/Badges';
import Match from './pages/Match';
import Dashboard from './pages/Dashboard';
import Upload from './pages/Upload';

function App() {
  return (
    <Router>
      <div className="flex h-screen bg-gray-100">
        {/* Sidebar */}
        <div className="w-64 bg-slate-900 text-white flex flex-col">
          <div className="p-4 text-2xl font-bold border-b border-slate-700 flex items-center gap-2">
            <Scale className="text-blue-400" />
            IPEM Accessi
          </div>
          <nav className="flex-1 p-4 flex flex-col gap-2">
            <Link to="/" className="flex items-center gap-3 p-2 hover:bg-slate-800 rounded">
              <LayoutDashboard size={20} /> Dashboard
            </Link>
            <Link to="/plates" className="flex items-center gap-3 p-2 hover:bg-slate-800 rounded">
              <Car size={20} /> Telecamere
            </Link>
            <Link to="/weighings" className="flex items-center gap-3 p-2 hover:bg-slate-800 rounded">
              <Scale size={20} /> Pesate
            </Link>
            <Link to="/badges" className="flex items-center gap-3 p-2 hover:bg-slate-800 rounded">
              <Contact size={20} /> Badge
            </Link>
            <Link to="/match" className="flex items-center gap-3 p-2 hover:bg-slate-800 rounded">
              <ArrowLeftRight size={20} /> Match
            </Link>
            <Link to="/upload" className="flex items-center gap-3 p-2 hover:bg-slate-800 rounded">
              <UploadIcon size={20} /> Carica Dati
            </Link>
          </nav>
        </div>

        {/* Main Content */}
        <div className="flex-1 flex flex-col overflow-hidden">
          <header className="h-16 bg-white border-b border-gray-200 flex items-center px-8">
             <h1 className="text-xl font-semibold text-gray-800">Sistema Controllo Accessi</h1>
          </header>
          <main className="flex-1 overflow-auto p-8">
            <Routes>
              <Route path="/" element={<Dashboard />} />
              <Route path="/plates" element={<Plates />} />
              <Route path="/weighings" element={<Weighings />} />
              <Route path="/badges" element={<Badges />} />
              <Route path="/match" element={<Match />} />
              <Route path="/upload" element={<Upload />} />
            </Routes>
          </main>
        </div>
      </div>
    </Router>
  );
}

export default App;
