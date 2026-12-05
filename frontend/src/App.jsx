import { useState, useRef, useEffect } from "react";
import axios from "axios";

import {
  Mic,
  MicOff,
  Send,
  Upload,
  Brain,
  Sparkles,
  Loader2,
  CheckCircle2,
  BadgePercent
} from "lucide-react";

import { motion } from "framer-motion";

const API_BASE = import.meta.env.VITE_API_URL ?? (import.meta.env.DEV ? "http://127.0.0.1:8001" : "");

export default function App() {

  // =====================================================
  // STATES
  // =====================================================

  const [messages, setMessages] = useState([
    {
      sender: "ai",
      text: "Hello 👋 I am InterviewIQ AI Assistant"
    }
  ]);

  const [question, setQuestion] = useState("");

  const [jobDescription, setJobDescription] =
    useState("");

  const [resumeFile, setResumeFile] =
    useState(null);

  const [loading, setLoading] =
    useState(false);

  const [analysis, setAnalysis] =
    useState(null);

  const [isRecording, setIsRecording] =
    useState(false);

  const mediaRecorderRef = useRef(null);

  const audioChunksRef = useRef([]);

  const messagesEndRef = useRef(null);

  // =====================================================
  // AUTO SCROLL
  // =====================================================

  useEffect(() => {

    messagesEndRef.current?.scrollIntoView({
      behavior: "smooth"
    });

  }, [messages]);

  // =====================================================
  // ANALYZE RESUME
  // =====================================================

  const analyzeResume = async () => {

    if (!resumeFile) {
      alert("Upload Resume First");
      return;
    }

    setLoading(true);

    try {

      const formData = new FormData();

      formData.append("file", resumeFile);

      formData.append(
        "job_description",
        jobDescription || "software developer"
      );

      const response = await axios.post(
        `${API_BASE}/resume/analyze`,
        formData
      );

      setAnalysis(response.data);

    } catch (error) {

      console.log(error);

      alert("Resume Analysis Failed");
    }

    setLoading(false);
  };

  // =====================================================
  // SEND TEXT MESSAGE
  // =====================================================

  const sendMessage = async () => {

    if (!resumeFile) {
      alert("Please upload resume first");
      return;
    }

    if (!question.trim()) return;

    const userQuestion = question;

    setMessages(prev => [
      ...prev,
      {
        sender: "user",
        text: userQuestion
      }
    ]);

    setQuestion("");

    setLoading(true);

    try {

      const formData = new FormData();

      formData.append("file", resumeFile);

      formData.append(
        "question",
        userQuestion
      );

      const response = await axios.post(
        `${API_BASE}/chat/resume-chat`,
        formData
      );

      let aiText = "";

      if (typeof response.data.answer === "string") {

        aiText = response.data.answer;

      } else if (
        typeof response.data.answer === "object"
      ) {

        aiText = JSON.stringify(
          response.data.answer,
          null,
          2
        );

      } else {

        aiText =
          "AI could not generate response.";
      }

      // TEXT ONLY RESPONSE

      setMessages(prev => [
        ...prev,
        {
          sender: "ai",
          text: aiText
        }
      ]);

    } catch (error) {

      console.log(error);

      alert("AI Chat Failed");
    }

    setLoading(false);
  };

  // =====================================================
  // START RECORDING
  // =====================================================

  const startRecording = async () => {

    try {

      // STOP OLD AI VOICE
      window.speechSynthesis.cancel();

      const stream =
        await navigator.mediaDevices.getUserMedia({
          audio: true
        });

      const mediaRecorder =
        new MediaRecorder(stream);

      mediaRecorderRef.current =
        mediaRecorder;

      audioChunksRef.current = [];

      mediaRecorder.ondataavailable =
        event => {

          if (event.data.size > 0) {

            audioChunksRef.current.push(
              event.data
            );
          }
        };

      mediaRecorder.onstop = async () => {

        try {

          const audioBlob = new Blob(
            audioChunksRef.current,
            {
              type: "audio/webm"
            }
          );

          const formData = new FormData();

          formData.append(
            "audio",
            audioBlob,
            "voice.webm"
          );

          setLoading(true);

          const response = await axios.post(
            `${API_BASE}/voice-ai/talk`,
            formData,
            {
              headers: {
                "Content-Type":
                  "multipart/form-data"
              }
            }
          );

          console.log(response.data);

          // =====================================
          // ERROR CHECK
          // =====================================

          if (response.data.error) {

            console.log(response.data.error);

            alert(
              "Voice AI Backend Error"
            );

            setLoading(false);

            return;
          }

          // =====================================
          // SHOW MESSAGES
          // =====================================

          setMessages(prev => [
            ...prev,
            {
              sender: "user",
              text: response.data.user_text
            },
            {
              sender: "ai",
              text: response.data.ai_response
            }
          ]);

          // =====================================
          // AI VOICE RESPONSE
          // =====================================

          window.speechSynthesis.cancel();

          const speech =
            new SpeechSynthesisUtterance(
              response.data.ai_response
            );

          speech.lang = "en-US";

          speech.rate = 1;

          speech.pitch = 1;

          speech.volume = 1;

          window.speechSynthesis.speak(
            speech
          );

        } catch (error) {

          console.log(error);

          alert(
            "Backend Voice API Error"
          );
        }

        setLoading(false);
      };

      mediaRecorder.start();

      setIsRecording(true);

    } catch (error) {

      console.log(error);

      alert(
        "Microphone Permission Denied"
      );
    }
  };

  // =====================================================
  // STOP RECORDING
  // =====================================================

  const stopRecording = () => {

    if (mediaRecorderRef.current) {

      mediaRecorderRef.current.stop();

      setIsRecording(false);
    }
  };

  // =====================================================
  // TOGGLE VOICE
  // =====================================================

  const handleVoice = () => {

    if (isRecording) {

      stopRecording();

    } else {

      startRecording();
    }
  };

  // =====================================================
  // UI
  // =====================================================

  return (

    <div className="flex h-screen bg-slate-950 text-white overflow-hidden">

      {/* SIDEBAR */}

      <div className="w-96 bg-slate-900 border-r border-slate-800 p-5 overflow-y-auto shrink-0">

        <h1 className="text-4xl font-bold mb-2">
          InterviewIQ
        </h1>

        <p className="text-slate-400 mb-8">
          AI Resume Analyzer + Career Coach
        </p>

        {/* UPLOAD */}

        <label className="flex items-center justify-center gap-2 bg-slate-800 p-4 rounded-2xl cursor-pointer hover:bg-slate-700 transition">

          <Upload size={18} />

          Upload Resume

          <input
            type="file"
            hidden
            accept=".pdf"
            onChange={(e) =>
              setResumeFile(
                e.target.files[0]
              )
            }
          />
        </label>

        {resumeFile && (

          <div className="mt-4 flex items-center gap-2 text-green-400">

            <CheckCircle2 size={18} />

            <p className="text-sm break-all">
              {resumeFile.name}
            </p>

          </div>
        )}

        {/* JOB DESCRIPTION */}

        <textarea
          placeholder="Paste Job Description..."
          value={jobDescription}
          onChange={(e) =>
            setJobDescription(
              e.target.value
            )
          }
          className="w-full mt-6 bg-slate-800 border border-slate-700 rounded-2xl p-4 h-40 outline-none resize-none"
        />

        {/* ANALYZE */}

        <button
          onClick={analyzeResume}
          disabled={loading}
          className="mt-5 w-full bg-blue-600 hover:bg-blue-700 p-4 rounded-2xl font-semibold transition disabled:opacity-50"
        >

          {loading ? (

            <div className="flex items-center justify-center gap-2">

              <Loader2
                className="animate-spin"
                size={18}
              />

              Loading...

            </div>

          ) : (
            "Analyze Resume"
          )}

        </button>

        {/* RESULTS */}

        {analysis && (

          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            className="mt-8 space-y-5"
          >

            {/* JD SCORE */}

            <div className="bg-slate-800 p-5 rounded-3xl">

              <div className="flex items-center gap-2 mb-3">

                <Brain />

                <h2 className="font-bold text-lg">
                  JD Match Score
                </h2>

              </div>

              <p className="text-5xl font-bold text-green-400">
                {analysis.jd_match_score}%
              </p>

            </div>

            {/* ATS SCORE */}

            <div className="bg-slate-800 p-5 rounded-3xl">

              <div className="flex items-center gap-2 mb-3">

                <BadgePercent />

                <h2 className="font-bold text-lg">
                  ATS Score
                </h2>

              </div>

              <p className="text-5xl font-bold text-blue-400">
                {analysis.ats_score}%
              </p>

            </div>

            {/* ROLES */}

            <div className="bg-slate-800 p-5 rounded-3xl">

              <div className="flex items-center gap-2 mb-3">

                <Sparkles />

                <h2 className="font-bold text-lg">
                  Suggested Roles
                </h2>

              </div>

              <div className="space-y-2">

                {analysis.suggested_roles?.map(
                  (role, index) => (

                    <div
                      key={index}
                      className="bg-slate-700 p-3 rounded-xl"
                    >

                      <p className="font-semibold">
                        {role[0]}
                      </p>

                      <p className="text-green-400 text-sm">
                        Match: {role[1]}%
                      </p>

                    </div>
                  )
                )}

              </div>

            </div>

          </motion.div>
        )}

      </div>

      {/* CHAT */}

      <div className="flex-1 flex flex-col min-w-0">

        {/* CHAT AREA */}

        <div className="flex-1 overflow-y-auto p-8 space-y-5">

          {messages.map((msg, index) => (

            <motion.div
              key={index}
              initial={{
                opacity: 0,
                y: 10
              }}
              animate={{
                opacity: 1,
                y: 0
              }}
              className={`max-w-3xl p-5 rounded-3xl whitespace-pre-wrap break-words ${
                msg.sender === "user"
                  ? "ml-auto bg-blue-600"
                  : "bg-slate-800"
              }`}
            >

              {msg.text}

            </motion.div>

          ))}

          {loading && (

            <div className="bg-slate-800 p-4 rounded-2xl w-fit flex items-center gap-2">

              <Loader2
                className="animate-spin"
                size={18}
              />

              AI Thinking...

            </div>
          )}

          <div ref={messagesEndRef} />

        </div>

        {/* INPUT */}

        <div className="p-5 border-t border-slate-800 flex gap-3 bg-slate-900">

          <input
            type="text"
            placeholder="Ask anything about your resume..."
            value={question}
            onChange={(e) =>
              setQuestion(e.target.value)
            }
            className="flex-1 bg-slate-950 border border-slate-700 rounded-2xl px-5 py-4 outline-none"
          />

          {/* SEND BUTTON */}

          <button
            onClick={sendMessage}
            className="bg-blue-600 hover:bg-blue-700 px-5 rounded-2xl"
          >

            <Send />

          </button>

          {/* VOICE BUTTON */}

          <button
            onClick={handleVoice}
            className={`px-5 rounded-2xl transition ${
              isRecording
                ? "bg-red-800"
                : "bg-red-600 hover:bg-red-700"
            }`}
          >

            {isRecording ? (
              <MicOff />
            ) : (
              <Mic />
            )}

          </button>

        </div>

      </div>

    </div>
  );
}