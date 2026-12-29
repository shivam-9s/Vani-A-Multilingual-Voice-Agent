import { useRef, useState, useEffect } from "react";

export default function useRecorder() {
  const ref = useRef(null);
  const timer = useRef(null);
  const mounted = useRef(false);
  const [recording, setRecording] = useState(false);
  const [recordingTime, setRecordingTime] = useState(0);
  const [devices, setDevices] = useState([]);
  const [selectedDevice, setSelectedDevice] = useState(localStorage.getItem("vani_microphone") || "");

  async function refresh() {
    const all = await navigator.mediaDevices.enumerateDevices();
    if (mounted.current) setDevices(all.filter(d => d.kind === "audioinput"));
  }
  useEffect(() => {
    mounted.current = true;
    refresh().catch(() => {});
    return () => {
      mounted.current = false;
      clearInterval(timer.current);
      ref.current?.stream.getTracks().forEach(track => track.stop());
    };
  }, []);

  async function startRecording() {
    window.speechSynthesis?.cancel();
    const stream = await navigator.mediaDevices.getUserMedia({
      audio: {deviceId: selectedDevice || undefined, echoCancellation: true, noiseSuppression: true}
    });
    try {
      if (!mounted.current) throw new Error("Closed");
      const recorder = new MediaRecorder(stream);
      const chunks = [];
      recorder.ondataavailable = e => { if (e.data.size) chunks.push(e.data); };
      ref.current = recorder;
      recorder.onstop = () => {
        stream.getTracks().forEach(track => track.stop());
        clearInterval(timer.current);
        if (mounted.current) setRecording(false);
        recorder.finish?.(new Blob(chunks, {type: recorder.mimeType}));
      };
      recorder.start(250);
      refresh().catch(() => {});
      setRecordingTime(0);
      setRecording(true);
      timer.current = setInterval(() => setRecordingTime(t => t + 1), 1000);
    } catch (error) {
      stream.getTracks().forEach(track => track.stop());
      throw error;
    }
  }
  function stopRecording() {
    return new Promise(resolve => {
      const recorder = ref.current;
      if (recorder?.state !== "recording") return resolve(null);
      recorder.finish = resolve;
      recorder.stop();
    });
  }
  return {recording, recordingTime, devices, selectedDevice, setSelectedDevice, startRecording, stopRecording};
}
