import React, { useState, useEffect } from 'react';
import { 
  Sparkles, 
  Mic, 
  MicOff, 
  Play, 
  ListFilter, 
  ArrowRight, 
  Lightbulb,
  Zap,
  RotateCcw
} from 'lucide-react';

interface GoalInputHeroProps {
  onGeneratePlan: (prompt: string) => void;
  onRunWorkflow: (prompt: string) => void;
  isLoading: boolean;
}

export const GoalInputHero: React.FC<GoalInputHeroProps> = ({
  onGeneratePlan,
  onRunWorkflow,
  isLoading
}) => {
  const [prompt, setPrompt] = useState('');
  const [isListening, setIsListening] = useState(false);
  const [voiceSupported, setVoiceSupported] = useState(true);

  useEffect(() => {
    if (!('webkitSpeechRecognition' in window) && !('SpeechRecognition' in window)) {
      setVoiceSupported(false);
    }
  }, []);

  const toggleVoiceInput = () => {
    if (!voiceSupported) {
      alert("Web Speech API is not supported in this browser. Please use Chrome, Edge, or Safari.");
      return;
    }

    const SpeechRecognition = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;
    if (!SpeechRecognition) return;

    if (isListening) {
      setIsListening(false);
      return;
    }

    try {
      const recognition = new SpeechRecognition();
      recognition.continuous = false;
      recognition.interimResults = false;
      recognition.lang = 'en-US';

      recognition.onstart = () => {
        setIsListening(true);
      };

      recognition.onresult = (event: any) => {
        const transcript = event.results[0][0].transcript;
        setPrompt((prev) => (prev ? `${prev} ${transcript}` : transcript));
        setIsListening(false);
      };

      recognition.onerror = (err: any) => {
        console.warn('Speech recognition error:', err);
        setIsListening(false);
      };

      recognition.onend = () => {
        setIsListening(false);
      };

      recognition.start();
    } catch (e) {
      console.error('Speech recognition exception:', e);
      setIsListening(false);
    }
  };

  const samplePrompts = [
    { label: 'Final Year Project Prep', text: 'Prepare my final year project for submission.' },
    { label: '10-Task Excel Tracker', text: 'Create a project task tracker in Excel with 10 tasks.' },
    { label: 'Organize Workspace', text: 'Organize my project folder.' },
    { label: '5-Slide AI Presentation', text: 'Create a 5-slide presentation about my AI project.' },
    { label: 'Forced Replan Demo', text: 'Create a 5-slide presentation about my AI project (Forced Validation Replan Demo)' }
  ];

  return (
    <div className="glass-panel rounded-2xl p-6 relative overflow-hidden border border-slate-700/60 shadow-xl shadow-slate-950/30">
      {/* Subtle Background Glow */}
      <div className="absolute top-0 right-0 w-96 h-96 bg-teal-500/5 rounded-full blur-3xl pointer-events-none" />
      <div className="absolute bottom-0 left-0 w-80 h-80 bg-sky-500/5 rounded-full blur-3xl pointer-events-none" />

      <div className="relative z-10 space-y-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <span className="p-1.5 rounded-lg bg-teal-500/10 text-teal-400 border border-teal-500/20">
              <Sparkles className="w-4 h-4" />
            </span>
            <h2 className="text-base font-semibold text-slate-100">
              Autonomous Desktop Productivity Agent
            </h2>
          </div>
          <span className="text-xs text-slate-400 flex items-center space-x-1 font-mono">
            <span className="w-2 h-2 rounded-full bg-teal-400 animate-ping mr-1" />
            8 Cooperative Agents Ready
          </span>
        </div>

        {/* Input Box with Voice Button */}
        <div className="relative flex items-center">
          <textarea
            value={prompt}
            onChange={(e) => setPrompt(e.target.value)}
            placeholder="What high-level goal do you want to accomplish? (e.g. 'Prepare my final year project for submission' or 'Create a 10-task Excel tracker')..."
            rows={3}
            className="w-full bg-[#0B132B]/80 text-slate-100 placeholder-slate-400 text-sm rounded-xl p-4 pr-24 border border-slate-700 focus:border-teal-500 focus:ring-1 focus:ring-teal-500/50 outline-none resize-none transition-all"
            onKeyDown={(e) => {
              if (e.key === 'Enter' && (e.metaKey || e.ctrlKey)) {
                onRunWorkflow(prompt);
              }
            }}
          />

          {/* Voice Input Button */}
          <button
            type="button"
            onClick={toggleVoiceInput}
            title={voiceSupported ? (isListening ? "Listening... Click to stop" : "Click to speak via Web Speech API") : "Voice recognition not supported"}
            className={`absolute right-3 top-3 p-2.5 rounded-xl border transition-all ${
              isListening
                ? 'bg-rose-500 text-white border-rose-400 animate-bounce shadow-lg shadow-rose-500/40'
                : 'bg-slate-800/80 hover:bg-slate-700 text-slate-300 border-slate-700'
            }`}
          >
            {isListening ? <Mic className="w-5 h-5 animate-pulse" /> : <Mic className="w-5 h-5 text-teal-400" />}
          </button>
        </div>

        {/* Action Controls */}
        <div className="flex flex-wrap items-center justify-between gap-3 pt-1">
          {/* Quick Prompt Chips */}
          <div className="flex flex-wrap items-center gap-1.5">
            <span className="text-xs text-slate-400 flex items-center mr-1">
              <Lightbulb className="w-3 h-3 mr-1 text-amber-400" />
              Quick:
            </span>
            {samplePrompts.map((chip, idx) => (
              <button
                key={idx}
                type="button"
                onClick={() => setPrompt(chip.text)}
                className="text-[11px] px-2.5 py-1 rounded-lg bg-slate-800/70 hover:bg-slate-700 text-slate-300 hover:text-teal-300 border border-slate-700/60 transition-all active:scale-95"
              >
                {chip.label}
              </button>
            ))}
          </div>

          {/* Buttons */}
          <div className="flex items-center space-x-2.5">
            {prompt && (
              <button
                type="button"
                onClick={() => setPrompt('')}
                className="p-2 text-slate-400 hover:text-slate-200 text-xs transition-colors"
                title="Clear input"
              >
                <RotateCcw className="w-4 h-4" />
              </button>
            )}

            <button
              type="button"
              disabled={!prompt.trim() || isLoading}
              onClick={() => onGeneratePlan(prompt)}
              className="flex items-center space-x-1.5 px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-200 hover:text-white text-xs font-semibold border border-slate-700 transition-all disabled:opacity-50 disabled:cursor-not-allowed"
            >
              <ListFilter className="w-3.5 h-3.5 text-sky-400" />
              <span>Generate Plan</span>
            </button>

            <button
              type="button"
              disabled={!prompt.trim() || isLoading}
              onClick={() => onRunWorkflow(prompt)}
              className="flex items-center space-x-2 px-5 py-2 rounded-xl bg-gradient-to-r from-[#2E7D6B] to-[#1F3A5F] hover:from-[#246556] hover:to-[#172C48] text-white text-xs font-bold shadow-lg shadow-teal-950/40 border border-teal-500/40 transition-all transform active:scale-95 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {isLoading ? (
                <>
                  <div className="w-3.5 h-3.5 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                  <span>Agents Working...</span>
                </>
              ) : (
                <>
                  <Zap className="w-3.5 h-3.5 text-teal-300" />
                  <span>Execute Multi-Agent Goal</span>
                  <ArrowRight className="w-3.5 h-3.5 text-teal-200" />
                </>
              )}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};
