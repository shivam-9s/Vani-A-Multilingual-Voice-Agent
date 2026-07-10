import { useState, useRef, useEffect } from "react";

import ChatHeader from "./ChatHeader";
import ChatMessage from "./ChatMessage";
import ChatInput from "./ChatInput";
import ChatInfo from "./ChatInfo";

import api from "../../services/api";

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

    const clearChat = () => {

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

        }

        catch (error) {

            console.error(error);

            setMessages(prev => [

                ...prev,

                {
                    sender: "bot",
                    text: "⚠ Unable to connect to the backend."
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

    };

    // =====================================================
    // UI
    // =====================================================

    return (

        <div className="min-h-screen bg-gradient-to-br from-slate-950 via-slate-900 to-black flex justify-center items-center p-6">

            <div className="w-full max-w-6xl h-[92vh] bg-slate-900 rounded-3xl shadow-2xl border border-slate-700 flex flex-col overflow-hidden">

                {/* Header */}

                <ChatHeader />

                {/* Messages */}

                <div className="flex-1 overflow-y-auto p-6">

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

                <ChatInfo

                    result={result}

                />

                {/* Chat Input */}

                <ChatInput

                    onSend={sendMessage}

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