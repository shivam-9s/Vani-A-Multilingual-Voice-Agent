import { Link } from "react-router-dom";
import { motion } from "framer-motion";

function Hero() {
  return (
    <section className="flex flex-col items-center justify-center py-28">

      <motion.h1
        initial={{ opacity: 0, y: -40 }}
        animate={{ opacity: 1, y: 0 }}
        className="text-7xl font-bold text-cyan-400"
      >
        VANI
      </motion.h1>

      <p className="mt-6 text-xl text-gray-300 text-center max-w-2xl">

        Multilingual AI Voice Assistant

      </p>

      <p className="mt-3 text-gray-400">

        English • Hindi • Hinglish

      </p>

      <div className="mt-10 flex flex-wrap justify-center gap-4">

        <Link to="/chat"
          className="px-8 py-3 rounded-xl bg-cyan-500 hover:bg-cyan-600 transition"
        >
          Start Chat
        </Link>

        <a href="https://github.com/shivam-9s/Vani-A-Multilingual-Voice-Agent" target="_blank" rel="noopener noreferrer"
          className="px-8 py-3 rounded-xl border border-cyan-500 hover:bg-cyan-500 transition"
        >
          GitHub
        </a>

      </div>

    </section>
  );
}

export default Hero;
