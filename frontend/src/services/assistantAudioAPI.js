import api from "./api";

export async function sendAudio(blob) {
  const data = new FormData();
  data.append("file", blob, "voice.webm");
  return (await api.post("/assistant/audio", data)).data;
}
