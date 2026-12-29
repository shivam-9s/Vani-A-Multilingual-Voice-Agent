import {useEffect,useRef,useState} from "react";
import {Link, useLocation} from "react-router-dom";
import {FiGrid,FiBox,FiGlobe,FiHeadphones,FiMic,FiUser,FiArrowUpRight,FiX,FiRefreshCcw} from "react-icons/fi";
import "./studio.css";

export function Signal({active=false}) {
  const ref=useRef(null);
  useEffect(()=>{
    const canvas=ref.current, ctx=canvas.getContext("2d");
    const motion=matchMedia("(prefers-reduced-motion: reduce)");
    let frame, last=-100;
    function paint(ms){
      if(!motion.matches) frame=requestAnimationFrame(paint);
      if(ms-last<32)return;
      last=ms;
      const t=ms*.00065, tau=Math.PI*2;
      ctx.clearRect(0,0,660,660);
      const ink=ctx.createLinearGradient(80,80,570,510);
      ["#8df9ff","#39bfff","#3653ff","#7139ff","#ff9ae6"].forEach((c,i)=>ink.addColorStop(i/4,c));
      ctx.strokeStyle=ink;
      ctx.lineWidth=1.9;
      for(let k=0;k<91;k++){
        const u=k/90;
        ctx.beginPath();
        for(let i=0;i<=180;i++){
          const a=i*tau/180, b=a+u*2.3+t;
          const r=184+53*Math.sin(b*2+t*.4)+28*Math.cos(3*a-t+u*4)+
                  16*Math.sin(4*a+u*6+t)+(active?18*Math.sin(7*a+t*9):0);
          const x=330+r*Math.cos(a)+41*Math.sin(u*4+t);
          const y=330+r*Math.sin(a)+33*Math.cos(u*4-t);
          ctx.lineTo(x,y);
        }
        ctx.closePath();ctx.globalAlpha=.45+.48*Math.cos(u*9+t)**2;ctx.stroke();
      }
    }
    paint(0);
    return ()=>cancelAnimationFrame(frame);
  },[active]);
  return <div className={'signal '+(active?'pulsing':'')} aria-hidden="true"><canvas width="660" height="660" ref={ref}/><Bars/></div>;
}
export function Bars(){return <span className="bars" aria-hidden="true">{[12,23,34,18,27,12].map((h,i)=><i key={i} style={{height:h,animationDelay:(i*-.26)+'s'}}/>)}</span>}

export function Header(){
  const [open,setOpen]=useState(false);
  const location=useLocation();
  const dialog=useRef(null);
  useEffect(()=>{if(open)dialog.current.showModal();else dialog.current.close()},[open]);
  return <header className="nav">
    <Link className="brand" to="/"><Bars/>VANI</Link>
    <nav>
      <button className="features" onClick={()=>setOpen(true)}><FiGrid/> Features</button>
      {location.pathname!=="/chat" && <Link className="navchat" to="/chat">Chat</Link>}
      <Link className="account" aria-label="Account and human support" to="/account"><FiUser/><span>Account</span></Link>
    </nav>
    <dialog className="featureSheet" ref={dialog} onClose={()=>setOpen(false)} onClick={e=>{if(e.target===dialog.current)setOpen(false)}}>
      <section><div className="spread"><h2>Features</h2><button aria-label="Close features" onClick={()=>setOpen(false)}><FiX/></button></div>
      {[[FiBox,"Order tracking","Explore a simulated order","/chat?ask=Track%20my%20order"],
        [FiMic,"Voice chat","Record, dictate and hear replies","/chat?voice=1"],
        [FiGlobe,"Language settings","English, हिन्दी and Hinglish","/chat?voice=1"],
        [FiRefreshCcw,"Returns & refunds","Find return and refund guidance","/chat?ask=Refund%20policy"],
        [FiHeadphones,"Account support","Find personal orders and open a case","/account"]].map(([Icon,title,detail,url])=>
        <Link to={url} key={title} onClick={()=>setOpen(false)}><Icon/><span><strong>{title}</strong><small>{detail}</small></span><FiArrowUpRight/></Link>)}</section>
    </dialog>
  </header>
}
