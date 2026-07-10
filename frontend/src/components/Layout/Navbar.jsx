import { Link } from "react-router-dom";

function Navbar() {
  return (
    <nav className="w-full border-b border-slate-800 bg-slate-900">

      <div className="max-w-7xl mx-auto px-6 py-5 flex items-center justify-between">

        <h1 className="text-2xl font-bold text-cyan-400">
          VANI
        </h1>

        <div className="flex gap-8 text-gray-300">

          <Link to="/">Home</Link>

          <Link to="/chat">Chat</Link>

          <Link to="/about">About</Link>

        </div>

      </div>

    </nav>
  );
}

export default Navbar;