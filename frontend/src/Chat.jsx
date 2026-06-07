import { useState } from 'react'
import './Chat.css'

function Chat({ messages, onSendMessage, loading }) {
  const [input, setInput] = useState('')

  const handleSubmit = (e) => {
    e.preventDefault()
    if (input.trim() && !loading) {
      onSendMessage(input)
      setInput('')
    }
  }

  return (
    <div className="chat-container">
      <div className="messages">
        {messages.map((msg, idx) => (
          <div key={idx} className={`message ${msg.type}`}>
            <span className="icon">{msg.type === 'user' ? '👤' : '🤖'}</span>
            <div className="text">{msg.text}</div>
          </div>
        ))}
        {loading && <div className="message bot loading">⏳ Thinking...</div>}
      </div>

      <form onSubmit={handleSubmit} className="input-form">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask about heart health..."
          disabled={loading}
          className="input-field"
        />
        <button type="submit" disabled={loading} className="send-btn">
          Send
        </button>
      </form>
    </div>
  )
}

export default Chat
