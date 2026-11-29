import React, {useState,useRef,useEffect} from 'react';
import {createRoot} from 'react-dom/client';
import {Send,ShieldCheck,KeyRound,Trash2,Bot,User,LoaderCircle,Lock,RefreshCw} from 'lucide-react';
import './style.css';

function App(){
  const [apiKey,setApiKey]=useState(()=>localStorage.getItem('tnv_api_key')||'');
  const [isEditingKey,setIsEditingKey]=useState(()=>!localStorage.getItem('tnv_api_key'));
  const [messages,setMessages]=useState([]);
  const [input,setInput]=useState('');
  const [loading,setLoading]=useState(false);
  const [error,setError]=useState('');
  const [health,setHealth]=useState('checking');
  const scrollRef=useRef(null);

  useEffect(()=>{
    fetch('/health')
      .then(r=>r.ok?setHealth('API online'):setHealth('API offline'))
      .catch(()=>setHealth('API offline'));
  },[]);

  useEffect(()=>{
    scrollRef.current?.scrollIntoView({behavior:'smooth'});
  },[messages,loading]);

  function handleSaveKey(newKey){
    const clean=(newKey||'').trim();
    setApiKey(clean);
    if(clean){
      localStorage.setItem('tnv_api_key',clean);
      setIsEditingKey(false);
      setError('');
    }else{
      localStorage.removeItem('tnv_api_key');
    }
  }

  function handleClearKey(){
    setApiKey('');
    localStorage.removeItem('tnv_api_key');
    setIsEditingKey(true);
  }

  async function send(e){
    e.preventDefault();
    const text=input.trim();
    if(!text||loading)return;
    if(!apiKey){setError('Enter and lock an API key before sending messages.');return;}
    setError('');setInput('');
    const next=[...messages,{role:'user',content:text}];setMessages(next);setLoading(true);
    try{
      const r=await fetch('/v1/chat',{
        method:'POST',
        headers:{'Content-Type':'application/json','Authorization':`Bearer ${apiKey}`},
        body:JSON.stringify({messages:next.slice(-12),max_tokens:1024})
      });
      const data=await r.json();
      if(!r.ok)throw new Error(data.error||`HTTP ${r.status}`);
      setMessages(old=>[...old,{role:'assistant',content:data.reply}]);
    }catch(err){
      setError(err.message||'Request failed');
    }finally{
      setLoading(false);
    }
  }

  const maskedKey = apiKey ? `${apiKey.slice(0, 4)}••••••••${apiKey.slice(-4)}` : '';

  return (
    <div className="shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brandIcon"><Bot size={24}/></div>
          <div><b>TNV AI</b><span>Tamil Nadu Volunteers</span></div>
        </div>

        <div className="status">
          <span className={health==='API online'?'dot good':'dot'}></span>
          {health}
        </div>

        <div className="keypanel">
          <label htmlFor="key">
            <KeyRound size={15}/> API Key
          </label>

          {(!isEditingKey && apiKey) ? (
            <div className="lockedKeyBox">
              <div className="lockedHeader">
                <span className="lockedBadge"><Lock size={12}/> Saved on device</span>
                <button type="button" className="swapBtn" onClick={()=>setIsEditingKey(true)} title="Swap with another key">
                  <RefreshCw size={12}/> Swap Key
                </button>
              </div>
              <div className="maskedDisplay">{maskedKey}</div>
            </div>
          ) : (
            <div className="inputKeyBox">
              <input
                id="key"
                type="password"
                placeholder="Paste API key to save in browser"
                value={apiKey}
                onChange={e=>setApiKey(e.target.value)}
                onBlur={e=>handleSaveKey(e.target.value)}
                onKeyDown={e=>{if(e.key==='Enter'){e.preventDefault();handleSaveKey(apiKey);}}}
                autoComplete="off"
              />
              <div className="keyActions">
                <button type="button" className="saveKeyBtn" onClick={()=>handleSaveKey(apiKey)}>
                  Save Key
                </button>
                {localStorage.getItem('tnv_api_key') && (
                  <button type="button" className="cancelKeyBtn" onClick={()=>setIsEditingKey(false)}>
                    Cancel
                  </button>
                )}
                {apiKey && (
                  <button type="button" className="clearKeyBtn" onClick={handleClearKey}>
                    Remove
                  </button>
                )}
              </div>
            </div>
          )}
          <small>Key is saved in your device storage across refreshes. Click "Swap Key" to change it anytime.</small>
        </div>

        <button className="clear" onClick={()=>{setMessages([]);setError('');}}>
          <Trash2 size={16}/> New conversation
        </button>

        <div className="bottom"><ShieldCheck size={16}/> Developer MVP</div>
      </aside>

      <main className="main">
        <header>
          <div><h1>AI Assistant</h1><p>Powered by DeepSeek-R1-Distill</p></div>
          <span className="pill">Reasoning model</span>
        </header>

        <section className="chat">
          <div className="thread">
            {messages.length===0&&(
              <div className="welcome">
                <div className="bigBot"><Bot size={30}/></div>
                <h2>How can I help?</h2>
                <p>Ask a question to test the TNV AI service. Make sure Flask and the model server are running.</p>
                <div className="examples">
                  {['Explain machine learning simply','What is REST API?','Give three ways to improve volunteer coordination'].map(x=>(
                    <button onClick={()=>setInput(x)} key={x}>{x}</button>
                  ))}
                </div>
              </div>
            )}
            {messages.map((m,i)=>(
              <div className={'message '+m.role} key={i}>
                <div className="avatar">{m.role==='user'?<User size={17}/>:<Bot size={17}/>}</div>
                <div className="bubble">{m.content}</div>
              </div>
            ))}
            {loading&&(
              <div className="message assistant">
                <div className="avatar"><Bot size={17}/></div>
                <div className="bubble busy"><LoaderCircle size={17} className="spin"/> Generating response...</div>
              </div>
            )}
            <div ref={scrollRef}/>
          </div>
        </section>

        <section className="composerWrap">
          {error&&<div className="error">{error}</div>}
          <form className="composer" onSubmit={send}>
            <textarea
              rows="2"
              value={input}
              onChange={e=>setInput(e.target.value)}
              onKeyDown={e=>{if(e.key==='Enter'&&!e.shiftKey){e.preventDefault();send(e)}}}
              placeholder="Ask anything..."
              maxLength="2000"
            />
            <button aria-label="Send message" disabled={loading||!input.trim()} type="submit"><Send size={19}/></button>
          </form>
          <p className="fine">Responses may be slow during CPU inference. AI responses can be inaccurate.</p>
        </section>
      </main>
    </div>
  );
}

createRoot(document.getElementById('root')).render(<App/>);
