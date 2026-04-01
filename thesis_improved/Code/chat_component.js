// Chat Component - React.js
import React, { useState, useEffect } from 'react';
import axios from 'axios';

const ChatComponent = () => {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);

  const sendMessage = async () => {
    if (!input.trim()) return;
    
    const userMessage = { role: 'user', content: input };
    setMessages([...messages, userMessage]);
    setInput('');
    setLoading(true);
    
    try {
      const response = await axios.post('/api/chat', {
        message: input,
        user_id: 'anonymous'
      });
      
      const botMessage = { 
        role: 'bot', 
        content: response.data.answer,
        sources: response.data.sources
      };
      
      setMessages(prev => [...prev, botMessage]);
    } catch (error) {
      console.error('Error sending message:', error);
    }
    
    setLoading(false);
  };

  return (
    <div className="chat-container">
      <div className="chat-messages">
        {messages.map((msg, idx) => (
          <div key={idx} className={`message ${msg.role}`}>
            <div className="content">{msg.content}</div>
            {msg.sources && (
              <div className="sources">
                <strong>Эх сурвалж:</strong>
                {msg.sources.map((src, i) => (
                  <a key={i} href={src.url}>{src.title}</a>
                ))}
              </div>
            )}
          </div>
        ))}
      </div>
      <div className="chat-input">
        <input 
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Асуулт асуух..."
          onKeyPress={(e) => e.key === 'Enter' && sendMessage()}
        />
        <button onClick={sendMessage} disabled={loading}>
          {loading ? 'Loading...' : 'Илгээх'}
        </button>
      </div>
    </div>
  );
};

export default ChatComponent;
