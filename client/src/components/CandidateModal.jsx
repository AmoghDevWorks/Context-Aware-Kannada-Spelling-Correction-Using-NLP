import React from "react";
import { CloseIcon, CheckIcon, SparklesIcon } from "./icons";

export default function CandidateModal({ token, onClose, onSelectCandidate }) {
  if (!token) return null;

  const candidates = token.candidates || [];

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-xs p-4">
      <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-2xl shadow-2xl max-w-2xl w-full p-6 overflow-hidden animate-in fade-in zoom-in-95 duration-150">
        {/* Header */}
        <div className="flex items-center justify-between border-b border-slate-100 dark:border-slate-800 pb-4 mb-4">
          <div className="flex items-center gap-3">
            <span className="px-2.5 py-1 rounded-lg text-sm font-semibold bg-rose-100 text-rose-800 dark:bg-rose-950/60 dark:text-rose-300">
              ದೋಷ (Error)
            </span>
            <h3 className="text-xl font-bold text-slate-800 dark:text-slate-100 font-kannada">
              {token.clean_text}
            </h3>
          </div>
          <button
            onClick={onClose}
            className="p-1 rounded-lg text-slate-400 hover:text-slate-600 hover:bg-slate-100 dark:hover:bg-slate-800 transition"
          >
            <CloseIcon className="w-5 h-5" />
          </button>
        </div>

        {/* Info summary */}
        <div className="bg-amber-50 dark:bg-amber-950/30 border border-amber-200 dark:border-amber-900/50 rounded-xl p-3 mb-5 text-sm text-amber-900 dark:text-amber-200 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <SparklesIcon className="w-4 h-4 text-amber-600" />
            <span>
              ಆಯ್ಕೆಯಾದ ತಿದ್ದುಪಡಿ (Selected Correction):{" "}
              <strong className="text-emerald-700 dark:text-emerald-400 font-kannada text-base">
                {token.replacement || "—"}
              </strong>
            </span>
          </div>
          <span className="text-xs bg-amber-200/80 dark:bg-amber-900/60 px-2 py-0.5 rounded-full">
            {candidates.length} ಅಭ್ಯರ್ಥಿಗಳು (Candidates)
          </span>
        </div>

        {/* Candidate Table */}
        <div className="max-h-72 overflow-y-auto border border-slate-200 dark:border-slate-800 rounded-xl">
          <table className="w-full text-left text-sm">
            <thead className="bg-slate-50 dark:bg-slate-800/60 text-slate-600 dark:text-slate-400 font-medium sticky top-0 border-b border-slate-200 dark:border-slate-800">
              <tr>
                <th className="py-2.5 px-3">ಕ್ರ.ಸಂ (Rank)</th>
                <th className="py-2.5 px-3">ಪದ (Candidate)</th>
                <th className="py-2.5 px-3 text-center">ದೂರ (Edit Dist)</th>
                <th className="py-2.5 px-3 text-center">ಆವರ್ತನ (Freq)</th>
                <th className="py-2.5 px-3 text-center">ಸಂದರ್ಭ (Context)</th>
                <th className="py-2.5 px-3 text-center">ಅಂತಿಮ (Final)</th>
                <th className="py-2.5 px-3 text-right">ಕ್ರಮ (Action)</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 dark:divide-slate-800 font-sans">
              {candidates.map((c, idx) => {
                const isSelected = c.word === token.replacement;
                return (
                  <tr
                    key={c.word + idx}
                    className={`transition hover:bg-slate-50/80 dark:hover:bg-slate-800/40 ${
                      isSelected
                        ? "bg-emerald-50/50 dark:bg-emerald-950/20 font-medium"
                        : ""
                    }`}
                  >
                    <td className="py-2.5 px-3 text-slate-500">
                      <span
                        className={`inline-flex items-center justify-center w-6 h-6 rounded-full text-xs font-bold ${
                          idx === 0
                            ? "bg-emerald-100 text-emerald-800 dark:bg-emerald-900 dark:text-emerald-200"
                            : "bg-slate-100 text-slate-600 dark:bg-slate-800 dark:text-slate-400"
                        }`}
                      >
                        {idx + 1}
                      </span>
                    </td>
                    <td className="py-2.5 px-3 text-slate-900 dark:text-slate-100 font-kannada text-base font-semibold">
                      {c.word}
                      {isSelected && (
                        <span className="ml-2 text-xs px-1.5 py-0.5 rounded bg-emerald-100 text-emerald-800 dark:bg-emerald-950 dark:text-emerald-300">
                          Top
                        </span>
                      )}
                    </td>
                    <td className="py-2.5 px-3 text-center text-slate-700 dark:text-slate-300">
                      {c.edit_distance}{" "}
                      <span className="text-xs text-slate-400">
                        ({c.phonetic_distance.toFixed(1)})
                      </span>
                    </td>
                    <td className="py-2.5 px-3 text-center text-slate-700 dark:text-slate-300">
                      {c.frequency}{" "}
                      <span className="text-xs text-slate-400">
                        ({(c.frequency_score * 100).toFixed(0)}%)
                      </span>
                    </td>
                    <td className="py-2.5 px-3 text-center text-slate-700 dark:text-slate-300">
                      {(c.context_score * 100).toFixed(1)}%
                    </td>
                    <td className="py-2.5 px-3 text-center font-bold text-slate-900 dark:text-slate-100">
                      {(c.final_score * 100).toFixed(1)}%
                    </td>
                    <td className="py-2.5 px-3 text-right">
                      <button
                        onClick={() => {
                          onSelectCandidate(token.index, c.word);
                          onClose();
                        }}
                        className={`px-3 py-1 rounded-lg text-xs font-medium transition inline-flex items-center gap-1 ${
                          isSelected
                            ? "bg-emerald-600 text-white hover:bg-emerald-700"
                            : "bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-200 hover:bg-slate-200"
                        }`}
                      >
                        {isSelected ? <CheckIcon className="w-3.5 h-3.5" /> : null}
                        ಆಯ್ಕೆ (Apply)
                      </button>
                    </td>
                  </tr>
                );
              })}
              {candidates.length === 0 && (
                <tr>
                  <td colSpan={7} className="py-6 text-center text-slate-400">
                    ಯಾವುದೇ ಸೂಕ್ತ ಅಭ್ಯರ್ಥಿಗಳು ಕಂಡುಬಂದಿಲ್ಲ (No candidates found within threshold)
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>

        {/* Footer */}
        <div className="flex justify-end pt-4 mt-2">
          <button
            onClick={onClose}
            className="px-4 py-2 rounded-xl text-sm font-medium bg-slate-100 hover:bg-slate-200 text-slate-700 dark:bg-slate-800 dark:text-slate-300 transition"
          >
            ಮುಚ್ಚಿ (Close)
          </button>
        </div>
      </div>
    </div>
  );
}
