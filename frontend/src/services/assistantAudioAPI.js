import axios from "axios";

const API = "http://127.0.0.1:8000";

export async function sendAudio(blob) {

    const formData = new FormData();

    formData.append(
        "file",
        blob,
        "voice.webm"
    );

    try {

        const response = await axios.post(

            `${API}/assistant/audio`,

            formData,

            {

                headers: {

                    "Content-Type": "multipart/form-data"

                }

            }

        );

        return response.data;

    }

    catch (error) {

        console.error("Voice API Error:", error);

        throw error;

    }

}