import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'

import GradientShell from './components/GradientShell.jsx'
import NavBar from './components/NavBar.jsx'
import UploadPage from './pages/UploadPage.jsx'
import ProcessingPage from './pages/ProcessingPage.jsx'
import ResultsPage from './pages/ResultsPage.jsx'

export default function App() {
  return (
    <BrowserRouter>
      <GradientShell>
        <NavBar />
        <Routes>
          <Route path="/" element={<UploadPage />} />
          <Route path="/processing/:jobId" element={<ProcessingPage />} />
          <Route path="/results/:jobId" element={<ResultsPage />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </GradientShell>
    </BrowserRouter>
  )
}
