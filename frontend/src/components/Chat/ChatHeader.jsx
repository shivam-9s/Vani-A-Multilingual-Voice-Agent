import { FaRobot } from "react-icons/fa";

function ChatHeader() {

    return (

        <header className="flex items-center justify-between px-6 py-4 bg-slate-800 border-b border-slate-700 shadow-lg">

            {/* Left */}

            <div className="flex items-center gap-4">

                <div className="w-12 h-12 rounded-full bg-cyan-500 flex items-center justify-center shadow-md">

                    <FaRobot className="text-white text-xl" />

                </div>

                <div>

                    <h1 className="text-3xl font-bold text-cyan-400">

                        VANI

                    </h1>

                    <p className="text-sm text-gray-400">

                        Multilingual AI Voice Assistant

                    </p>

                </div>

            </div>

            {/* Right */}

            <div className="flex items-center gap-2">

                <span className="w-3 h-3 rounded-full bg-green-500 animate-pulse"></span>

                <span className="text-green-400 font-medium">

                    Online

                </span>

            </div>

        </header>

    );

}

export default ChatHeader;