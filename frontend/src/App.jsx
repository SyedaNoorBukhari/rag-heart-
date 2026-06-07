import { useState, useEffect } from 'react'
import Chat from './Chat'
import Heart3D from './components/Heart3D'
import './App.css'

function App() {
  const [messages, setMessages] = useState([])
  const [loading, setLoading] = useState(false)

  const handleSendMessage = async (userMessage) => {
    // Add user message to chat
    setMessages(prev => [...prev, { type: 'user', text: userMessage }])
    setLoading(true)

    try {
      const response = await fetch('http://localhost:5000/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: userMessage })
      })

      const data = await response.json()
      
      if (response.ok) {
        setMessages(prev => [...prev, { type: 'bot', text: data.response }])
      } else {
        setMessages(prev => [...prev, { type: 'bot', text: 'Error: ' + data.error }])
      }
    } catch (error) {
      setMessages(prev => [...prev, { type: 'bot', text: 'Connection error: ' + error.message }])
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="App">
      <header className="header">
        <h1>❤️ Heart Health RAG</h1>
        <p>AI-powered heart health assistant</p>
      </header>

      <div className="container">
        <div className="visualization">
          <Heart3D />
        </div>
        
        <div className="chat-section">
          <Chat 
            messages={messages} 
            onSendMessage={handleSendMessage}
            loading={loading}
          />
        </div>
      </div>
    </div>
  )
}

export default App
