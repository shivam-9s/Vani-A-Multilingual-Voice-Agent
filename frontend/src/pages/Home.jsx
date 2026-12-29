import {useState} from "react";
import {Link} from "react-router-dom";
import {FiArrowUpRight,FiArrowRight,FiGlobe,FiMic,FiBox,FiHeadphones,FiRefreshCcw} from "react-icons/fi";
import {Signal,Header} from "../Studio";

const voices=[
  ["English","Hello, I’m VANI.","Where is my order?"],
  ["हिन्दी","नमस्ते, मैं वाणी हूँ।","मेरा ऑर्डर कहाँ है?"],
  ["Hinglish","Hi, main VANI hoon.","Mera order kaha hai?"]
];
export default function Home(){
  const [voice,setVoice]=useState(0);
  const [hover,setHover]=useState(false);
  const [,hello,question]=voices[voice];
  return <main className="studio front"><Header/>
    <section className="landing">
      <div className="intro">
        <div className="eyebrow"><span className="dot"/> MULTILINGUAL VOICE ASSISTANT</div>
        <h1>Talk to <em>VANI.</em></h1>
        <p>Track orders, explore refunds and get support in English, Hindi or Hinglish.</p>
        <div className="actions"><Link className="primary" to="/chat">Start Chat <FiArrowRight/></Link>
          <Link className="talk" to="/chat?voice=1"><FiMic/>Voice chat</Link></div>
      </div>
      <div className="preview">
        <div className="showcase" onPointerEnter={()=>setHover(true)} onPointerLeave={()=>setHover(false)}>
          <div className="orbit"/><Signal active={hover}/>
          <span className="floatTag" key={hello} aria-live="polite"><FiGlobe/>{hello}</span>
        </div>
        <div className="languages" aria-label="Preview language">
          {voices.map(([name],i)=><button key={name} aria-pressed={i===voice} onClick={()=>setVoice(i)}>{name}</button>)}
        </div>
      </div>
    </section>
    <section className="launch" aria-label="Quick actions">
      {[[FiBox,"Track an order",question,"/chat?ask="+encodeURIComponent(question)],
        [FiRefreshCcw,"Returns & refunds","Explore your options","/chat?ask=Refund%20policy"],
        [FiHeadphones,"Account support","Orders and support requests","/account"]].map(([Icon,title,copy,url])=>
        <Link key={title} to={url}><Icon/><span><strong>{title}</strong><small key={copy}>{copy}</small></span><FiArrowUpRight/></Link>)}
    </section>
    <footer className="homeFoot"><a href="https://github.com/shivam-9s/Vani-A-Multilingual-Voice-Agent" target="_blank" rel="noreferrer">GitHub <FiArrowUpRight/></a></footer>
  </main>
}
