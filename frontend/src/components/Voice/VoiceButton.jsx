import { FaMicrophone, FaStop } from "react-icons/fa";
import { useState, useEffect } from "react";
import { sendAudio } from "../../services/assistantAudioAPI";
import useRecorder from "../../hooks/useRecorder";

function VoiceButton({ onVoiceResult, language }) {

    const {

        recording,

        recordingTime,

        startRecording,

        stopRecording,

        devices,

        selectedDevice,

        setSelectedDevice

    } = useRecorder();

    //----------------------------------------------------
    // Format Timer
    //----------------------------------------------------

    const formatTime = (seconds) => {

        const mins = Math.floor(seconds / 60);

        const secs = seconds % 60;

        return `${String(mins).padStart(2, "0")}:${String(secs).padStart(2, "0")}`;

    };

    //----------------------------------------------------
    // Start Recording
    //----------------------------------------------------

    const [error, setError] = useState("");
    const [busy, setBusy] = useState(false);
    async function handleStart() {
        setError("");
        setBusy(true);
        try { await startRecording(); }
        catch { setError("Check microphone access and HTTPS."); }
        finally { setBusy(false); }
    }
    async function handleStop() {
        setBusy(true);
        try {
            const blob = await stopRecording();
            if (blob) onVoiceResult(await sendAudio(blob,language));
        } catch (err) {
            if (err.code !== "ERR_CANCELED") setError(err.response?.data?.detail || "Voice unavailable. Try typing.");
        } finally { setBusy(false); }
    }
    useEffect(() => {
        if (recording && recordingTime >= 55 && !busy) handleStop();
    }, [recordingTime, recording, busy]);

    // UI
    //----------------------------------------------------

    return (

        <div className="order-last w-full sm:w-auto sm:order-none flex flex-wrap sm:flex-col items-center sm:items-end gap-2">

            {error && <span role="alert" className="text-red-300">{String(error)}</span>}
            {busy && <span role="status">Processing…</span>}

            <select

                aria-label="Microphone" value={selectedDevice}

                onChange={(e) => {

                    setSelectedDevice(e.target.value);

                    localStorage.setItem(

                        "vani_microphone",

                        e.target.value

                    );

                }}

                className="

                    bg-slate-800

                    text-white

                    border

                    border-slate-600

                    rounded-lg

                    px-3

                    py-2

                    text-sm

                    w-32 sm:w-56

                "

            >

                {

                    devices.filter(device => device.deviceId).map((device) => (

                        <option

                            key={device.deviceId}

                            value={device.deviceId}

                        >

                            {device.label || "Microphone"}

                        </option>

                    ))

                }

            </select>

            {/* Recording Status */}

            {

                recording && (

                    <div className="flex items-center gap-2 text-red-400 font-medium">

                        <span className="w-3 h-3 rounded-full bg-red-500 animate-pulse"></span>

                        Recording...

                        <span className="text-white">

                            {formatTime(recordingTime)}

                        </span>

                    </div>

                )

            }

            {/* Button */}

            <button disabled={busy} aria-label={recording ? "Stop recording" : "Start recording"}

                onClick={

                    recording

                        ? handleStop

                        : handleStart

                }

                className={`

                    flex

                    items-center

                    gap-3

                    px-3

                    py-3

                    rounded-xl

                    shadow-lg

                    text-white

                    font-semibold

                    transition-all

                    duration-300

                    ${

                        recording

                            ? "bg-red-600 hover:bg-red-700"

                            : "bg-cyan-600 hover:bg-cyan-700"

                    }

                `}

            >

                {

                    recording

                        ? <FaStop size={20} />

                        : <FaMicrophone size={20} />

                }

                {

                    recording

                        ? "Stop Recording"

                        : "Start Recording"

                }

            </button>

        </div>

    );

}

export default VoiceButton;
