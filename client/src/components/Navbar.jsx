import React from "react";

export default function Navbar({ activeTab, setActiveTab, isServerOnline }) {
  return (
    <header className="border-b border-zinc-200/80 dark:border-zinc-800 bg-white dark:bg-zinc-900 sticky top-0 z-30 transition-colors">
      <div className="max-w-5xl mx-auto px-4 sm:px-6 h-14 flex items-center justify-between">
        {/* Brand */}
        <div className="flex items-center gap-2.5">
          <div className="w-7 h-7 rounded-lg bg-zinc-900 dark:bg-zinc-100 text-white dark:text-zinc-900 font-bold flex items-center justify-center text-sm font-kannada">
            ಕ
          </div>
          <div className="flex items-baseline gap-2">
            <span className="font-semibold text-zinc-900 dark:text-zinc-100 text-sm sm:text-base tracking-tight">
              Kannada Spell Checker
            </span>
            <span className="text-[11px] text-zinc-400 hidden sm:inline">
              Context-Aware NLP System
            </span>
          </div>
        </div>

        {/* Tab switch & Status */}
        <div className="flex items-center gap-3">
          <nav className="flex items-center bg-zinc-100 dark:bg-zinc-800 p-0.5 rounded-lg text-xs font-medium">
            <button
              onClick={() => setActiveTab("corrector")}
              className={`px-3 py-1 rounded-md transition cursor-pointer ${
                activeTab === "corrector"
                  ? "bg-white dark:bg-zinc-900 text-zinc-900 dark:text-white shadow-xs font-semibold"
                  : "text-zinc-600 dark:text-zinc-400 hover:text-zinc-900"
              }`}
            >
              Spell Corrector
            </button>
            <button
              onClick={() => setActiveTab("benchmark")}
              className={`px-3 py-1 rounded-md transition cursor-pointer ${
                activeTab === "benchmark"
                  ? "bg-white dark:bg-zinc-900 text-zinc-900 dark:text-white shadow-xs font-semibold"
                  : "text-zinc-600 dark:text-zinc-400 hover:text-zinc-900"
              }`}
            >
              Model Benchmark
            </button>
          </nav>

          {/* Simple status dot */}
          <div className="flex items-center gap-1.5 text-[11px] text-zinc-400 pl-1">
            <span
              className={`w-2 h-2 rounded-full ${
                isServerOnline ? "bg-emerald-500" : "bg-rose-500"
              }`}
            />
            <span className="hidden md:inline">{isServerOnline ? "API Online" : "Connecting..."}</span>
          </div>
        </div>
      </div>
    </header>
  );
}
