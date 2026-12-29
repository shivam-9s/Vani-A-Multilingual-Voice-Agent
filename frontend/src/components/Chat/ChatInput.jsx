import Dictation from "../Voice/Dictation";
import { useState, useRef, useEffect } from "react";
import { FaPaperPlane } from "react-icons/fa";
import VoiceButton from "../Voice/VoiceButton";

function ChatInput({ onSend, disabled }) {

    const [text, setText] = useState("");

    const [lang, setLang] = useState("en-IN");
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

        if (disabled || !message) return;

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

        setText(result.transcript);
        inputRef.current?.focus();
    };

    // ============================================
    // UI
    // ============================================

    return (

        <div className="border-t border-slate-700 bg-slate-800 p-3">
            <Dictation lang={lang} setLang={setLang} onText={setText} />

            <div className="flex flex-wrap items-center gap-3">

                {/* Input */}

                <input

                    ref={inputRef} maxLength={1000} aria-label="Message"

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

                        flex-1 min-w-0 basis-1/2 sm:basis-0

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

                    language={lang.slice(0,2)} onVoiceResult={handleVoiceResult}

                />

                {/* Send Button */}

                <button

                    onClick={send} disabled={disabled} aria-label="Send message"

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
