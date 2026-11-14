import React from "react";
import { CloseIcon, CheckIcon } from "./icons";

export default function CandidateModal({ token, onClose, onSelectCandidate }) {
  if (!token) return null;

  const candidates = token.candidates || [];

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/30 backdrop-blur-xs p-4">
      <div className="bg-white dark:bg-zinc-900 border border-zinc-200 dark:border-zinc-800 rounded-2xl shadow-xl max-w-md w-full p-5 overflow-hidden animate-in fade-in zoom-in-95 duration-100">
        {/* Header */}
        <div className="flex items-center justify-between pb-3 border-b border-zinc-100 dark:border-zinc-800">
          <div>
            <span className="text-xs text-zinc-400 font-medium">Flagged Word</span>
            <div className="text-lg font-bold text-rose-600 dark:text-rose-400 font-kannada">
              {token.clean_text}
            </div>
          </div>
          <button
            onClick={onClose}
            className="p-1.5 rounded-lg text-zinc-400 hover:text-zinc-600 hover:bg-zinc-100 dark:hover:bg-zinc-800 transition cursor-pointer"
          >
            <CloseIcon className="w-4 h-4" />
          </button>
        </div>

        {/* Top recommendation banner */}
        {token.replacement && (
          <div className="mt-4 p-3 rounded-xl bg-zinc-50 dark:bg-zinc-800/60 border border-zinc-200/80 dark:border-zinc-700/60 flex items-center justify-between">
            <div>
              <span className="text-[11px] text-zinc-500 dark:text-zinc-400 font-medium block">
                Top Recommendation
              </span>
              <span className="text-base font-bold text-emerald-600 dark:text-emerald-400 font-kannada">
                {token.replacement}
              </span>
            </div>
            <button
              onClick={() => {
                onSelectCandidate(token.index, token.replacement);
                onClose();
              }}
              className="px-3 py-1.5 rounded-lg text-xs font-semibold bg-emerald-600 hover:bg-emerald-700 text-white transition flex items-center gap-1 cursor-pointer"
            >
              <CheckIcon className="w-3.5 h-3.5" />
              <span>Apply</span>
            </button>
          </div>
        )}

        {/* Candidate list */}
        <div className="mt-4">
          <span className="text-xs font-semibold text-zinc-500 dark:text-zinc-400 block mb-2">
            Alternative Suggestions:
          </span>
          <div className="max-h-52 overflow-y-auto space-y-1 pr-1">
            {candidates.map((c, idx) => {
              const isSelected = c.word === token.replacement;
              return (
                <div
                  key={c.word + idx}
                  className={`flex items-center justify-between p-2.5 rounded-xl transition ${
                    isSelected
                      ? "bg-zinc-100/80 dark:bg-zinc-800 text-zinc-900 dark:text-zinc-100"
                      : "hover:bg-zinc-50 dark:hover:bg-zinc-800/50 text-zinc-700 dark:text-zinc-300"
                  }`}
                >
                  <div className="flex items-center gap-2.5">
                    <span className="text-xs text-zinc-400 w-4 font-mono">{idx + 1}</span>
                    <span className="text-base font-medium font-kannada">{c.word}</span>
                    <span className="text-[11px] text-zinc-400 font-mono">
                      (edit dist: {c.edit_distance})
                    </span>
                  </div>
                  <button
                    onClick={() => {
                      onSelectCandidate(token.index, c.word);
                      onClose();
                    }}
                    className="px-2.5 py-1 rounded-md text-xs font-medium text-zinc-600 dark:text-zinc-300 hover:bg-zinc-200 dark:hover:bg-zinc-700 transition cursor-pointer"
                  >
                    Select
                  </button>
                </div>
              );
            })}
            {candidates.length === 0 && (
              <div className="py-6 text-center text-xs text-zinc-400">
                No candidates found within threshold
              </div>
            )}
          </div>
        </div>

        {/* Footer */}
        <div className="mt-4 pt-3 border-t border-zinc-100 dark:border-zinc-800 flex justify-end">
          <button
            onClick={onClose}
            className="px-3.5 py-1.5 rounded-lg text-xs font-medium text-zinc-600 dark:text-zinc-300 hover:bg-zinc-100 dark:hover:bg-zinc-800 transition cursor-pointer"
          >
            Close
          </button>
        </div>
      </div>
    </div>
  );
}
