import React, { useState } from "react";
import {
  SparklesIcon,
  CheckIcon,
  AlertCircleIcon,
  SlidersIcon,
  CopyIcon,
  RefreshCwIcon,
  ArrowRightIcon,
} from "./icons";
import CandidateModal from "./CandidateModal";
import { checkText, compareModels } from "../utils/api";

const PRESET_EXAMPLES = [
  {
    label: "ಹ್ರಸ್ವ/ದೀರ್ಘ & ಅಕ್ಷರ ದೋಷ (Vowel Length & Sibilant)",
    text: "ಅವನು ಸಾಲೆಗೆ ಹೊಗುತ್ತಾನೆ.",
  },
  {
    label: "ಮಹಾಪ್ರಾಣ ದೋಷ (Aspirated Mahaprana)",
    text: "ಬಾರತ ನಮ್ಮ ಪವಿತ್ರ ದೇಶ ಮತ್ತು ಕಷ್ಟಪಟ್ಟು ದುಡಿದರೆ ಸುಕ ಸಿಗುತ್ತದೆ.",
  },
  {
    label: "ಹ್ರಸ್ವ-ದೀರ್ಘ ಸ್ವರ (Short-Long Vowel ಿ vs ೀ)",
    text: "ಕಾವೇರಿ ಕರ್ನಾಟಕದ ಜಿವನದಿ ಎಂದು ಪ್ರಸಿದ್ಧವಾಗಿದೆ.",
  },
  {
    label: "ಅಂತ್ಯ ಹಲಂತ ಲೋಪ (Halanta Omission)",
    text: "ವಿದ್ಯಾರ್ಥಿಗಳು ಶ್ರದ್ಧೆಯಿಂದ ಪುಸ್ತಕ್ ಓದುತ್ತಾರೆ.",
  },
  {
    label: "ಶ/ಸ ತಾಲವ್ಯ ದೋಷ (Sibilant Confusion)",
    text: "ನಾವು ಪರಿಸರದಲ್ಲಿ ಸುದ್ಧ ಗಾಳಿ ಬಯಸುತ್ತೇವೆ.",
  },
  {
    label: "ಶುದ್ಧ ವಾಕ್ಯ - ನಿಯಂತ್ರಣ ಪರೀಕ್ಷೆ (Clean Sentence Control)",
    text: "ಕನ್ನಡವು ಭಾರತದ ಪ್ರಮುಖ ದ್ರಾವಿಡ ಭಾಷೆಗಳಲ್ಲಿ ಒಂದಾಗಿದೆ.",
  },
];

export default function SpellChecker({ initialSentence }) {
  const [inputText, setInputText] = useState(initialSentence || "ಅವನು ಸಾಲೆಗೆ ಹೊಗುತ್ತಾನೆ.");

  // Update when initialSentence changes
  React.useEffect(() => {
    if (initialSentence) {
      setInputText(initialSentence);
      setResult(null);
      setComparisonResult(null);
    }
  }, [initialSentence]);
  const [selectedModel, setSelectedModel] = useState("combined");
  const [isComparing, setIsComparing] = useState(false);
  const [showTuning, setShowTuning] = useState(false);

  // Model 4 weights
  const [alpha, setAlpha] = useState(0.5); // Context weight
  const [beta, setBeta] = useState(0.25); // Frequency weight
  const [gamma, setGamma] = useState(0.25); // Distance penalty

  // API State
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [comparisonResult, setComparisonResult] = useState(null);
  const [errorMessage, setErrorMessage] = useState("");

  // Modal State
  const [activeTokenModal, setActiveTokenModal] = useState(null);
  const [copied, setCopied] = useState(false);

  // Handle single model check
  const handleCheck = async () => {
    if (!inputText.trim()) return;
    setLoading(true);
    setErrorMessage("");
    try {
      if (isComparing) {
        const comp = await compareModels(inputText.trim());
        setComparisonResult(comp);
      } else {
        const data = await checkText({
          text: inputText.trim(),
          model_type: selectedModel,
          alpha,
          beta,
          gamma,
        });
        setResult(data);
      }
    } catch (err) {
      setErrorMessage(err.message || "Error communicating with server.");
    } finally {
      setLoading(false);
    }
  };

  // Replace candidate locally
  const handleSelectCandidate = (tokenIndex, newWord) => {
    if (!result) return;
    const updatedTokens = result.tokens.map((tok) => {
      if (tok.index === tokenIndex) {
        return { ...tok, replacement: newWord };
      }
      return tok;
    });

    // Reconstruct sentence with new replacement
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

  const copyToClipboard = (text) => {
    navigator.clipboard.writeText(text);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className="space-y-6">
      {/* Intro banner */}
      <div className="bg-gradient-to-r from-amber-50 via-rose-50 to-orange-50 dark:from-slate-800 dark:via-slate-800/80 dark:to-slate-800 border border-amber-200/60 dark:border-slate-700/80 rounded-2xl p-5 shadow-xs">
        <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3">
          <div>
            <h2 className="text-lg font-bold text-slate-800 dark:text-slate-100 flex items-center gap-2">
              <SparklesIcon className="w-5 h-5 text-amber-500" />
              ಕನ್ನಡ ಕಾಗುಣಿತ ಪರಿಶೀಲಕ (Context-Aware Kannada Corrector)
            </h2>
            <p className="text-xs sm:text-sm text-slate-600 dark:text-slate-300 mt-1">
              ಅಕ್ಷರ ದೂರ (Levenshtein), ಪದ ಆವರ್ತನ (Frequency) ಮತ್ತು ವಾಕ್ಯ ಸಂದರ್ಭ ಭಾಷಾ ಮಾದರಿ (Context LM) ಬಳಸಿ ಸೂಕ್ತ ತಿದ್ದುಪಡಿಗಳನ್ನು ಆಯ್ಕೆ ಮಾಡುತ್ತದೆ.
            </p>
          </div>
          <div className="flex items-center gap-2">
            <button
              onClick={() => {
                setIsComparing(!isComparing);
                setResult(null);
                setComparisonResult(null);
              }}
              className={`px-3 py-1.5 rounded-xl text-xs font-semibold transition border cursor-pointer ${
                isComparing
                  ? "bg-rose-600 text-white border-rose-600 shadow-sm"
                  : "bg-white dark:bg-slate-700 text-slate-700 dark:text-slate-200 border-slate-300 dark:border-slate-600 hover:bg-slate-50"
              }`}
            >
              {isComparing ? "✓ ಹೋಲಿಕೆ ಸಕ್ರಿಯ (Comparing All 4 Models)" : "ಮಾದರಿಗಳನ್ನು ಹೋಲಿಸಿ (Compare All Models)"}
            </button>
          </div>
        </div>
      </div>

      {/* Preset pills */}
      <div className="space-y-2">
        <label className="text-xs font-semibold uppercase tracking-wider text-slate-500 dark:text-slate-400">
          ಮಾದರಿ ಉದಾಹರಣೆಗಳು (Preset Test Examples):
        </label>
        <div className="flex flex-wrap gap-2">
          {PRESET_EXAMPLES.map((ex, idx) => (
            <button
              key={idx}
              onClick={() => {
                setInputText(ex.text);
                setResult(null);
                setComparisonResult(null);
              }}
              className="text-xs px-3 py-1.5 rounded-lg border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-800 hover:border-amber-400 hover:bg-amber-50/50 dark:hover:bg-slate-700 text-slate-700 dark:text-slate-200 transition cursor-pointer"
            >
              <span className="font-medium">{ex.label}:</span>{" "}
              <span className="font-kannada font-semibold text-amber-700 dark:text-amber-400">
                "{ex.text}"
              </span>
            </button>
          ))}
        </div>
      </div>

      {/* Main Input Box */}
      <div className="bg-white dark:bg-slate-800/80 border border-slate-200 dark:border-slate-700 rounded-2xl shadow-xs overflow-hidden">
        <div className="p-4 border-b border-slate-100 dark:border-slate-700/80 flex flex-wrap items-center justify-between gap-3 bg-slate-50/50 dark:bg-slate-800/40">
          {/* Model selection tabs */}
          {!isComparing ? (
            <div className="flex items-center gap-1.5 bg-slate-200/70 dark:bg-slate-700/60 p-1 rounded-xl text-xs font-medium">
              {[
                { id: "baseline", label: "Model 1: Baseline (Distance)" },
                { id: "frequency", label: "Model 2: Frequency" },
                { id: "contextual", label: "Model 3: Context LM" },
                { id: "combined", label: "Model 4: Combined Hybrid" },
              ].map((m) => (
                <button
                  key={m.id}
                  onClick={() => setSelectedModel(m.id)}
                  className={`px-2.5 py-1 rounded-lg transition cursor-pointer ${
                    selectedModel === m.id
                      ? "bg-white dark:bg-slate-900 text-slate-900 dark:text-white font-bold shadow-xs"
                      : "text-slate-600 dark:text-slate-300 hover:text-slate-900"
                  }`}
                >
                  {m.label}
                </button>
              ))}
            </div>
          ) : (
            <span className="text-xs font-bold text-rose-600 dark:text-rose-400 uppercase tracking-wider">
              ಎಲ್ಲ 4 ಮಾದರಿಗಳ ಏಕಕಾಲಿಕ ತುಲನೆ (Simultaneous 4-Model Comparison Mode)
            </span>
          )}

          {/* Model 4 fine-tuning toggle */}
          {selectedModel === "combined" && !isComparing && (
            <button
              onClick={() => setShowTuning(!showTuning)}
              className="text-xs px-2.5 py-1 rounded-lg border border-slate-300 dark:border-slate-600 hover:bg-slate-100 dark:hover:bg-slate-700 flex items-center gap-1.5 text-slate-600 dark:text-slate-300 cursor-pointer"
            >
              <SlidersIcon className="w-3.5 h-3.5" />
              <span>ತೂಕ ಹೊಂದಾಣಿಕೆ (Tune Weights)</span>
            </button>
          )}
        </div>

        {/* Weights tuning slider collapse */}
        {showTuning && selectedModel === "combined" && !isComparing && (
          <div className="p-4 bg-amber-50/60 dark:bg-slate-900/60 border-b border-amber-200/50 dark:border-slate-700/80 text-xs grid grid-cols-1 sm:grid-cols-3 gap-4">
            <div>
              <div className="flex justify-between font-semibold text-slate-700 dark:text-slate-200 mb-1">
                <span>ಸಂದರ್ಭ ತೂಕ (Alpha - Context):</span>
                <span>{alpha.toFixed(2)}</span>
              </div>
              <input
                type="range"
                min="0.0"
                max="1.0"
                step="0.05"
                value={alpha}
                onChange={(e) => setAlpha(parseFloat(e.target.value))}
                className="w-full accent-amber-500 cursor-pointer"
              />
            </div>
            <div>
              <div className="flex justify-between font-semibold text-slate-700 dark:text-slate-200 mb-1">
                <span>ಆವರ್ತನ ತೂಕ (Beta - Frequency):</span>
                <span>{beta.toFixed(2)}</span>
              </div>
              <input
                type="range"
                min="0.0"
                max="1.0"
                step="0.05"
                value={beta}
                onChange={(e) => setBeta(parseFloat(e.target.value))}
                className="w-full accent-amber-500 cursor-pointer"
              />
            </div>
            <div>
              <div className="flex justify-between font-semibold text-slate-700 dark:text-slate-200 mb-1">
                <span>ದೂರ ದಂಡನೆ (Gamma - Distance Penalty):</span>
                <span>{gamma.toFixed(2)}</span>
              </div>
              <input
                type="range"
                min="0.0"
                max="1.0"
                step="0.05"
                value={gamma}
                onChange={(e) => setGamma(parseFloat(e.target.value))}
                className="w-full accent-amber-500 cursor-pointer"
              />
            </div>
          </div>
        )}

        {/* Text Area */}
        <div className="p-4">
          <textarea
            rows={3}
            value={inputText}
            onChange={(e) => setInputText(e.target.value)}
            placeholder="ಕನ್ನಡ ವಾಕ್ಯವನ್ನು ಇಲ್ಲಿ ಟೈಪ್ ಮಾಡಿ ಅಥವಾ ಅಂಟಿಸಿ... (Type or paste Kannada sentence here)"
            className="w-full bg-transparent border-0 focus:outline-hidden text-base sm:text-lg font-kannada text-slate-900 dark:text-slate-100 placeholder:text-slate-400 resize-y"
          />

          <div className="flex items-center justify-between pt-3 border-t border-slate-100 dark:border-slate-700/60 text-xs text-slate-500">
            <span>
              {inputText.length} ಅಕ್ಷರಗಳು (Characters) • {inputText.trim().split(/\s+/).filter(Boolean).length} ಪದಗಳು (Words)
            </span>
            <div className="flex items-center gap-2">
              <button
                onClick={() => {
                  setInputText("");
                  setResult(null);
                  setComparisonResult(null);
                }}
                className="px-3 py-1.5 rounded-xl text-slate-500 hover:text-slate-700 hover:bg-slate-100 dark:hover:bg-slate-700 transition cursor-pointer"
              >
                ತೆರವುಗೊಳಿಸಿ (Clear)
              </button>
              <button
                onClick={handleCheck}
                disabled={loading || !inputText.trim()}
                className="px-5 py-2 rounded-xl bg-amber-500 hover:bg-amber-600 disabled:bg-slate-300 dark:disabled:bg-slate-700 text-white font-semibold flex items-center gap-2 shadow-sm transition cursor-pointer"
              >
                {loading ? (
                  <>
                    <RefreshCwIcon className="w-4 h-4 animate-spin" />
                    <span>ಪರಿಶೀಲಿಸಲಾಗುತ್ತಿದೆ...</span>
                  </>
                ) : (
                  <>
                    <SparklesIcon className="w-4 h-4" />
                    <span>ಕಾಗುಣಿತ ಪರಿಶೀಲಿಸಿ (Check Spelling)</span>
                  </>
                )}
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* Error message if any */}
      {errorMessage && (
        <div className="p-4 rounded-xl bg-rose-50 border border-rose-200 text-rose-700 text-sm flex items-center gap-2">
          <AlertCircleIcon className="w-5 h-5 text-rose-500" />
          <span>{errorMessage}</span>
        </div>
      )}

      {/* Single Model Result Section */}
      {result && !isComparing && (
        <div className="space-y-4 animate-in fade-in duration-200">
          {/* Summary bar */}
          <div className="flex items-center justify-between p-4 rounded-xl bg-slate-50 dark:bg-slate-800/60 border border-slate-200 dark:border-slate-700">
            <div className="flex items-center gap-3">
              <span
                className={`w-3 h-3 rounded-full ${
                  result.error_count > 0 ? "bg-amber-500" : "bg-emerald-500"
                }`}
              />
              <span className="text-sm font-semibold text-slate-800 dark:text-slate-200">
                {result.error_count > 0
                  ? `${result.error_count} ಕಾಗುಣಿತ ದೋಷ(ಗಳು) ಪತ್ತೆಯಾಗಿವೆ (${result.error_count} spelling errors detected)`
                  : "ಯಾವುದೇ ಕಾಗುಣಿತ ದೋಷ ಕಂಡುಬಂದಿಲ್ಲ (No spelling errors detected - clean!)"}
              </span>
            </div>
            <span className="text-xs px-2.5 py-1 rounded-md bg-slate-200 dark:bg-slate-700 text-slate-700 dark:text-slate-300 font-mono">
              Model: {result.model_used}
            </span>
          </div>

          {/* Interactive Tokens Highlight Box */}
          <div className="bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-2xl p-5 shadow-xs">
            <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-500 dark:text-slate-400 mb-3">
              ಪದ ವಿಶ್ಲೇಷಣೆ (Token Inspection - ಕೆಂಪು ಪದದ ಮೇಲೆ ಕ್ಲಿಕ್ ಮಾಡಿ ಅಭ್ಯರ್ಥಿಗಳನ್ನು ವೀಕ್ಷಿಸಿ):
            </h3>
            <div className="flex flex-wrap gap-2 text-base sm:text-lg font-kannada leading-loose">
              {result.tokens.map((tok, idx) => {
                if (tok.is_error) {
                  return (
                    <button
                      key={idx}
                      onClick={() => setActiveTokenModal(tok)}
                      className="group inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg bg-rose-100 hover:bg-rose-200 dark:bg-rose-950/70 dark:hover:bg-rose-900/80 text-rose-900 dark:text-rose-200 border border-rose-300 dark:border-rose-800 transition cursor-pointer"
                      title="ಕ್ಲಿಕ್ ಮಾಡಿ ಪರ್ಯಾಯ ಅಭ್ಯರ್ಥಿಗಳನ್ನು ಪರಿಶೀಲಿಸಿ"
                    >
                      <span className="line-through opacity-70">
                        {tok.prefix_punct}{tok.clean_text}{tok.suffix_punct}
                      </span>
                      <ArrowRightIcon className="w-3.5 h-3.5 text-rose-600 dark:text-rose-400" />
                      <span className="font-bold text-emerald-700 dark:text-emerald-300">
                        {tok.replacement}
                      </span>
                    </button>
                  );
                }
                return (
                  <span
                    key={idx}
                    className="px-1 py-0.5 text-slate-800 dark:text-slate-200"
                  >
                    {tok.text}
                  </span>
                );
              })}
            </div>
          </div>

          {/* Corrected Text Output Card */}
          <div className="bg-gradient-to-br from-emerald-50/80 to-teal-50/60 dark:from-slate-800/90 dark:to-slate-800/60 border border-emerald-200 dark:border-emerald-800/50 rounded-2xl p-5 shadow-xs">
            <div className="flex items-center justify-between mb-3">
              <h3 className="text-sm font-bold text-emerald-900 dark:text-emerald-300 flex items-center gap-2">
                <CheckIcon className="w-4 h-4 text-emerald-600 dark:text-emerald-400" />
                ತಿದ್ದಲಾದ ವಾಕ್ಯ (Corrected Sentence Output):
              </h3>
              <button
                onClick={() => copyToClipboard(result.corrected_text)}
                className="px-3 py-1 rounded-lg text-xs font-semibold bg-emerald-600 hover:bg-emerald-700 text-white flex items-center gap-1.5 transition shadow-xs cursor-pointer"
              >
                <CopyIcon className="w-3.5 h-3.5" />
                <span>{copied ? "ಕಾಪಿ ಮಾಡಲಾಗಿದೆ!" : "ಕಾಪಿ ಮಾಡಿ (Copy)"}</span>
              </button>
            </div>
            <p className="text-base sm:text-xl font-kannada font-medium text-slate-900 dark:text-emerald-100 leading-relaxed">
              {result.corrected_text}
            </p>
          </div>
        </div>
      )}

      {/* Side-by-side Multi-Model Comparison View */}
      {comparisonResult && isComparing && (
        <div className="space-y-4 animate-in fade-in duration-200">
          <div className="p-4 rounded-xl bg-slate-50 dark:bg-slate-800/60 border border-slate-200 dark:border-slate-700 flex items-center justify-between">
            <h3 className="text-sm font-bold text-slate-800 dark:text-slate-200">
              4 ಮಾದರಿಗಳ ಏಕಕಾಲಿಕ ಫಲಿತಾಂಶ ಹೋಲಿಕೆ (Side-by-Side Model Comparison):
            </h3>
            <span className="text-xs text-slate-500">
              ಒಂದೇ ವಾಕ್ಯದ ಮೇಲೆ ಎಲ್ಲ ನಾಲ್ಕು ಮಾದರಿಗಳ ತೀರ್ಮಾನ
            </span>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {Object.entries(comparisonResult.models).map(([key, m]) => (
              <div
                key={key}
                className={`border rounded-2xl p-4 transition ${
                  key === "combined"
                    ? "bg-amber-50/40 dark:bg-slate-800/90 border-amber-300 dark:border-amber-700/60 shadow-sm"
                    : "bg-white dark:bg-slate-800/70 border-slate-200 dark:border-slate-700"
                }`}
              >
                <div className="flex items-center justify-between border-b border-slate-100 dark:border-slate-700 pb-2 mb-3">
                  <h4 className="text-xs sm:text-sm font-bold text-slate-800 dark:text-slate-100">
                    {m.name}
                  </h4>
                  <span className="text-xs font-semibold px-2 py-0.5 rounded-full bg-slate-100 dark:bg-slate-700 text-slate-600 dark:text-slate-300">
                    {m.error_count} ದೋಷಗಳು
                  </span>
                </div>

                <div className="mb-3">
                  <span className="text-[11px] font-semibold uppercase text-slate-400">
                    ತಿದ್ದಲಾದ ರೂಪ (Corrected Output):
                  </span>
                  <p className="text-base font-kannada font-medium text-slate-900 dark:text-slate-100 mt-1">
                    {m.corrected_text}
                  </p>
                </div>

                {/* Tokens diff */}
                <div className="pt-2 border-t border-slate-100 dark:border-slate-700/60 text-xs">
                  <span className="text-[11px] font-semibold text-slate-400">
                    ಬದಲಾವಣೆಗಳು (Replacements made):
                  </span>
                  <div className="flex flex-wrap gap-1.5 mt-1.5 font-kannada">
                    {m.tokens
                      .filter((t) => t.is_error)
                      .map((t, tidx) => (
                        <span
                          key={tidx}
                          className="px-2 py-0.5 rounded-md bg-slate-100 dark:bg-slate-700 text-slate-800 dark:text-slate-200 text-xs"
                        >
                          <span className="line-through text-rose-500 mr-1">
                            {t.clean_text}
                          </span>
                          → <strong className="text-emerald-600">{t.replacement}</strong>
                        </span>
                      ))}
                    {m.tokens.filter((t) => t.is_error).length === 0 && (
                      <span className="text-slate-400 text-xs italic">
                        ಯಾವುದೇ ಬದಲಾವಣೆ ಇಲ್ಲ (No errors flagged)
                      </span>
                    )}
                  </div>
                </div>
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
