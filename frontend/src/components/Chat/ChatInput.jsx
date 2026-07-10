import { useState, useRef, useEffect } from "react";
import { FaPaperPlane } from "react-icons/fa";
import VoiceButton from "../Voice/VoiceButton";

function ChatInput({ onSend, onVoiceResult }) {

    const [text, setText] = useState("");

    const inputRef = useRef(null);

    // ============================================
    // Auto Focus
    // ============================================

    useEffect(() => {

        inputRef.current?.focus();

    }, []);

    // ============================================
    // Send Text Message
    // ============================================

    const send = () => {

        const message = text.trim();

        if (!message) return;

        onSend(message);

        setText("");

        setTimeout(() => {

            inputRef.current?.focus();

        }, 100);

    };

    // ============================================
    // Voice Result
    // ============================================

    const handleVoiceResult = (result) => {

        // Show transcript in textbox

        setText(result.transcript);

        // Send full response to ChatWindow

        onVoiceResult(result);

        // Clear textbox

        setTimeout(() => {

            setText("");

            inputRef.current?.focus();

        }, 100);

    };

    // ============================================
    // UI
    // ============================================

    return (

        <div className="border-t border-slate-700 bg-slate-800 p-5">

            <div className="flex items-center gap-3">

                {/* Input */}

                <input

                    ref={inputRef}

                    type="text"

                    placeholder="Message VANI..."

                    value={text}

                    onChange={(e) => setText(e.target.value)}

                    onKeyDown={(e) => {

                        if (e.key === "Enter") {

                            send();

                        }

                    }}

                    className="

                        flex-1

                        bg-slate-900

                        border

                        border-slate-700

                        rounded-full

                        px-6

                        py-4

                        outline-none

                        text-white

                        placeholder:text-gray-500

                        focus:border-cyan-500

                        transition

                    "

                />

                {/* Voice Button */}

                <VoiceButton

                    onVoiceResult={handleVoiceResult}

                />

                {/* Send Button */}

                <button

                    onClick={send}

                    className="

                        w-14

                        h-14

                        rounded-full

                        bg-cyan-500

                        hover:bg-cyan-600

                        flex

                        items-center

                        justify-center

                        shadow-lg

                        transition

                    "

                >

                    <FaPaperPlane className="text-white" />

                </button>

            </div>

        </div>

    );

}

export default ChatInput;