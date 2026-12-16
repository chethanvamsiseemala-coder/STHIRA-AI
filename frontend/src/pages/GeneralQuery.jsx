
import React, { useState } from "react";
import { MessageSquareText, Send, Sparkles } from "lucide-react";
import InvestigationLayout from "../components/InvestigationLayout";

const suggestions = [
  "What documents should I check before buying land?",
  "What is an Encumbrance Certificate?",
  "How can I verify land ownership records?",
  "What approvals are required for a property?",
];

export default function GeneralQuery() {
  const [question, setQuestion] = useState("");

  function handleSubmit(event) {
    event.preventDefault();

    if (!question.trim()) return;

    // Backend integration will be added after the API contract is confirmed.
    alert("Your question form is ready. AI query integration is pending.");
  }

  return (
    <InvestigationLayout
      title="General Property Query"
      description="Ask questions about property documents, land records, ownership and due diligence."
      icon={MessageSquareText}
      submitLabel="Submit Question"
      onSubmit={() => {
        document.getElementById("general-query-form")?.requestSubmit();
      }}
    >
      <form id="general-query-form" onSubmit={handleSubmit}>
        <label className="mb-3 block text-sm font-medium text-slate-200">
          What would you like to know?
        </label>

        <textarea
          value={question}
          onChange={(event) => setQuestion(event.target.value)}
          placeholder="Ask your property-related question here..."
          rows={6}
          maxLength={2000}
          className="w-full resize-y rounded-xl border border-white/10 bg-[#080F1D] p-4 text-sm text-white outline-none transition placeholder:text-slate-600 focus:border-cyan-300/50 focus:ring-2 focus:ring-cyan-300/10"
          required
        />

        <div className="mt-2 flex justify-between text-xs text-slate-500">
          <span>Be specific for a more useful response.</span>
          <span>{question.length}/2000</span>
        </div>
      </form>

      <div className="mt-8">
        <div className="mb-4 flex items-center gap-2">
          <Sparkles size={16} className="text-cyan-300" />
          <h3 className="text-sm font-semibold text-white">
            Suggested questions
          </h3>
        </div>

        <div className="space-y-2">
          {suggestions.map((suggestion) => (
            <button
              key={suggestion}
              type="button"
              onClick={() => setQuestion(suggestion)}
              className="flex w-full items-center justify-between gap-3 rounded-xl border border-white/[0.07] bg-white/[0.02] p-3 text-left text-xs leading-5 text-slate-400 transition hover:border-cyan-300/20 hover:bg-cyan-300/[0.04] hover:text-cyan-200"
            >
              <span>{suggestion}</span>
              <Send size={14} className="shrink-0" />
            </button>
          ))}
        </div>
      </div>
    </InvestigationLayout>
  );
}