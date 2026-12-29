import {useState,useEffect,useRef} from "react";
import {Link,useLocation,useNavigate} from "react-router-dom";
import {FiArrowUp,FiBox,FiRefreshCcw,FiHeadphones,FiVolume2,FiVolumeX,FiSliders,FiMic,FiSquare,FiPlus,FiPlay,FiX,FiMessageCircle} from "react-icons/fi";
import {Signal,Header,Bars} from "../../Studio";
import api,{resetSession} from "../../services/api";
import {sendAudio} from "../../services/assistantAudioAPI";
import useRecorder from "../../hooks/useRecorder";
import Dictation from "../Voice/Dictation";

export default function ChatWindow(){
  const [messages,setMessages]=useState([]);
  const [draft,setDraft]=useState("");
  const [lang,setLang]=useState("en-IN");
  const [busy,setBusy]=useState("");
  const [error,setError]=useState("");
  const [read,setRead]=useState(false);
  const [ready,setReady]=useState("Connecting");
  const [settings,setSettings]=useState(false);
  const [speaking,setSpeaking]=useState(false);
  const rec=useRecorder(), input=useRef(null), list=useRef(null);
  const location=useLocation(), navigate=useNavigate();
  const synth=window.speechSynthesis;
  const last=messages.filter(m=>m.bot).at(-1);
  function silence(){ synth?.cancel(); setSpeaking(false); }
  function speak(text){
    if(!synth||!text)return;
    silence();
    const u=new SpeechSynthesisUtterance(text);
    u.lang=/[ऀ-ॿ]/.test(text)?"hi-IN":"en-IN";
    u.onstart=()=>setSpeaking(true);
    u.onend=u.onerror=()=>setSpeaking(false);
    synth.speak(u);
  }
  useEffect(()=>{
    let active=true;
    const check=()=>api.get("/ready").then(()=>{if(active)setReady("Online")}).catch(()=>{if(active)setReady("Reconnecting")});
    check();const timer=setInterval(check,45000);
    return ()=>{active=false;clearInterval(timer);synth?.cancel()};
  },[]);
  useEffect(()=>{
    if(list.current)list.current.scrollTop=list.current.scrollHeight;
  },[messages,busy]);
  useEffect(()=>{
    const q=new URLSearchParams(location.search);
    if(q.has("voice"))setSettings(true);
    if(q.has("ask")){setDraft(q.get("ask").slice(0,1000));input.current?.focus()}
    if(location.search)navigate("/chat",{replace:true});
  },[location.key]);
  async function send(value){
    const text=value.trim();
    if(!text||busy||rec.recording)return;
    silence();setError("");setDraft("");setSettings(false);
    setMessages(m=>[...m,{text}]);setBusy("Thinking");
    try{
      const {data}=await api.post("/assistant",{text});
      setMessages(m=>[...m,{text:data.response,bot:true,data}]);
      if(read)speak(data.response);
    }catch(e){setError(e.response?.data?.detail || "Connection interrupted. Try again.");setDraft(text)}
    finally{setBusy("");input.current?.focus()}
  }
  async function record(){
    if(busy)return;
    setError("");silence();
    try{
      if(!rec.recording){setBusy("Opening microphone");await rec.startRecording()}
      else{
        setBusy("Transcribing");
        const blob=await rec.stopRecording();
        if(blob){const data=await sendAudio(blob,lang.slice(0,2));setDraft(data.transcript);input.current?.focus()}
      }
    } catch(e){setError(e.response?.data?.detail || "Check microphone access or try typing.")}
    finally{setBusy("")}
  }
  useEffect(()=>{if(rec.recordingTime>=55 && rec.recording && !busy)record()},[rec.recordingTime]);
  const fresh=()=>{silence();resetSession();setMessages([]);setDraft("");setError("");setSettings(false)};
  const phase=rec.recording?"listening":busy?"thinking":speaking?"speaking":draft?"typing":"idle";
  return <main className="studio chatPage" data-phase={phase}><Header/>
    <section className="room">
      <div className="spread toolbar">
        <span className="availability"><i className={ready==="Online"?"dot":"dot waiting"}/>{ready}</span>
        {messages.length>0 && <div className="voiceMeter" aria-hidden="true">
          {Array.from({length:39},(_,i)=><i key={i} style={{"--waveDelay":(-i*.083)+"s","--peak":(6+22*Math.pow(Math.sin(i*.44),2)*Math.sin(i*Math.PI/38))+"px"}}/>)}
        </div>}
        <div className="tools">
          {synth && <button title="Read replies aloud" aria-label="Read replies aloud" aria-pressed={read} onClick={()=>{silence();setRead(!read)}}>{read?<FiVolume2/>:<FiVolumeX/>}</button>}
          <button title="Voice settings" aria-label="Voice settings" aria-expanded={settings} onClick={()=>setSettings(!settings)}><FiSliders/></button>
          <button className="fresh" disabled={!!busy||rec.recording} onClick={fresh}><FiPlus/>New chat</button>
        </div>
      </div>
      {settings && <section className="settings">
        <div className="spread"><strong>Voice settings</strong><button aria-label="Close settings" onClick={()=>setSettings(false)}><FiX/></button></div>
        <label>Microphone<select value={rec.selectedDevice} onChange={e=>{rec.setSelectedDevice(e.target.value);localStorage.setItem("vani_microphone",e.target.value)}}>
          <option value="">Default microphone</option>{rec.devices.filter(d=>d.deviceId).map(d=><option key={d.deviceId} value={d.deviceId}>{d.label||"Microphone"}</option>)}</select></label>
        <Dictation onText={setDraft} lang={lang} setLang={setLang}/>
      </section>}
      {messages.length===0?<div className="welcome">
        <Signal active={phase!=="idle"}/>
        <h1>{rec.recording?"Listening…":<>How can I <em>help?</em></>}</h1>
        <div className="suggestions">
          <button onClick={()=>send("Track my order")}><FiBox/>Track order</button>
          <button onClick={()=>send("Refund policy")}><FiRefreshCcw/>Refunds</button>
          <Link to="/account"><FiHeadphones/>Get support</Link>
        </div>
      </div>:<div className="thread" role="log" ref={list}>
        {messages.map((m,i)=><article className={m.bot?"reply":"mine"} key={i}>
          {m.bot && <Bars/>}<div className="bubble"><span>{m.text}</span>
          {m.bot && <div className="meta">
            {synth && <button aria-label="Replay" onClick={()=>speak(m.text)}><FiPlay/>Replay</button>}
            <details><summary>Details</summary><small>{m.data.intent?.replaceAll("_"," ")} · {m.data.confidence==null?"Guided":m.data.confidence+"%"} · {m.data.inference_time_ms} ms</small></details>
          </div>}</div>
        </article>)}
        {busy==="Thinking" && <div className="thinking"><Bars/>Thinking</div>}
      </div>}
      <footer className="compose">
        {error && <p role="alert">{String(error)}</p>}
        <form onSubmit={e=>{e.preventDefault();send(draft)}}>
          <button className={"mic "+(rec.recording?"hot":"")} type="button" aria-label={rec.recording?"Stop recording":"Start recording"} disabled={!!busy} onClick={record}>{rec.recording?<FiSquare/>:<FiMic/>}</button>
          <input ref={input} maxLength={1000} aria-label="Message" placeholder="Message VANI..." value={draft} onChange={e=>setDraft(e.target.value)} readOnly={rec.recording||busy==="Transcribing"}/>
          <button className="send" aria-label="Send message" disabled={!draft.trim()||!!busy||rec.recording}><FiArrowUp/></button>
        </form>
        <div className="spread under">
          <select aria-label="Recording language" value={lang} onChange={e=>setLang(e.target.value)}><option value="en-IN">English (IN)</option><option value="hi-IN">हिन्दी / Hinglish</option></select>
          {speaking?<button onClick={silence}><FiSquare/>Stop voice</button>:<span role="status">{rec.recording?"Recording · "+rec.recordingTime+"s":busy||"Voice & text"}</span>}
        </div>
      </footer>
    </section>
  </main>
}
