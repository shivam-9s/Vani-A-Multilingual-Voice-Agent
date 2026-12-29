import api from "./api";

export async function sendAudio(blob,language) {
  const data = new FormData();
  data.append("file", blob, "voice.webm");
  return (await api.post("/speech-to-text", data, {params:{language}})).data;
}
