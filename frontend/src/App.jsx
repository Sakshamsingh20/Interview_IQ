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
  BadgePercent,
  Trash2,
  AlertTriangle,
  FileText,
} from "lucide-react";
import { motion } from "framer-motion";

const API_BASE = import.meta.env.VITE_API_URL ?? (import.meta.env.DEV ? "http://127.0.0.1:8001" : "");

function ScoreRing({ value, label, color }) {
  const pct = Math.min(Math.max(Number(value) || 0, 0), 100);
  const r = 34;
  const circ = 2 * Math.PI * r;
  const offset = circ - (pct / 100) * circ;
  return (
    <div className="glass-card rounded-2xl p-4 flex items-center gap-4">
      <div className="relative w-20 h-20 shrink-0 flex items-center justify-center">
        <svg className="w-20 h-20 -rotate-90" viewBox="0 0 80 80">
          <circle cx="40" cy="40" r={r} stroke="rgba(255,255,255,0.08)" strokeWidth="7" fill="none" />
          <circle
            cx="40"
            cy="40"
            r={r}
            stroke={color}
            strokeWidth="7"
            strokeLinecap="round"
            fill="none"
            strokeDasharray={circ}
            strokeDashoffset={offset}
            style={{ transition: "stroke-dashoffset 0.7s cubic-bezier(0.22,1,0.36,1)" }}
          />
        </svg>
        <span className="absolute text-base font-bold tabular-nums text-white">{pct.toFixed(0)}%</span>
      </div>
      <div>
        <div className="text-xs uppercase tracking-wider text-slate-400 font-semibold">{label}</div>
        <div className="text-2xl font-bold tabular-nums mt-0.5" style={{ color }}>
          {pct}%
        </div>
      </div>
    </div>
  );
}

export default function App() {
  const [messages, setMessages] = useState([
    {
      sender: "ai",
      text: "Hello! I am InterviewIQ AI Assistant. Upload your resume on the left to run live ATS & JD diagnostics, or ask me anything below.",
    },
  ]);
  const [question, setQuestion] = useState("");
  const [resumeFile, setResumeFile] = useState(null);
  const [jobDescription, setJobDescription] = useState("");
  const [analysis, setAnalysis] = useState(null);
  const [loading, setLoading] = useState(false);
  const [isRecording, setIsRecording] = useState(false);

  const mediaRecorderRef = useRef(null);
  const audioChunksRef = useRef([]);
  const messagesEndRef = useRef(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  const analyzeResume = async () => {
    if (!resumeFile) {
      alert("Please upload a PDF resume first.");
      return;
    }
    if (!jobDescription.trim()) {
      alert("Please paste a Job Description.");
      return;
    }
    try {
      setLoading(true);
      const formData = new FormData();
      formData.append("file", resumeFile);
      formData.append("job_description", jobDescription);

      const response = await axios.post(`${API_BASE}/resume/analyze`, formData);
      if (response.data.error) {
        alert(response.data.error);
        return;
      }
      setAnalysis(response.data);
    } catch (error) {
      console.error(error);
      alert("Resume Analysis Failed. Please verify the PDF and try again.");
    } finally {
      setLoading(false);
    }
  };

  const sendMessage = async () => {
    if (!question.trim() || loading) return;
    const currentQ = question;
    setMessages((prev) => [...prev, { sender: "user", text: currentQ }]);
    setQuestion("");

    try {
      setLoading(true);
      const formData = new FormData();
      if (resumeFile) formData.append("file", resumeFile);
      formData.append("question", currentQ);

      const response = await axios.post(`${API_BASE}/chat/resume-chat`, formData);
      setMessages((prev) => [
        ...prev,
        { sender: "ai", text: response.data.answer || response.data.error || "No response" },
      ]);
    } catch (error) {
      console.error(error);
      setMessages((prev) => [...prev, { sender: "ai", text: "Error connecting to AI backend." }]);
    } finally {
      setLoading(false);
    }
  };

  const startRecording = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const mediaRecorder = new MediaRecorder(stream);
      mediaRecorderRef.current = mediaRecorder;
      audioChunksRef.current = [];

      mediaRecorder.ondataavailable = (e) => {
        if (e.data.size > 0) audioChunksRef.current.push(e.data);
      };

      mediaRecorder.onstop = async () => {
        const audioBlob = new Blob(audioChunksRef.current, { type: "audio/webm" });
        const formData = new FormData();
        formData.append("audio", audioBlob, "voice.webm");

        try {
          setLoading(true);
          const response = await axios.post(`${API_BASE}/voice-ai/talk`, formData);
          if (response.data.error) {
            alert("Voice AI Backend Error");
            return;
          }
          setMessages((prev) => [
            ...prev,
            { sender: "user", text: response.data.user_text },
            { sender: "ai", text: response.data.ai_response },
          ]);
          window.speechSynthesis.cancel();
          const speech = new SpeechSynthesisUtterance(response.data.ai_response);
          speech.lang = "en-US";
          window.speechSynthesis.speak(speech);
        } catch (error) {
          console.error(error);
          alert("Backend Voice API Error");
        } finally {
          setLoading(false);
        }
      };

      mediaRecorder.start();
      setIsRecording(true);
    } catch (error) {
      console.error(error);
      alert("Microphone Permission Denied");
    }
  };

  const handleVoice = () => {
    if (isRecording) {
      mediaRecorderRef.current?.stop();
      setIsRecording(false);
    } else {
      startRecording();
    }
  };

  const breakdown = analysis?.ats_breakdown;

  return (
    <div className="flex flex-col lg:flex-row h-screen text-white overflow-hidden">
      {/* LEFT MIRROR-GLASS STUDIO */}
      <aside className="w-full lg:w-[430px] glass-panel border-r border-white/10 p-6 overflow-y-auto shrink-0">
        <div className="flex items-center justify-between mb-1">
          <div className="flex items-center gap-2.5">
            <div className="w-2.5 h-2.5 rounded-full bg-emerald-400 shadow-[0_0_12px_#34d399]" />
            <h1 className="text-2xl font-bold tracking-tight bg-gradient-to-r from-white via-blue-100 to-cyan-300 bg-clip-text text-transparent">
              InterviewIQ
            </h1>
          </div>
          <span className="text-[11px] font-semibold px-2.5 py-1 rounded-full bg-blue-500/15 text-blue-300 border border-blue-400/30">
            AI STUDIO
          </span>
        </div>
        <p className="text-xs text-slate-400 mb-6">
          Live ATS Diagnostics &bull; Semantic JD Matching &bull; Gemini Career Coach
        </p>

        {/* UPLOAD */}
        <label className="glass-card flex items-center justify-between gap-3 p-4 rounded-2xl cursor-pointer hover:bg-white/[0.08] transition group">
          <div className="flex items-center gap-3">
            <div className="p-2.5 rounded-xl bg-blue-500/15 text-blue-400 border border-blue-400/25 group-hover:scale-105 transition">
              <Upload size={18} />
            </div>
            <div>
              <div className="text-sm font-semibold text-white">
                {resumeFile ? "Replace Resume PDF" : "Upload Resume (PDF)"}
              </div>
              <div className="text-xs text-slate-400">Parsed live in memory</div>
            </div>
          </div>
          <input
            type="file"
            hidden
            accept=".pdf"
            onChange={(e) => setResumeFile(e.target.files?.[0] || null)}
          />
        </label>

        {resumeFile && (
          <div className="mt-3 px-3.5 py-2 rounded-xl bg-emerald-500/10 border border-emerald-400/25 flex items-center gap-2 text-emerald-300 text-xs">
            <CheckCircle2 size={15} className="shrink-0" />
            <span className="truncate font-medium">{resumeFile.name}</span>
          </div>
        )}

        {/* JOB DESCRIPTION */}
        <div className="mt-5">
          <div className="text-xs uppercase tracking-wider text-slate-400 font-semibold mb-2">
            Target Job Description
          </div>
          <textarea
            placeholder="Paste target role or Job Description here..."
            value={jobDescription}
            onChange={(e) => setJobDescription(e.target.value)}
            className="w-full glass-card rounded-2xl p-3.5 h-32 text-sm text-slate-100 placeholder-slate-500 outline-none resize-none focus:border-blue-400/50 transition"
          />
        </div>

        {/* ANALYZE CTA */}
        <button
          onClick={analyzeResume}
          disabled={loading}
          className="mt-4 w-full py-3.5 px-5 rounded-2xl font-semibold text-sm bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-500 hover:to-indigo-500 shadow-[0_8px_24px_rgba(37,99,235,0.35)] border border-white/15 transition flex items-center justify-center gap-2 disabled:opacity-50 cursor-pointer"
        >
          {loading ? (
            <>
              <Loader2 className="animate-spin" size={17} />
              Analyzing Resume...
            </>
          ) : (
            <>
              <Sparkles size={17} />
              Run Live ATS &amp; JD Analysis
            </>
          )}
        </button>

        {/* RESULTS */}
        {analysis && (
          <motion.div
            initial={{ opacity: 0, y: 8 }}
            animate={{ opacity: 1, y: 0 }}
            className="mt-6 space-y-4"
          >
            <div className="grid grid-cols-1 gap-3">
              <ScoreRing value={analysis.jd_match_score} label="JD Match Score" color="#34d399" />
              <ScoreRing value={analysis.ats_score} label="Live ATS Score" color="#60a5fa" />
            </div>

            {breakdown && (
              <div className="glass-card rounded-2xl p-4 space-y-2.5">
                <div className="flex items-center gap-2 text-xs uppercase tracking-wider text-slate-300 font-semibold mb-1">
                  <BadgePercent size={15} className="text-blue-400" />
                  Live ATS Factor Breakdown
                </div>
                {[
                  ["JD Keyword Alignment", breakdown.keyword_alignment.score, breakdown.keyword_alignment.max],
                  [`Quantified Impact (${breakdown.quantified_impact.count})`, breakdown.quantified_impact.score, breakdown.quantified_impact.max],
                  [`Action Verbs (${breakdown.action_verbs.count})`, breakdown.action_verbs.score, breakdown.action_verbs.max],
                  ["Section Completeness", breakdown.section_completeness.score, breakdown.section_completeness.max],
                  [`Readability (${breakdown.readability.words}w)`, breakdown.readability.score, breakdown.readability.max],
                ].map(([lbl, sc, mx], idx) => (
                  <div key={idx}>
                    <div className="flex justify-between text-xs mb-1">
                      <span className="text-slate-300">{lbl}</span>
                      <span className="tabular-nums text-slate-200 font-semibold">
                        {sc}/{mx}
                      </span>
                    </div>
                    <div className="h-1.5 w-full rounded-full bg-white/10 overflow-hidden">
                      <div
                        className="h-full rounded-full bg-gradient-to-r from-blue-500 to-cyan-400"
                        style={{ width: `${Math.min((sc / mx) * 100, 100)}%` }}
                      />
                    </div>
                  </div>
                ))}
              </div>
            )}

            {(analysis.matched_skills?.length > 0 || analysis.missing_skills?.length > 0) && (
              <div className="glass-card rounded-2xl p-4 space-y-3">
                <div className="text-xs uppercase tracking-wider text-slate-300 font-semibold">
                  JD Keyword Coverage
                </div>
                {analysis.matched_skills?.length > 0 && (
                  <div className="flex flex-wrap gap-1.5">
                    {analysis.matched_skills.map((s, i) => (
                      <span
                        key={i}
                        className="text-[11px] px-2.5 py-0.5 rounded-full bg-emerald-500/15 text-emerald-300 border border-emerald-400/25"
                      >
                        ✓ {s}
                      </span>
                    ))}
                  </div>
                )}
                {analysis.missing_skills?.length > 0 && (
                  <div className="flex flex-wrap gap-1.5">
                    {analysis.missing_skills.map((s, i) => (
                      <span
                        key={i}
                        className="text-[11px] px-2.5 py-0.5 rounded-full bg-rose-500/15 text-rose-300 border border-rose-400/25"
                      >
                        + {s}
                      </span>
                    ))}
                  </div>
                )}
              </div>
            )}

            {analysis.suggestions?.length > 0 && (
              <div className="glass-card rounded-2xl p-4 space-y-2">
                <div className="flex items-center gap-1.5 text-xs uppercase tracking-wider text-amber-300 font-semibold">
                  <AlertTriangle size={14} />
                  Optimization Tips
                </div>
                <ul className="text-xs text-slate-300 space-y-1.5 list-disc pl-4">
                  {analysis.suggestions.map((tip, idx) => (
                    <li key={idx}>{tip}</li>
                  ))}
                </ul>
              </div>
            )}

            <div className="glass-card rounded-2xl p-4">
              <div className="flex items-center gap-2 text-xs uppercase tracking-wider text-slate-300 font-semibold mb-2.5">
                <Brain size={15} className="text-violet-400" />
                Best-Fit Roles
              </div>
              <div className="space-y-2">
                {analysis.suggested_roles?.map((role, index) => (
                  <div
                    key={index}
                    className="flex items-center justify-between px-3 py-2 rounded-xl bg-white/[0.04] border border-white/10"
                  >
                    <span className="text-xs font-semibold text-white">{role[0]}</span>
                    <span className="text-xs font-bold tabular-nums text-emerald-400">{role[1]}%</span>
                  </div>
                ))}
              </div>
            </div>
          </motion.div>
        )}
      </aside>

      {/* RIGHT AI CHAT & VOICE PANEL */}
      <main className="flex-1 flex flex-col min-w-0">
        <header className="glass-panel border-b border-white/10 px-6 py-3.5 flex items-center justify-between">
          <div className="flex items-center gap-2.5">
            <FileText size={16} className="text-blue-400" />
            <span className="text-sm font-semibold text-slate-200">
              {resumeFile ? `Context: ${resumeFile.name}` : "General Career Coach Mode"}
            </span>
          </div>
          <button
            onClick={() =>
              setMessages([{ sender: "ai", text: "Chat cleared. Ask me anything about your resume or upcoming interview!" }])
            }
            className="text-xs px-3 py-1.5 rounded-full glass-card hover:bg-white/10 text-slate-300 flex items-center gap-1.5 cursor-pointer"
          >
            <Trash2 size={13} />
            Clear
          </button>
        </header>

        <div className="flex-1 overflow-y-auto p-6 lg:p-8 space-y-4">
          {messages.map((msg, index) => (
            <motion.div
              key={index}
              initial={{ opacity: 0, y: 8 }}
              animate={{ opacity: 1, y: 0 }}
              className={`max-w-3xl px-5 py-4 rounded-2xl whitespace-pre-wrap break-words text-sm leading-relaxed ${
                msg.sender === "user"
                  ? "ml-auto bg-gradient-to-br from-blue-600/85 to-indigo-600/85 border border-blue-400/30 shadow-[0_8px_24px_rgba(37,99,235,0.25)]"
                  : "glass-card text-slate-100"
              }`}
            >
              {msg.text}
            </motion.div>
          ))}

          {loading && (
            <div className="glass-card px-4 py-3 rounded-2xl w-fit flex items-center gap-2 text-sm text-slate-300">
              <Loader2 className="animate-spin text-blue-400" size={16} />
              AI Thinking...
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>

        <div className="p-4 lg:p-5 glass-panel border-t border-white/10 flex gap-3 items-center">
          <input
            type="text"
            placeholder="Ask anything about your resume or practice an interview question..."
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === "Enter") sendMessage();
            }}
            className="flex-1 glass-card rounded-2xl px-5 py-3.5 text-sm text-white placeholder-slate-400 outline-none focus:border-blue-400/50 transition"
          />
          <button
            onClick={sendMessage}
            className="bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-500 hover:to-indigo-500 p-3.5 rounded-2xl border border-white/15 shadow-lg transition cursor-pointer"
            title="Send message"
          >
            <Send size={18} />
          </button>
          <button
            onClick={handleVoice}
            className={`p-3.5 rounded-2xl border border-white/15 transition cursor-pointer ${
              isRecording
                ? "bg-rose-600 animate-pulse shadow-[0_0_20px_rgba(225,29,72,0.6)]"
                : "glass-card hover:bg-rose-500/20 text-rose-400"
            }`}
            title={isRecording ? "Stop recording" : "Voice interview"}
          >
            {isRecording ? <MicOff size={18} /> : <Mic size={18} />}
          </button>
        </div>
      </main>
    </div>
  );
}
