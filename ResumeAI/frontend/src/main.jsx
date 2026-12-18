import { createRoot } from 'react-dom/client'
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import '@fontsource-variable/bricolage-grotesque'
import '@fontsource-variable/figtree'
import './styles.css'
import { getToken } from './api'
import Layout from './components/Layout'
import Home from './pages/Home'
import { Login, Register } from './pages/Auth'
import Dashboard from './pages/Dashboard'
import Upload from './pages/Upload'
import Job from './pages/Job'
import Analysis from './pages/Analysis'
import AtsScore from './pages/AtsScore'
import Skills from './pages/Skills'
import Suggestions from './pages/Suggestions'
import Tailored from './pages/Tailored'
import Downloads from './pages/Downloads'
import History from './pages/History'
import Profile from './pages/Profile'

const Private = () => (getToken() ? <Layout /> : <Navigate to="/login" replace />)

createRoot(document.getElementById('root')).render(
  <BrowserRouter>
    <Routes>
      <Route path="/" element={<Home />} />
      <Route path="/login" element={<Login />} />
      <Route path="/register" element={<Register />} />
      <Route path="/app" element={<Private />}>
        <Route index element={<Dashboard />} />
        <Route path="upload" element={<Upload />} />
        <Route path="job" element={<Job />} />
        <Route path="analysis/:id?" element={<Analysis />} />
        <Route path="score/:id?" element={<AtsScore />} />
        <Route path="skills/:id?" element={<Skills />} />
        <Route path="suggestions/:id?" element={<Suggestions />} />
        <Route path="tailored/:id?" element={<Tailored />} />
        <Route path="downloads" element={<Downloads />} />
        <Route path="history" element={<History />} />
        <Route path="profile" element={<Profile />} />
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  </BrowserRouter>,
)
