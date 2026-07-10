import { FaRobot, FaUser } from "react-icons/fa";
import { motion } from "framer-motion";

function ChatMessage({ sender, text }) {

    const isUser = sender === "user";

    return (

        <motion.div

            initial={{ opacity: 0, y: 15 }}

            animate={{ opacity: 1, y: 0 }}

            transition={{ duration: 0.25 }}

            className={`flex items-end my-6 ${
                isUser ? "justify-end" : "justify-start"
            }`}

        >

            {/* Bot Avatar */}

            {!isUser && (

                <div className="mr-3">

                    <div className="w-11 h-11 rounded-full bg-cyan-500 flex items-center justify-center shadow-lg">

                        <FaRobot className="text-white text-lg" />

                    </div>

                </div>

            )}

            {/* Bubble */}

            <div

                className={`

                    max-w-[75%]

                    px-6

                    py-4

                    rounded-2xl

                    leading-7

                    shadow-xl

                    break-words

                    transition-all

                    duration-300

                    ${
                        isUser
                            ? "bg-cyan-500 text-white rounded-br-md"
                            : "bg-slate-800 text-gray-100 rounded-bl-md"
                    }

                `}

            >

                {text}

            </div>

            {/* User Avatar */}

            {isUser && (

                <div className="ml-3">

                    <div className="w-11 h-11 rounded-full bg-slate-700 flex items-center justify-center shadow-lg">

                        <FaUser className="text-white text-lg" />

                    </div>

                </div>

            )}

        </motion.div>

    );

}

export default ChatMessage;