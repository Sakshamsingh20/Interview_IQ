import React, { useState } from "react";
import axios from "axios";

const API_BASE = import.meta.env.VITE_API_URL ?? (import.meta.env.DEV ? "http://127.0.0.1:8001" : "");

export default function VoiceResumeChat() {

    const [question, setQuestion] = useState("");
    const [answer, setAnswer] = useState("");
    const [file, setFile] = useState(null);
    const [loading, setLoading] = useState(false);

    // =========================================
    // START VOICE
    // =========================================

    const startListening = () => {

    const SpeechRecognition =
        window.SpeechRecognition ||
        window.webkitSpeechRecognition;

    if (!SpeechRecognition) {
        alert("Speech Recognition not supported");
        return;
    }

    const recognition = new SpeechRecognition();

    recognition.lang = "en-US";

    recognition.continuous = false;

    recognition.interimResults = false;

    setIsListening(true);

    recognition.start();

    recognition.onresult = (event) => {

        const transcript =
            event.results[0][0].transcript;

        // PUT TEXT INTO INPUT BOX
        setMessage(transcript);

        setIsListening(false);

        recognition.stop();

        // AUTO SEND TO AI
        sendMessage(transcript);
    };

    recognition.onerror = () => {

        setIsListening(false);

        recognition.stop();
    };

    recognition.onend = () => {

        setIsListening(false);
    };
};
    // =========================================
    // ASK AI
    // =========================================

    const askAI = async (voiceQuestion = question) => {

        if (!file) {
            alert("Please upload resume");
            return;
        }

        setLoading(true);

        try {

            const formData = new FormData();

            formData.append("file", file);

            formData.append(
                "question",
                voiceQuestion
            );

            const response = await axios.post(
                `${API_BASE}/chat/resume-chat`,
                formData
            );

            const aiAnswer = response.data.answer;

            setAnswer(aiAnswer);

            // =====================================
            // SPEAK RESPONSE
            // =====================================

            const speech =
                new SpeechSynthesisUtterance(aiAnswer);

            speech.lang = "en-US";

            speechSynthesis.speak(speech);

        } catch (error) {

            console.log(error);

            alert("Error talking to AI");
        }

        setLoading(false);
    };

    return (

        <div style={{ padding: "20px" }}>

            <h1>InterviewIQ Voice AI</h1>

            {/* Upload Resume */}

            <input
                type="file"
                accept=".pdf"
                onChange={(e) =>
                    setFile(e.target.files[0])
                }
            />

            <br /><br />

            {/* Text Input */}

            <input
                type="text"
                value={question}
                onChange={(e) =>
                    setQuestion(e.target.value)
                }
                placeholder="Ask question..."
                style={{
                    width: "300px",
                    padding: "10px"
                }}
            />

            <br /><br />

            {/* Ask Button */}

            <button onClick={() => askAI()}>
                Ask AI
            </button>

            {/* Voice Button */}

            <button
                onClick={startListening}
                style={{
                    marginLeft: "10px"
                }}
            >
                🎤 Speak
            </button>

            <br /><br />

            {loading && <p>Thinking...</p>}

            {/* AI Response */}

            <div
                style={{
                    background: "#eee",
                    padding: "15px",
                    borderRadius: "10px"
                }}
            >
                {answer}
            </div>

        </div>
    );
}