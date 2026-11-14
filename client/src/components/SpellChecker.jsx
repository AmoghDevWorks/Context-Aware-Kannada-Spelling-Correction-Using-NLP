import React, { useState, useEffect } from "react";
import { CopyIcon, CheckIcon, RefreshCwIcon, ArrowRightIcon } from "./icons";
import CandidateModal from "./CandidateModal";
import { checkText, compareModels } from "../utils/api";

const EXAMPLES = [
  "ಅವನು ಸಾಲೆಗೆ ಹೊಗುತ್ತಾನೆ.",
  "ಬಾರತ ನಮ್ಮ ಪವಿತ್ರ ದೇಶ.",
  "ಕಾವೇರಿ ಕರ್ನಾಟಕದ ಜಿವನದಿ ಎಂದು ಪ್ರಸಿದ್ಧವಾಗಿದೆ.",
  "ವಿದ್ಯಾರ್ಥಿಗಳು ಶ್ರದ್ಧೆಯಿಂದ ಪುಸ್ತಕ್ ಓದುತ್ತಾರೆ.",
  "ಕನ್ನಡವು ಭಾರತದ ಪ್ರಮುಖ ದ್ರಾವಿಡ ಭಾಷೆಗಳಲ್ಲಿ ಒಂದಾಗಿದೆ.",
];

export default function SpellChecker({ initialSentence }) {
  const [inputText, setInputText] = useState(initialSentence || EXAMPLES[0]);
  const [selectedModel, setSelectedModel] = useState("combined");
  const [isComparing, setIsComparing] = useState(false);

  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [comparisonResult, setComparisonResult] = useState(null);
  const [activeTokenModal, setActiveTokenModal] = useState(null);
  const [copied, setCopied] = useState(false);

  useEffect(() => {
    if (initialSentence) {
      setInputText(initialSentence);
      setResult(null);
      setComparisonResult(null);
    }
  }, [initialSentence]);

  const handleCheck = async () => {
    if (!inputText.trim()) return;
    setLoading(true);
    try {
      if (isComparing) {
        const comp = await compareModels(inputText.trim());
        setComparisonResult(comp);
      } else {
        const data = await checkText({
          text: inputText.trim(),
          model_type: selectedModel,
        });
        setResult(data);
      }
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleSelectCandidate = (tokenIndex, newWord) => {
    if (!result) return;
    const updatedTokens = result.tokens.map((tok) => {
      if (tok.index === tokenIndex) {
        return { ...tok, replacement: newWord };
      }
      return tok;
    });

    let newText = result.original_text;
    const sorted = [...updatedTokens].sort((a, b) => b.start - a.start);
    const chars = [...newText];
    for (const tok of sorted) {
      if (tok.replacement && tok.replacement !== tok.clean_text) {
        chars.splice(
          tok.start,
          tok.end - tok.start,
          `${tok.prefix_punct}${tok.replacement}${tok.suffix_punct}`
        );
      }
    }

    setResult({
      ...result,
      tokens: updatedTokens,
      corrected_text: chars.join(""),
    });
  };

  const copyText = (text) => {
    navigator.clipboard.writeText(text);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className="space-y-4 max-w-5xl mx-auto">
      {/* Top Controls: Model selector & Compare toggle */}
      <div className="flex flex-wrap items-center justify-between gap-3 text-xs text-zinc-500">
        <div className="flex items-center gap-1.5">
          <span className="font-medium text-zinc-400">Model:</span>
          <select
            value={selectedModel}
            onChange={(e) => setSelectedModel(e.target.value)}
            disabled={isComparing}
            className="px-2.5 py-1 rounded-lg border border-zinc-200 dark:border-zinc-800 bg-white dark:bg-zinc-900 text-zinc-800 dark:text-zinc-200 font-medium focus:outline-hidden cursor-pointer"
          >
            <option value="combined">Model 4: Combined Hybrid (Context + Frequency)</option>
            <option value="contextual">Model 3: Sentence Context LM</option>
            <option value="frequency">Model 2: Word Frequency</option>
            <option value="baseline">Model 1: Dictionary Baseline</option>
          </select>
        </div>

        <label className="flex items-center gap-2 cursor-pointer select-none">
          <input
            type="checkbox"
            checked={isComparing}
            onChange={(e) => {
              setIsComparing(e.target.checked);
              setResult(null);
              setComparisonResult(null);
            }}
            className="rounded border-zinc-300 text-zinc-900 focus:ring-0 cursor-pointer"
          />
          <span className="font-medium text-zinc-600 dark:text-zinc-400">
            Compare all 4 models side-by-side
          </span>
        </label>
      </div>

      {/* Main Minimalist Editor Card */}
      <div className="bg-white dark:bg-zinc-900 border border-zinc-200/90 dark:border-zinc-800 rounded-2xl shadow-xs overflow-hidden">
        <div className="grid grid-cols-1 md:grid-cols-2 divide-y md:divide-y-0 md:divide-x divide-zinc-100 dark:divide-zinc-800">
          {/* Input Box */}
          <div className="p-5 flex flex-col justify-between min-h-[220px]">
            <div>
              <div className="text-[11px] font-semibold text-zinc-400 uppercase tracking-wider mb-2">
                Input Kannada Text
              </div>
              <textarea
                rows={5}
                value={inputText}
                onChange={(e) => setInputText(e.target.value)}
                placeholder="Type or paste Kannada text here..."
                className="w-full bg-transparent border-0 focus:outline-hidden text-base sm:text-lg font-kannada text-zinc-900 dark:text-zinc-100 placeholder:text-zinc-300 dark:placeholder:text-zinc-600 resize-none leading-relaxed"
              />
            </div>

            {/* Input Footer: Counts & Action */}
            <div className="pt-3 border-t border-zinc-100 dark:border-zinc-800 flex items-center justify-between text-xs text-zinc-400">
              <span>{inputText.trim().split(/\s+/).filter(Boolean).length} words</span>
              <div className="flex items-center gap-2">
                {inputText && (
                  <button
                    onClick={() => {
                      setInputText("");
                      setResult(null);
                      setComparisonResult(null);
                    }}
                    className="text-zinc-400 hover:text-zinc-600 px-2 py-1 transition cursor-pointer"
                  >
                    Clear
                  </button>
                )}
                <button
                  onClick={handleCheck}
                  disabled={loading || !inputText.trim()}
                  className="px-4 py-1.5 rounded-xl bg-zinc-900 dark:bg-zinc-100 hover:bg-zinc-800 dark:hover:bg-white text-white dark:text-zinc-900 font-medium text-xs transition disabled:opacity-40 cursor-pointer flex items-center gap-1.5"
                >
                  {loading ? (
                    <>
                      <RefreshCwIcon className="w-3.5 h-3.5 animate-spin" />
                      <span>Checking...</span>
                    </>
                  ) : (
                    <span>Check Spelling</span>
                  )}
                </button>
              </div>
            </div>
          </div>

          {/* Output Box */}
          <div className="p-5 flex flex-col justify-between min-h-[220px] bg-zinc-50/50 dark:bg-zinc-900/50">
            <div>
              <div className="flex items-center justify-between text-[11px] font-semibold text-zinc-400 uppercase tracking-wider mb-2">
                <span>Corrected Result</span>
                {result && (
                  <span
                    className={`font-semibold ${
                      result.error_count > 0 ? "text-amber-600" : "text-emerald-600"
                    }`}
                  >
                    {result.error_count > 0
                      ? `${result.error_count} error${result.error_count > 1 ? "s" : ""} detected`
                      : "No errors detected"}
                  </span>
                )}
              </div>

              {/* Corrected Content */}
              {result && !isComparing ? (
                <div className="text-base sm:text-lg font-kannada leading-relaxed text-zinc-900 dark:text-zinc-100">
                  {result.tokens.map((tok, idx) => {
                    if (tok.is_error) {
                      return (
                        <button
                          key={idx}
                          onClick={() => setActiveTokenModal(tok)}
                          className="inline-flex items-center gap-1 mx-0.5 px-1.5 py-0.5 rounded-md bg-rose-50 dark:bg-rose-950/60 text-rose-700 dark:text-rose-300 border-b-2 border-rose-400 hover:bg-rose-100 transition cursor-pointer font-medium"
                          title="Click to view candidate options"
                        >
                          <span className="line-through opacity-60 text-xs">
                            {tok.clean_text}
                          </span>
                          <ArrowRightIcon className="w-2.5 h-2.5 text-zinc-400" />
                          <span className="font-bold text-emerald-700 dark:text-emerald-400">
                            {tok.replacement}
                          </span>
                        </button>
                      );
                    }
                    return (
                      <span key={idx} className="text-zinc-800 dark:text-zinc-200">
                        {tok.text}{" "}
                      </span>
                    );
                  })}
                </div>
              ) : isComparing && comparisonResult ? (
                <div className="text-xs text-zinc-500 py-6 text-center">
                  See the 4-model comparison results below
                </div>
              ) : (
                <div className="text-zinc-400 dark:text-zinc-600 text-sm py-10 text-center">
                  Corrected text and recommendations will appear here...
                </div>
              )}
            </div>

            {/* Output Footer */}
            {result && !isComparing && (
              <div className="pt-3 border-t border-zinc-100 dark:border-zinc-800 flex justify-end">
                <button
                  onClick={() => copyText(result.corrected_text)}
                  className="px-3 py-1 rounded-lg text-xs font-medium text-zinc-700 dark:text-zinc-300 hover:bg-zinc-200/80 dark:hover:bg-zinc-800 transition flex items-center gap-1.5 cursor-pointer"
                >
                  {copied ? (
                    <>
                      <CheckIcon className="w-3.5 h-3.5 text-emerald-600" />
                      <span className="text-emerald-600">Copied!</span>
                    </>
                  ) : (
                    <>
                      <CopyIcon className="w-3.5 h-3.5" />
                      <span>Copy</span>
                    </>
                  )}
                </button>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Quick Example Pills */}
      <div className="flex flex-wrap items-center gap-2 pt-1">
        <span className="text-xs text-zinc-400">Examples:</span>
        {EXAMPLES.map((ex, idx) => (
          <button
            key={idx}
            onClick={() => {
              setInputText(ex);
              setResult(null);
              setComparisonResult(null);
            }}
            className="text-xs px-2.5 py-1 rounded-lg border border-zinc-200/70 dark:border-zinc-800 bg-white dark:bg-zinc-900 text-zinc-600 dark:text-zinc-300 hover:border-zinc-400 transition cursor-pointer font-kannada"
          >
            {ex}
          </button>
        ))}
      </div>

      {/* Clean 4-Model Comparison View (only when isComparing is true) */}
      {isComparing && comparisonResult && (
        <div className="mt-6 space-y-3">
          <div className="text-xs font-semibold text-zinc-500 uppercase tracking-wider">
            Comparison Across All 4 Models:
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            {Object.entries(comparisonResult.models).map(([key, m]) => (
              <div
                key={key}
                className="p-4 rounded-xl border border-zinc-200 dark:border-zinc-800 bg-white dark:bg-zinc-900"
              >
                <div className="flex items-center justify-between text-xs mb-2">
                  <span className="font-semibold text-zinc-900 dark:text-zinc-100">
                    {m.name}
                  </span>
                  <span className="text-zinc-400 text-[11px]">
                    {m.error_count} error{m.error_count !== 1 ? "s" : ""}
                  </span>
                </div>
                <p className="text-base font-kannada text-zinc-800 dark:text-zinc-200 leading-relaxed">
                  {m.corrected_text}
                </p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Candidate Inspector Modal */}
      {activeTokenModal && (
        <CandidateModal
          token={activeTokenModal}
          onClose={() => setActiveTokenModal(null)}
          onSelectCandidate={handleSelectCandidate}
        />
      )}
    </div>
  );
}
