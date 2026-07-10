import { useRef, useState, useEffect } from "react";

export default function useRecorder() {

    const recorderRef = useRef(null);
    const streamRef = useRef(null);
    const chunksRef = useRef([]);
    const audioContextRef = useRef(null);

    const timerRef = useRef(null);

    const [recording, setRecording] = useState(false);

    const [recordingTime, setRecordingTime] = useState(0);

    const [devices, setDevices] = useState([]);

    const [selectedDevice, setSelectedDevice] = useState(

        localStorage.getItem("vani_microphone") || ""

    );

    //-------------------------------------------------------
    // Load Microphones
    //-------------------------------------------------------

    useEffect(() => {

        async function loadDevices() {

            await navigator.mediaDevices.getUserMedia({

                audio: true

            });

            const allDevices = await navigator.mediaDevices.enumerateDevices();

            const microphones = allDevices.filter(

                d => d.kind === "audioinput"

            );

            console.table(microphones);

            setDevices(microphones);

            if (!selectedDevice && microphones.length > 0) {

                const headset = microphones.find(

                    d => d.label.toLowerCase().includes("headset")

                );

                const chosen = headset || microphones[0];

                setSelectedDevice(chosen.deviceId);

                localStorage.setItem(

                    "vani_microphone",

                    chosen.deviceId

                );

            }

        }

        loadDevices();

    }, []);

    //-------------------------------------------------------
    // Start Recording
    //-------------------------------------------------------

    const startRecording = async () => {

        try {

            const stream = await navigator.mediaDevices.getUserMedia({

                audio: {

                    deviceId: selectedDevice
                        ? { exact: selectedDevice }
                        : undefined,

                    echoCancellation: true,

                    noiseSuppression: true,

                    autoGainControl: true,

                    channelCount: 1,

                    sampleRate: 48000

                }

            });

            //---------------------------------------------------
            // Show microphone being used
            //---------------------------------------------------

            const track = stream.getAudioTracks()[0];

            console.log("====================================");
            console.log("Recording From:");
            console.log(track.label);
            console.log(track.getSettings());
            console.log("====================================");

            //---------------------------------------------------
            // Audio Context
            //---------------------------------------------------

            const context = new AudioContext({

                sampleRate: 48000

            });

            audioContextRef.current = context;

            const source = context.createMediaStreamSource(stream);

            //---------------------------------------------------
            // High Pass
            //---------------------------------------------------

            const highpass = context.createBiquadFilter();

            highpass.type = "highpass";

            highpass.frequency.value = 100;

            //---------------------------------------------------
            // Low Pass
            //---------------------------------------------------

            const lowpass = context.createBiquadFilter();

            lowpass.type = "lowpass";

            lowpass.frequency.value = 7000;

            //---------------------------------------------------
            // Compressor
            //---------------------------------------------------

            const compressor = context.createDynamicsCompressor();

            compressor.threshold.value = -30;

            compressor.knee.value = 20;

            compressor.ratio.value = 8;

            compressor.attack.value = 0.002;

            compressor.release.value = 0.2;

            //---------------------------------------------------
            // Gain
            //---------------------------------------------------

            const gain = context.createGain();

            gain.gain.value = 4.0;

            //---------------------------------------------------
            // Limiter
            //---------------------------------------------------

            const limiter = context.createDynamicsCompressor();

            limiter.threshold.value = -1;

            limiter.knee.value = 0;

            limiter.ratio.value = 20;

            limiter.attack.value = 0;

            limiter.release.value = 0.1;

            //---------------------------------------------------
            // Destination
            //---------------------------------------------------

            const destination = context.createMediaStreamDestination();

            source.connect(highpass);
            highpass.connect(lowpass);
            lowpass.connect(compressor);
            compressor.connect(gain);
            gain.connect(limiter);
            limiter.connect(destination);

            //---------------------------------------------------

            streamRef.current = stream;

            const recorder = new MediaRecorder(

                destination.stream,

                {

                    mimeType: "audio/webm",

                    audioBitsPerSecond: 320000

                }

            );

            chunksRef.current = [];

            recorder.ondataavailable = (event) => {

                if (event.data.size > 0) {

                    chunksRef.current.push(event.data);

                }

            };

            recorder.start(100);

            recorderRef.current = recorder;

            //---------------------------------------------------
            // Start Timer
            //---------------------------------------------------

            setRecordingTime(0);

            timerRef.current = setInterval(() => {

                setRecordingTime(prev => prev + 1);

            }, 1000);

            setRecording(true);

        }

        catch (err) {

            console.error(err);

        }

    };

    //-------------------------------------------------------
    // Stop Recording
    //-------------------------------------------------------

    const stopRecording = () => {

        return new Promise(resolve => {

            if (!recorderRef.current) {

                resolve(null);

                return;

            }

            recorderRef.current.onstop = () => {

                const blob = new Blob(

                    chunksRef.current,

                    {

                        type: "audio/webm"

                    }

                );

                streamRef.current?.getTracks().forEach(

                    track => track.stop()

                );

                audioContextRef.current?.close();

                clearInterval(timerRef.current);

                timerRef.current = null;

                setRecordingTime(0);

                resolve(blob);

            };

            recorderRef.current.stop();

            setRecording(false);

        });

    };

    //-------------------------------------------------------

    return {

        recording,

        recordingTime,

        startRecording,

        stopRecording,

        devices,

        selectedDevice,

        setSelectedDevice

    };

}