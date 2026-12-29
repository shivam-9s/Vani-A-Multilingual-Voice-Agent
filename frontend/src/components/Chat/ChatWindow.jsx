import { Link } from "react-router-dom";
import { useState, useRef, useEffect } from "react";

import ChatHeader from "./ChatHeader";
import ChatMessage from "./ChatMessage";
import ChatInput from "./ChatInput";
import ChatInfo from "./ChatInfo";

import api, { resetSession } from "../../services/api";

function ChatWindow() {

    // =====================================================
    // STATE
    // =====================================================

    const [messages, setMessages] = useState([
        {
            sender: "bot",
            text: "👋 Hello! I am VANI. How can I assist you today?"
        }
    ]);

    const [result, setResult] = useState(null);

    const [loading, setLoading] = useState(false);

    // =====================================================
    // AUTO SCROLL
    // =====================================================

    const bottomRef = useRef(null);

    useEffect(() => {

        bottomRef.current?.scrollIntoView({

            behavior: "smooth"

        });

    }, [messages, loading]);

    // =====================================================
    // CLEAR CHAT
    // =====================================================

    const [autoSpeak, setAutoSpeak] = useState(false);
    const speak = text => {
        if (!window.speechSynthesis || !text) return;
        window.speechSynthesis.cancel();
        const voice = new SpeechSynthesisUtterance(text);
        voice.lang = /[ऀ-ॿ]/.test(text) ? "hi-IN" : "en-IN";
        window.speechSynthesis.speak(voice);
    };
    useEffect(() => () => window.speechSynthesis?.cancel(), []);
    const clearChat = () => {
        resetSession();
        window.speechSynthesis?.cancel();

        setMessages([
            {
                sender: "bot",
                text: "👋 Hello! I am VANI. How can I assist you today?"
            }
        ]);

        setResult(null);

    };

    // =====================================================
    // SEND TEXT MESSAGE
    // =====================================================

    const sendMessage = async (text) => {
        if (loading) return;

        setMessages(prev => [

            ...prev,

            {
                sender: "user",
                text
            }

        ]);

        setLoading(true);

        try {

            const response = await api.post(

                "/assistant",

                {
                    text
                }

            );

            const data = response.data;

            setMessages(prev => [

                ...prev,

                {
                    sender: "bot",
                    text: data.response
                }

            ]);

            setResult(data);
        if (autoSpeak) speak(data.response);

        }

        catch (error) {

            if (error.code === "ERR_CANCELED") return;

            setMessages(prev => [

                ...prev,

                {
                    sender: "bot",
                    text: typeof error.response?.data?.detail === "string" ? error.response.data.detail : "Please try again in a moment."
                }

            ]);

        }

        finally {

            setLoading(false);

        }

    };

    // =====================================================
    // RECEIVE VOICE RESULT
    // =====================================================

    const sendAudioResult = (data) => {

        setMessages(prev => [

            ...prev,

            {
                sender: "user",
                text: data.transcript
            },

            {
                sender: "bot",
                text: data.response
            }

        ]);

        setResult(data);
        if (autoSpeak) speak(data.response);

    };

    // =====================================================
    // UI
    // =====================================================

    return (

        <div className="min-h-screen bg-gradient-to-br from-slate-950 via-slate-900 to-black flex justify-center items-center sm:p-6">

            <div className="w-full max-w-6xl h-[100dvh] sm:h-[92dvh] bg-slate-900 sm:rounded-3xl shadow-2xl border border-slate-700 flex flex-col overflow-hidden">

                {/* Header */}

                <ChatHeader />
                <div className="flex flex-wrap items-center gap-4 px-5 py-2 text-sm text-cyan-100">
                    <span>Demo · Try ORD12345 · Use sample data only</span>
                    <Link className="underline" to="/account">Account and human support</Link>
                    {"speechSynthesis" in window && <>
                        <label><input type="checkbox" checked={autoSpeak} onChange={e => {
                            setAutoSpeak(e.target.checked);
                            window.speechSynthesis.cancel();
                        }} /> Read replies aloud</label>
                        <button disabled={!result} onClick={() => speak(result?.response)}>Replay</button>
                        <button onClick={() => window.speechSynthesis.cancel()}>Stop voice</button>
                    </>}
                </div>

                {/* Messages */}

                <div role="log" aria-live="polite" className="flex-1 min-h-24 overflow-y-auto p-4 sm:p-6">

                    {

                        messages.map((message, index) => (

                            <ChatMessage

                                key={index}

                                sender={message.sender}

                                text={message.text}

                            />

                        ))

                    }

                    {

                        loading && (

                            <ChatMessage

                                sender="bot"

                                text="Typing..."

                            />

                        )

                    }

                    <div ref={bottomRef}></div>

                </div>

                {/* Assistant Information */}

                {result && <details className="max-h-40 overflow-auto text-slate-200">
                    <summary className="cursor-pointer px-5 py-1 text-sm">Prediction details</summary>
                    <ChatInfo result={result} />
                </details>}

                {/* Chat Input */}

                <ChatInput

                    disabled={loading} onSend={sendMessage}

                    onVoiceResult={sendAudioResult}

                />

                {/* Footer */}

                <div className="border-t border-slate-700 bg-slate-900 p-3 flex justify-end">

                    <button

                        onClick={clearChat}

                        className="px-4 py-2 rounded-lg bg-red-500 hover:bg-red-600 transition"

                    >

                        Clear Chat

                    </button>

                </div>

            </div>

        </div>

    );

}

export default ChatWindow;
