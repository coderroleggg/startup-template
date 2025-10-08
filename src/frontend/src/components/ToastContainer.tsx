import { useToastStore } from '../store/useToastStore'
import type { ToastType } from '../store/useToastStore'

const getToastIcon = (type: ToastType) => {
  switch (type) {
    case 'success': return '✓'
    case 'error': return '✗'
    case 'warning': return '⚠'
    default: return 'ℹ'
  }
}

const getToastColor = (type: ToastType) => {
  switch (type) {
    case 'success': return '#22c55e'
    case 'error': return '#ef4444'
    case 'warning': return '#f59e0b'
    default: return '#3b82f6'
  }
}

const ToastContainer: React.FC = () => {
  const { toasts, removeToast } = useToastStore()

  if (toasts.length === 0) return null

  return (
    <div style={{
      position: 'fixed',
      top: '20px',
      right: '20px',
      zIndex: 1000,
      display: 'flex',
      flexDirection: 'column',
      gap: '10px'
    }}>
      {toasts.map((toast) => (
        <div
          key={toast.id}
          style={{
            background: 'white',
            border: `2px solid ${getToastColor(toast.type)}`,
            borderRadius: '8px',
            padding: '12px 16px',
            boxShadow: '0 4px 12px rgba(0,0,0,0.15)',
            display: 'flex',
            alignItems: 'center',
            gap: '12px',
            minWidth: '300px',
            maxWidth: '400px',
            animation: 'slideIn 0.3s ease'
          }}
        >
          <div style={{
            color: getToastColor(toast.type),
            fontSize: '16px',
            fontWeight: 'bold'
          }}>
            {getToastIcon(toast.type)}
          </div>
          
          <div style={{
            flex: 1,
            fontSize: '14px',
            color: '#374151'
          }}>
            {toast.message}
          </div>
          
          <button
            onClick={() => removeToast(toast.id)}
            style={{
              background: 'none',
              border: 'none',
              color: '#9ca3af',
              cursor: 'pointer',
              fontSize: '16px',
              padding: '0',
              width: '20px',
              height: '20px',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center'
            }}
          >
            ×
          </button>
        </div>
      ))}
      
      <style>{`
        @keyframes slideIn {
          from {
            transform: translateX(100%);
            opacity: 0;
          }
          to {
            transform: translateX(0);
            opacity: 1;
          }
        }
      `}</style>
    </div>
  )
}

export default ToastContainer
