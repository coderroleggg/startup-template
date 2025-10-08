import { BrowserRouter as Router, Routes, Route } from 'react-router-dom'
import { DragDropZone } from './DragDropZone'
import { Canvas } from './Canvas'
import { LayerPanel } from './LayerPanel'
import { ExportButton } from './ExportButton'
import { UndoRedoControls } from './UndoRedoControls'
import { ProjectManager } from './ProjectManager'
import { ToastContainer } from './ToastContainer'
import AuthButton from './AuthButton'
import AuthCallback from '../pages/AuthCallback'
import { useProjectInit } from '../hooks/useProjectInit'
import '../App.css'

function ThumbnailEditor() {
  useProjectInit()
  return (
    <DragDropZone className="app">
      <div className="app-header">
        <div className="header-content">
          <div className="header-info">
            <h1>YouTube Thumbnail Editor</h1>
            <p>Drag and drop images to create layers</p>
          </div>
          <div className="header-controls">
            <AuthButton />
            <UndoRedoControls />
            <ExportButton />
          </div>
        </div>
      </div>
      
      <ProjectManager />
      
      <div className="app-content">
        <div className="canvas-section">
          <Canvas />
        </div>
        
        <div className="panel-section">
          <LayerPanel />
        </div>
      </div>
      
      <ToastContainer />
    </DragDropZone>
  )
}

export function AppRouter() {
  return (
    <Router>
      <Routes>
        <Route path="/" element={<ThumbnailEditor />} />
        <Route path="/auth/callback" element={<AuthCallback />} />
      </Routes>
    </Router>
  )
}