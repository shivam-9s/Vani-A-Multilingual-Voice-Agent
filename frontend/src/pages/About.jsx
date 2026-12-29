import Navbar from "../components/Layout/Navbar";
import { Link } from "react-router-dom";

export default function About() {
  return <div className="min-h-screen bg-slate-900 text-slate-100">
    <Navbar />
    <main className="mx-auto max-w-2xl px-6 py-16 space-y-6 leading-relaxed">
      <h1 className="text-4xl font-bold text-cyan-400">Try VANI</h1>
      <p>Type or speak a support question in English, Hindi or Hinglish. Use sample data only. This demo cannot access a real store or charge your account.</p>
      <ol className="list-decimal space-y-3 pl-5">
        <li>Ask “Where is my order?” or “मेरा ऑर्डर कहाँ है?”</li>
        <li>Reply with ORD12345. Try cancelling the sample order and say “no” to decline.</li>
        <li>Switch on Read replies aloud to hear answers. Voices depend on your browser and may use external services.</li>
      </ol>
      <p>Audio goes to the server for transcription. Clear Chat resets the sample order. Inactive sessions expire after 30 minutes.</p>
      <Link className="inline-block rounded-xl bg-cyan-400 px-5 py-3 font-semibold text-slate-950" to="/chat">Open chat</Link>
    </main>
  </div>;
}
