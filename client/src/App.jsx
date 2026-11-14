import React, { useState, useEffect } from "react";
import Navbar from "./components/Navbar";
import SpellChecker from "./components/SpellChecker";
import BenchmarkView from "./components/BenchmarkView";
import { checkServerHealth } from "./utils/api";

export default function App() {
  const [activeTab, setActiveTab] = useState("corrector");
  const [isServerOnline, setIsServerOnline] = useState(false);

  useEffect(() => {
    checkHealth();
    const interval = setInterval(checkHealth, 10000);
    return () => clearInterval(interval);
  }, []);

  const checkHealth = async () => {
    const online = await checkServerHealth();
    setIsServerOnline(online);
  };

  return (
    <div className="min-h-screen bg-zinc-50/50 dark:bg-zinc-950 text-zinc-900 dark:text-zinc-100 flex flex-col font-sans transition-colors antialiased">
      {/* Minimal Top Header */}
      <Navbar
        activeTab={activeTab}
        setActiveTab={setActiveTab}
        isServerOnline={isServerOnline}
      />

      {/* Main Content */}
      <main className="flex-1 max-w-5xl w-full mx-auto px-4 sm:px-6 py-6 sm:py-8">
        {activeTab === "corrector" ? (
          <SpellChecker />
        ) : (
          <BenchmarkView />
        )}
      </main>

      {/* Minimal Footer */}
      <footer className="border-t border-zinc-200/60 dark:border-zinc-800/80 py-4 text-center text-xs text-zinc-400">
        Kannada Spell Checker • Context-Aware NLP Spelling Correction System
      </footer>
    </div>
  );
}
