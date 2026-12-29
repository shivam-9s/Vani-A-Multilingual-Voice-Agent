import {useEffect, useRef, useState} from "react";

export default function Dictation({onText}) {
  const [lang,setLang] = useState("en-IN");
  const [active,setActive] = useState(false);
  const [error,setError] = useState("");
  const ref = useRef(null);
  useEffect(()=>()=>ref.current?.abort(),[]);
  const Speech = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!Speech) return null;
  function toggle(){
    if(active){ref.current.stop();return;}
    window.speechSynthesis?.cancel();
    const rec = new Speech();
    ref.current = rec;
    rec.lang = lang;
    rec.interimResults = true;
    rec.continuous = false;
    rec.onresult = e => onText(Array.from(e.results,r=>r[0].transcript).join(" "));
    rec.onerror = () => setError("Dictation unavailable. Try recording or typing.");
    rec.onend = () => setActive(false);
    setError("");
    setActive(true);
    rec.start();
  }
  return <div className="flex flex-wrap gap-3 text-xs text-slate-300 mb-2">
    <select className="bg-slate-800" aria-label="Dictation language" value={lang} onChange={e=>setLang(e.target.value)}>
      <option value="en-IN">English (India)</option><option value="hi-IN">हिन्दी</option>
    </select>
    <button className="text-cyan-300 underline" onClick={toggle}>{active?"Stop dictation":"Live dictation"}</button>
    <span>{error || "Browser speech service may process audio. Review text before sending."}</span>
  </div>;
}
