import { FaMicrophone, FaStop } from "react-icons/fa";
import axios from "axios";
import useRecorder from "../../hooks/useRecorder";

function VoiceButton({ onVoiceResult }) {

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

    const handleStart = async () => {

        await startRecording();

    };

    //----------------------------------------------------
    // Stop Recording
    //----------------------------------------------------

    const handleStop = async () => {

        const blob = await stopRecording();

        if (!blob) return;

        const formData = new FormData();

        formData.append(

            "file",

            blob,

            "voice.webm"

        );

        try {

            const response = await axios.post(

                "http://127.0.0.1:8000/assistant/audio",

                formData,

                {

                    headers: {

                        "Content-Type": "multipart/form-data"

                    }

                }

            );

            onVoiceResult(response.data);

        }

        catch (error) {

            console.error(error);

        }

    };

    //----------------------------------------------------
    // UI
    //----------------------------------------------------

    return (

        <div className="flex flex-col items-end gap-2">

            {/* Microphone Selector */}

            <select

                value={selectedDevice}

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

                    w-64

                "

            >

                {

                    devices.map((device) => (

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

            <button

                onClick={

                    recording

                        ? handleStop

                        : handleStart

                }

                className={`

                    flex

                    items-center

                    gap-3

                    px-6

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