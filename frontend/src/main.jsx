import React, {useState,useRef,useEffect} from 'react';
import {createRoot} from 'react-dom/client';
import {Send,ShieldCheck,KeyRound,Trash2,Bot,User,LoaderCircle} from 'lucide-react';
import './style.css';
function App(){
  const [apiKey,setApiKey]=useState('');
  const [messages,setMessages]=useState([]);
  const [input,setInput]=useState('');
  const [loading,setLoading]=useState(false);
  const [error,setError]=useState('');
  const [health,setHealth]=useState('checking');
  const scrollRef=useRef(null);
  useEffect(()=>{fetch('/health').then(r=>r.ok?setHealth('API online'):setHealth('API offline')).catch(()=>setHealth('API offline'));},[]);
  useEffect(()=>{scrollRef.current?.scrollIntoView({behavior:'smooth'});},[messages,loading]);
  async function send(e){
    e.preventDefault();
    const text=input.trim();
    if(!text||loading)return;
    if(!apiKey){setError('Enter the API key generated on your backend before sending messages.');return;}
    setError('');setInput('');
    const next=[...messages,{role:'user',content:text}];setMessages(next);setLoading(true);
    try{
      const r=await fetch('/v1/chat',{method:'POST',headers:{'Content-Type':'application/json','Authorization':`Bearer ${apiKey}`},body:JSON.stringify({messages:next.slice(-12),max_tokens:1024})});
      const data=await r.json();
      if(!r.ok)throw new Error(data.error||`HTTP ${r.status}`);
      setMessages(old=>[...old,{role:'assistant',content:data.reply}]);
    }catch(err){setError(err.message||'Request failed');}
    finally{setLoading(false);}
  }
  return <div className="shell"><aside className="sidebar"><div className="brand"><div className="brandIcon"><Bot size={24}/></div><div><b>TNV AI</b><span>Tamil Nadu Volunteers</span></div></div><div className="status"><span className={health==='API online'?'dot good':'dot'}></span>{health}</div><div className="keypanel"><label htmlFor="key"><KeyRound size={15}/> API Key</label><input id="key" type="password" placeholder="Paste local demo API key" value={apiKey} onChange={e=>setApiKey(e.target.value)} autoComplete="off"/><small>Local demo only. Key stays in memory and isn't saved. Never embed a server API key in a public React app.</small></div><button className="clear" onClick={()=>{setMessages([]);setError('');}}><Trash2 size={16}/> New conversation</button><div className="bottom"><ShieldCheck size={16}/> Developer MVP</div></aside><main className="main"><header><div><h1>AI Assistant</h1><p>Powered by DeepSeek-R1-Distill</p></div><span className="pill">Reasoning model</span></header><section className="chat"><div className="thread">{messages.length===0&&<div className="welcome"><div className="bigBot"><Bot size={30}/></div><h2>How can I help?</h2><p>Ask a question to test the TNV AI service. Make sure Flask and the model server are running.</p><div className="examples">{['Explain machine learning simply','What is REST API?','Give three ways to improve volunteer coordination'].map(x=><button onClick={()=>setInput(x)} key={x}>{x}</button>)}</div></div>}{messages.map((m,i)=><div className={'message '+m.role} key={i}><div className="avatar">{m.role==='user'?<User size={17}/>:<Bot size={17}/>}</div><div className="bubble">{m.content}</div></div>)}{loading&&<div className="message assistant"><div className="avatar"><Bot size={17}/></div><div className="bubble busy"><LoaderCircle size={17} className="spin"/> Generating response...</div></div>}<div ref={scrollRef}/></div></section><section className="composerWrap">{error&&<div className="error">{error}</div>}<form className="composer" onSubmit={send}><textarea rows="2" value={input} onChange={e=>setInput(e.target.value)} onKeyDown={e=>{if(e.key==='Enter'&&!e.shiftKey){e.preventDefault();send(e)}}} placeholder="Ask anything..." maxLength="2000"/><button aria-label="Send message" disabled={loading||!input.trim()} type="submit"><Send size={19}/></button></form><p className="fine">Responses may be slow during CPU inference. AI responses can be inaccurate.</p></section></main></div>
}
createRoot(document.getElementById('root')).render(<App/>);
