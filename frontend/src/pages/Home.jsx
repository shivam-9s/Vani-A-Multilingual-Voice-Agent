import {Link} from "react-router-dom";
import {FiArrowUpRight,FiArrowRight,FiGlobe} from "react-icons/fi";
import {Signal,Header} from "../Studio";

export default function Home(){
  return <main className="studio"><Header/>
    <section className="landing">
      <div className="intro">
        <div className="eyebrow"><span className="dot"/> MULTILINGUAL VOICE ASSISTANT</div>
        <h1>Talk to <em>VANI.</em></h1>
        <p>Track orders, explore refunds and get support in English, Hindi or Hinglish.</p>
        <div className="actions"><Link className="primary" to="/chat">Start Chat <FiArrowRight/></Link>
          <a href="https://github.com/shivam-9s/Vani-A-Multilingual-Voice-Agent" target="_blank" rel="noreferrer">GitHub <FiArrowUpRight/></a></div>
      </div>
      <div className="showcase"><Signal/><span className="floatTag"><FiGlobe/> नमस्ते, मैं वाणी हूँ</span></div>
    </section>
  </main>
}
