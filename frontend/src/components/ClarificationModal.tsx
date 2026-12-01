import React, { useState } from 'react';
import { HelpCircle, ArrowRight, X } from 'lucide-react';

interface ClarificationModalProps {
  isOpen: boolean;
  questions: string[];
  reason?: string;
  onSubmit: (answers: Record<string, string>) => void;
  onCancel: () => void;
}

export const ClarificationModal: React.FC<ClarificationModalProps> = ({
  isOpen,
  questions,
  reason,
  onSubmit,
  onCancel
}) => {
  if (!isOpen || questions.length === 0) return null;

  const [answers, setAnswers] = useState<Record<string, string>>({});

  const handleInputChange = (question: string, value: string) => {
    setAnswers((prev) => ({ ...prev, [question]: value }));
  };

  const handleFormSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    onSubmit(answers);
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/75 backdrop-blur-sm animate-fade-in">
      <div className="bg-[#0D1B2A] border border-slate-700 rounded-2xl w-full max-w-lg overflow-hidden shadow-2xl">
        <div className="flex items-center justify-between p-5 border-b border-slate-800 bg-slate-900/60">
          <div className="flex items-center space-x-2.5">
            <div className="p-1.5 rounded-lg bg-sky-500/10 text-sky-400 border border-sky-500/20">
              <HelpCircle className="w-4 h-4" />
            </div>
            <h3 className="text-sm font-bold text-slate-100">
              Requirement Clarification Needed
            </h3>
          </div>
          <button onClick={onCancel} className="text-slate-400 hover:text-slate-200">
            <X className="w-5 h-5" />
          </button>
        </div>

        <form onSubmit={handleFormSubmit} className="p-6 space-y-4 text-xs">
          {reason && (
            <p className="p-3 rounded-xl bg-slate-900/60 border border-slate-800 text-slate-300">
              {reason}
            </p>
          )}

          <div className="space-y-3">
            {questions.map((q, idx) => (
              <div key={idx} className="space-y-1.5">
                <label className="font-semibold text-slate-300 block">
                  {q}
                </label>
                <input
                  type="text"
                  required
                  value={answers[q] || ''}
                  onChange={(e) => handleInputChange(q, e.target.value)}
                  placeholder="Type your answer here..."
                  className="w-full bg-[#060D17] text-slate-100 placeholder-slate-500 rounded-xl p-3 border border-slate-700 focus:border-teal-500 focus:outline-none"
                />
              </div>
            ))}
          </div>

          <div className="flex items-center justify-end space-x-2 pt-3">
            <button
              type="button"
              onClick={onCancel}
              className="px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs font-semibold"
            >
              Cancel
            </button>
            <button
              type="submit"
              className="flex items-center space-x-1.5 px-4 py-2 rounded-xl bg-teal-600 hover:bg-teal-500 text-white text-xs font-bold shadow-md shadow-teal-950/40"
            >
              <span>Submit & Resume Planning</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};
