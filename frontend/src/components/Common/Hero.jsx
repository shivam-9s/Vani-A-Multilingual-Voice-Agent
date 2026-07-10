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

      <div className="mt-10 flex gap-6">

        <button
          className="px-8 py-3 rounded-xl bg-cyan-500 hover:bg-cyan-600 transition"
        >
          Start Chat
        </button>

        <button
          className="px-8 py-3 rounded-xl border border-cyan-500 hover:bg-cyan-500 transition"
        >
          GitHub
        </button>

      </div>

    </section>
  );
}

export default Hero;