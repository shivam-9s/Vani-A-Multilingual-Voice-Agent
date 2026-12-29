import { useEffect, useState } from "react";
import api from "../../services/api";
import { Link } from "react-router-dom";
import { FaRobot } from "react-icons/fa";

function ChatHeader() {

    const [status, setStatus] = useState("Checking…");
    useEffect(() => {
        let active = true;
        const check = () => api.get("/ready", {timeout: 15000})
            .then(() => { if (active) setStatus("Text ready"); })
            .catch(() => { if (active) setStatus("Reconnecting…"); });
        check();
        const interval = setInterval(check, 30000);
        return () => { active = false; clearInterval(interval); };
    }, []);
    return (

        <header className="flex items-center justify-between px-6 py-4 bg-slate-800 border-b border-slate-700 shadow-lg">

            {/* Left */}

            <div className="flex items-center gap-4">

                <div className="w-12 h-12 rounded-full bg-cyan-500 flex items-center justify-center shadow-md">

                    <FaRobot className="text-white text-xl" />

                </div>

                <div>

                    <Link to="/" className="text-3xl font-bold text-cyan-400">

                        VANI

                    </Link>

                    <p className="hidden sm:block text-sm text-gray-400">

                        Multilingual AI Voice Assistant

                    </p>

                </div>

            </div>

            {/* Right */}

            <div role="status" className={status === "Text ready" ? "flex items-center gap-2 text-green-400" : "flex items-center gap-2 text-amber-300"}>

                <span className="w-3 h-3 rounded-full bg-current"></span>

                <span className="text-slate-200 text-sm">

                    {status}

                </span>

            </div>

        </header>

    );

}

export default ChatHeader;
