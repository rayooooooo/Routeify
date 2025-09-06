import React, { useState } from 'react';
import { postChatMessage } from '../api';

const chatboxStyles = {
  container: { border: '1px solid #ddd', borderRadius: '8px', padding: '10px', marginTop: '20px', display: 'flex', flexDirection: 'column', height: '40vh' },
  messages: { flexGrow: 1, overflowY: 'auto', marginBottom: '10px' },
  userMsg: { textAlign: 'right', background: '#e1f5fe', padding: '8px', borderRadius: '10px', margin: '5px 0' },
  botMsg: { textAlign: 'left', background: '#f1f1f1', padding: '8px', borderRadius: '10px', margin: '5px 0' },
  form: { display: 'flex' },
  input: { flexGrow: 1, border: '1px solid #ccc', padding: '8px', borderRadius: '5px' }
};

// accepts routes, mileage, and fuelCost
export default function Chatbox({ routes, mileage, fuelCost }) {
  const [messages, setMessages] = useState([
    { sender: 'bot', text: "I'm FuelBuddy. Once routes are calculated, tell me how much fuel you have (e.g., '10 L') and I'll check if it's enough." }
  ]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!input.trim() || isLoading) return;

    const userMessage = { sender: 'user', text: input };
    setMessages(prev => [...prev, userMessage]);
    setInput('');
    setIsLoading(true);

    try {
      //passes all the necessary data to the API call
      const res = await postChatMessage(input, routes, mileage, fuelCost);
      const botMessage = { sender: 'bot', text: res.reply };
      setMessages(prev => [...prev, botMessage]);
    } catch (error) {
      setMessages(prev => [...prev, { sender: 'bot', text: 'Sorry, I encountered an error.' }]);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div style={chatboxStyles.container}>
      <div style={chatboxStyles.messages}>
        {messages.map((msg, i) => (
          <div key={i} style={msg.sender === 'user' ? chatboxStyles.userMsg : chatboxStyles.botMsg}>
            {msg.text}
          </div>
        ))}
        {isLoading && <div style={chatboxStyles.botMsg}>...</div>}
      </div>
      <form onSubmit={handleSubmit} style={chatboxStyles.form}>
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="e.g., I have 10L of fuel"
          style={chatboxStyles.input}
          disabled={isLoading}
        />
        <button type="submit" disabled={isLoading || !input.trim()} style={{ marginLeft: 8 }}>
          Send
        </button>
      </form>
    </div>
  );
}