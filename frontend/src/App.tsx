import { Route, Routes } from 'react-router-dom'
import Sidebar from './components/Sidebar'
import MainMenu from './pages/MainMenu'
import UploadInvoices from './pages/UploadInvoices'
import UnfinishedInvoices from './pages/UnfinishedInvoices'
import UnresolvedInvoices from './pages/UnresolvedInvoices'
import './App.css'

function App() {
  return (
    <div className="app">
      <Sidebar />
      <main className="app-main">
        <Routes>
          <Route path="/" element={<MainMenu />} />
          <Route path="/cargar" element={<UploadInvoices />} />
          <Route path="/sin-terminar" element={<UnfinishedInvoices />} />
          <Route path="/no-resueltas" element={<UnresolvedInvoices />} />
        </Routes>
      </main>
    </div>
  )
}

export default App
