import React from "react";
import { SparklesIcon, BarChartIcon, FlaskIcon, BookOpenIcon } from "./icons";

export default function Navbar({ activeTab, setActiveTab, isServerOnline }) {
  const navItems = [
    { id: "corrector", label: "ಕಾಗುಣಿತ ಪರಿಶೀಲಕ (Spell Corrector)", icon: SparklesIcon },
    { id: "benchmark", label: "ಮಾದರಿ ಹೋಲಿಕೆ (Benchmark & Eval)", icon: BarChartIcon },
    { id: "synthesizer", label: "ದೋಷ ಪ್ರಯೋಗಾಲಯ (Error Lab)", icon: FlaskIcon },
    { id: "architecture", label: "ವಿಧಾನ ವಿವರ (NLP Architecture)", icon: BookOpenIcon },
  ];

  return (
    <header className="sticky top-0 z-40 bg-white/90 dark:bg-slate-900/90 backdrop-blur-md border-b border-slate-200/80 dark:border-slate-800 transition-colors">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          {/* Logo and Title */}
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-amber-500 via-rose-500 to-red-600 flex items-center justify-center shadow-md shadow-rose-500/20 text-white font-bold text-xl">
              ಕ
            </div>
            <div>
              <div className="flex items-center gap-2">
                <h1 className="text-base sm:text-lg font-bold text-slate-900 dark:text-white tracking-tight">
                  ಕನ್ನಡ ವರ್ಣವಿನ್ಯಾಸ ತಿದ್ದುಪಡಿ
                </h1>
                <span className="text-[11px] font-semibold uppercase tracking-wider px-2 py-0.5 rounded-full bg-amber-100 dark:bg-amber-950/60 text-amber-800 dark:text-amber-300">
                  NLP Research
                </span>
              </div>
              <p className="text-xs text-slate-500 dark:text-slate-400 hidden sm:block">
                Context-Aware Kannada Spelling Correction System
              </p>
            </div>
          </div>

          {/* Server status badge */}
          <div className="flex items-center gap-2 text-xs font-medium px-3 py-1 rounded-full border border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-800/50">
            <span
              className={`w-2 h-2 rounded-full ${
                isServerOnline
                  ? "bg-emerald-500 animate-pulse"
                  : "bg-rose-500"
              }`}
            />
            <span className="text-slate-600 dark:text-slate-300">
              {isServerOnline ? "API Online (8000)" : "Connecting..."}
            </span>
          </div>
        </div>

        {/* Tab Navigation */}
        <div className="flex space-x-1 sm:space-x-2 border-t border-slate-100 dark:border-slate-800/80 py-2 overflow-x-auto">
          {navItems.map((item) => {
            const Icon = item.icon;
            const isActive = activeTab === item.id;
            return (
              <button
                key={item.id}
                onClick={() => setActiveTab(item.id)}
                className={`flex items-center gap-2 px-3 py-1.5 rounded-lg text-xs sm:text-sm font-medium transition whitespace-nowrap cursor-pointer ${
                  isActive
                    ? "bg-amber-500 text-white shadow-xs font-semibold"
                    : "text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white hover:bg-slate-100 dark:hover:bg-slate-800"
                }`}
              >
                <Icon className={`w-4 h-4 ${isActive ? "text-white" : "text-slate-400"}`} />
                <span>{item.label}</span>
              </button>
            );
          })}
        </div>
      </div>
    </header>
  );
}
