import React, { useState, useEffect } from "react";
import Navbar from "./components/Navbar";
import SpellChecker from "./components/SpellChecker";
import BenchmarkView from "./components/BenchmarkView";
import SynthesizerView from "./components/SynthesizerView";
import ArchitectureGuide from "./components/ArchitectureGuide";
import { checkServerHealth } from "./utils/api";

export default function App() {
  const [activeTab, setActiveTab] = useState("corrector");
  const [isServerOnline, setIsServerOnline] = useState(false);
  const [injectedSentence, setInjectedSentence] = useState(null);

  useEffect(() => {
    // Check initial health
    checkHealth();
    // Periodic health check every 10 seconds
    const interval = setInterval(checkHealth, 10000);
    return () => clearInterval(interval);
  }, []);

  const checkHealth = async () => {
    const online = await checkServerHealth();
    setIsServerOnline(online);
  };

  const handleSendToCorrector = (sentence) => {
    setInjectedSentence(sentence);
    setActiveTab("corrector");
  };

  return (
    <div className="min-h-screen bg-slate-100/60 dark:bg-slate-950 text-slate-900 dark:text-slate-100 flex flex-col font-sans transition-colors">
      {/* Top Navbar */}
      <Navbar
        activeTab={activeTab}
        setActiveTab={setActiveTab}
        isServerOnline={isServerOnline}
      />

      {/* Main Content Area */}
      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-6">
        {activeTab === "corrector" && (
          <SpellChecker initialSentence={injectedSentence} />
        )}
        {activeTab === "benchmark" && <BenchmarkView />}
        {activeTab === "synthesizer" && (
          <SynthesizerView onSendToCorrector={handleSendToCorrector} />
        )}
        {activeTab === "architecture" && <ArchitectureGuide />}
      </main>

      {/* Footer */}
      <footer className="border-t border-slate-200/80 dark:border-slate-800 bg-white/70 dark:bg-slate-900/70 py-4 mt-8">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 flex flex-col sm:flex-row items-center justify-between text-xs text-slate-500 gap-2">
          <div className="flex items-center gap-2">
            <span className="font-semibold text-slate-700 dark:text-slate-300">
              ಕನ್ನಡ ಕಾಗುಣಿತ ಪರಿಶೀಲಕ
            </span>
            <span>• Context-Aware Kannada Spelling Correction System</span>
          </div>
          <div>
            Applied NLP Research Assignment • Department of NLP & Language Technologies
          </div>
        </div>
      </footer>
    </div>
  );
}
