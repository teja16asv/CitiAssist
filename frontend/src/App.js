// import React, { useState, useRef, useEffect } from 'react';
// import axios from 'axios';
// import { Send, MapPin, Phone, ShieldCheck, Info } from 'lucide-react';
// import './App.css';
// import ReactMarkdown from 'react-markdown';

// function App() {
//   const [messages, setMessages] = useState([]);
//   const [input, setInput] = useState('');
//   const [isTyping, setIsTyping] = useState(false);
//   const scrollRef = useRef(null);

//   useEffect(() => {
//     scrollRef.current?.scrollIntoView({ behavior: "smooth" });
//   }, [messages, isTyping]);

//   const handleQuery = async (e) => {
//     e.preventDefault();
//     if (!input.trim()) return;

//     const userMsg = { role: 'user', text: input };
//     setMessages(prev => [...prev, userMsg]);
//     setInput('');
//     setIsTyping(true);

//     try {
//       const res = await axios.post("http://127.0.0.1:8000/api/query", { query: userMsg.text });
//       setMessages(prev => [...prev, { 
//         role: 'assistant', 
//         text: res.data.answer,
//         sources: res.data.source_data_chunks 
//       }]);
//     } catch (err) {
//       setMessages(prev => [...prev, { role: 'assistant', text: "I'm having trouble connecting to the city servers. Please try again." }]);
//     } finally {
//       setIsTyping(false);
//     }
//   };

//   return (
//     <div className="app-container">
//       <header className="header">
//         <div className="logo-section">
//           <h1>CitiAssist AI</h1>
//           <span className="status-badge">Live: Hyderabad Smart City</span>
//         </div>
//         <div className="header-actions">
//            <ShieldCheck size={20} color="#764ba2" />
//         </div>
//       </header>

//       <main className="chat-box">
//         {messages.length === 0 && (
//           <div className="welcome-hero">
//             <h2>Namaste, how can I help you today?</h2>
//             <p>Ask me about GHMC taxes, TSRTC bus routes, or find nearby hospitals.</p>
//           </div>
//         )}

//         {messages.map((m, i) => (
//           <div key={i} className={`message ${m.role}`}>
//             <p>{m.text}</p>
//             {m.sources && (
//               <div className="data-attribution">
//                 <Info size={12} /> Source: Official City Directory
//               </div>
//             )}
//           </div>
//         ))}
//         {isTyping && <div className="message assistant typing">CitiAssist is researching...</div>}
//         <div ref={scrollRef} />
//       </main>

//       <form className="input-area" onSubmit={handleQuery}>
//         <input 
//           placeholder="Type your question here (e.g. Bus from Koti to Kukatpally)"
//           value={input}
//           onChange={(e) => setInput(e.target.value)}
//         />
//         <button type="submit" className="send-btn">
//           <Send size={20} />
//         </button>
//       </form>
//     </div>
//   );
// }

// export default App;


import React, { useState, useRef, useEffect } from 'react';
import axios from 'axios';
import { Send, ShieldCheck, Info } from 'lucide-react'; // These are now used below
import './App.css';
import ReactMarkdown from 'react-markdown';

function App() {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  const scrollRef = useRef(null);

  useEffect(() => {
    scrollRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, isTyping]);

  const handleQuery = async (e) => {
    e.preventDefault();
    if (!input.trim() || isTyping) return;

    const userMsg = { role: 'user', text: input };
    setMessages(prev => [...prev, userMsg]);
    setInput('');
    setIsTyping(true);

    try {
      const res = await axios.post("http://127.0.0.1:8000/api/query", { query: userMsg.text });
      setMessages(prev => [...prev, { 
        role: 'assistant', 
        text: res.data.answer,
        sources: res.data.source_data_chunks 
      }]);
    } catch (err) {
      setMessages(prev => [...prev, { 
        role: 'assistant', 
        text: "I'm having trouble connecting to the city servers." 
      }]);
    } finally {
      setIsTyping(false);
    }
  };

  return (
    <div className="app-container">
      <header className="header">
        <div className="logo-section">
          <h1>CitiAssist AI <ShieldCheck size={18} style={{marginLeft: '8px', verticalAlign: 'middle'}} /></h1>
          <span className="status-badge">Live: Hyderabad Smart City</span>
        </div>
      </header>

      <main className="chat-box">
        {messages.length === 0 && (
          <div className="welcome-hero">
            <h2>Namaste, how can I help you today?</h2>
            <p>Ask me about GHMC taxes, TSRTC bus routes, or find nearby hospitals.</p>
          </div>
        )}

        {messages.map((m, i) => (
          <div key={i} className={`message ${m.role}`}>
            <div className="message-content">
              <ReactMarkdown>{m.text}</ReactMarkdown>
            </div>
            {m.sources && (
              <div className="data-attribution">
                <Info size={12} /> Source: Official City Directory
              </div>
            )}
          </div>
        ))}
        
        {isTyping && (
          <div className="message assistant skeleton-message">
            <div className="skeleton-line header-sm"></div>
            <div className="skeleton-line"></div>
            <div className="skeleton-line short"></div>
          </div>
        )}
        <div ref={scrollRef} />
      </main>

      <form className="input-area" onSubmit={handleQuery}>
        <input 
          placeholder={isTyping ? "Thinking..." : "Ask about Hyderabad services..."}
          value={input}
          onChange={(e) => setInput(e.target.value)}
          disabled={isTyping}
        />
        <button type="submit" className="send-btn" disabled={isTyping}>
          <Send size={20} />
        </button>
      </form>
    </div>
  );
}

// CRITICAL: This was missing!
export default App;










// function App() {
//   const [messages, setMessages] = useState([]);
//   const [input, setInput] = useState('');
//   const [isTyping, setIsTyping] = useState(false);
//   const scrollRef = useRef(null);

//   // Auto-scroll to the bottom whenever a new message or typing indicator appears
//   useEffect(() => {
//     scrollRef.current?.scrollIntoView({ behavior: "smooth" });
//   }, [messages, isTyping]);

//   const handleQuery = async (e) => {
//     e.preventDefault();
//     if (!input.trim()) return;

//     const userMsg = { role: 'user', text: input };
//     setMessages(prev => [...prev, userMsg]);
//     setInput('');
//     setIsTyping(true);

//     try {
//       // Sending query to your FastAPI backend
//       const res = await axios.post("http://127.0.0.1:8000/api/query", { query: userMsg.text });
      
//       setMessages(prev => [...prev, { 
//         role: 'assistant', 
//         text: res.data.answer, // The synthesized text from Phi-3
//         sources: res.data.source_data_chunks // The retrieved RAG context
//       }]);
//     } catch (err) {
//       setMessages(prev => [...prev, { 
//         role: 'assistant', 
//         text: "I'm having trouble connecting to the city servers. Please ensure your backend is running." 
//       }]);
//     } finally {
//       setIsTyping(false);
//     }
//   };

//   return (
//     <div className="app-container">
//       <header className="header">
//         <div className="logo-section">
//           <h1>CitiAssist AI</h1>
//           <span className="status-badge">Live: Hyderabad Smart City</span>
//         </div>
//         <div className="header-actions">
//            <ShieldCheck size={20} color="#764ba2" />
//         </div>
//       </header>

//       <main className="chat-box">
//         {messages.length === 0 && (
//           <div className="welcome-hero">
//             <h2>Namaste, how can I help you today?</h2>
//             <p>Ask me about GHMC taxes, TSRTC bus routes, or find nearby hospitals.</p>
//           </div>
//         )}

//         {messages.map((m, i) => (
//           <div key={i} className={`message ${m.role}`}>
//             <div className="message-content">
//               {/* MODIFICATION: Using ReactMarkdown instead of a <p> tag 
//                 This allows the browser to render bolding, lists, and gaps properly.
//               */}
//               <ReactMarkdown>{m.text}</ReactMarkdown>
//             </div>
            
//             {m.sources && (
//               <div className="data-attribution">
//                 <Info size={12} /> Source: Official City Directory
//               </div>
//             )}
//           </div>
//         ))}
        
//         {isTyping && (
//           <div className="message assistant typing">
//             <span className="dot">.</span><span className="dot">.</span><span className="dot">.</span> 
//             CitiAssist is researching...
//           </div>
//         )}
//         <div ref={scrollRef} />
//       </main>

//       <form className="input-area" onSubmit={handleQuery}>
//         <input 
//           placeholder="Type your question here (e.g. Hospital in Kukatpally)"
//           value={input}
//           onChange={(e) => setInput(e.target.value)}
//           disabled={isTyping}
//         />
//         <button type="submit" className="send-btn" disabled={isTyping}>
//           <Send size={20} />
//         </button>
//       </form>
//     </div>
//   );
// }

// export default App;