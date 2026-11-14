import React from "react";
import { BookOpenIcon, CheckIcon, SparklesIcon } from "./icons";

export default function ArchitectureGuide() {
  const stages = [
    {
      num: 1,
      title: "ಪಠ್ಯ ಸಾಮಾನ್ಯೀಕರಣ (Text Normalisation)",
      desc: "Unicode NFC ಸಾಮಾನ್ಯೀಕರಣ, ZWNJ/ZWJ ಅಕ್ಷರಗಳ ಶುದ್ಧೀಕರಣ, ಮತ್ತು ಕನ್ನಡ ವಿರಾಮಚಿಹ್ನೆಗಳ ಹೊಂದಾಣಿಕೆ.",
      details: "Avoids treating visually identical but differently encoded Unicode strings as unrelated.",
    },
    {
      num: 2,
      title: "ಟೋಕನೀಕರಣ & ಅಂತರ ಟ್ರ್ಯಾಕಿಂಗ್ (Tokenisation with Spans)",
      desc: "ವಾಕ್ಯ ಮತ್ತು ಪದ ಟೋಕನ್‌ಗಳನ್ನು ಅವುಗಳ ನಿಖರ ಅಕ್ಷರ ಸ್ಥಾನ (start/end offsets) ಹಾಗೂ ವಿರಾಮಚಿಹ್ನೆಗಳೊಂದಿಗೆ ಸಂಗ್ರಹಿಸುವುದು.",
      details: "Preserves original spans so corrections can be mapped back to their positions seamlessly.",
    },
    {
      num: 3,
      title: "ಶಬ್ದಕೋಶ-ಆಧಾರಿತ ಪತ್ತೆ (Vocabulary Detection)",
      desc: "BK-Tree (Burkhard-Keller Metric Tree) ಮೂಲಕ ಉಪ-ಮಿಲಿಸೆಕೆಂಡ್ ವೇಗದಲ್ಲಿ ಶಬ್ದಕೋಶ ಪರಿಶೀಲನೆ.",
      details: "Known words are accepted; unknown tokens are flagged as suspected non-word errors.",
    },
    {
      num: 4,
      title: "ಅಭ್ಯರ್ಥಿ ಉತ್ಪಾದನೆ (Candidate Generation)",
      desc: "ಲೆವೆನ್‌ಸ್ಟೀನ್ ದೂರ ಮತ್ತು ಕನ್ನಡ ಧ್ವನಿಶಾಸ್ತ್ರೀಯ ತೂಕದ ಅಕ್ಷರ ದೂರ (Phonetic Edit Distance) ಬಳಕೆ.",
      details: "Special discounts for known Kannada confusions (e.g. ಿ vs ೀ, ಕ vs ಖ, ಶ vs ಸ).",
    },
    {
      num: 5,
      title: "ಸಂದರ್ಭ-ಆಧಾರಿತ ಶ್ರೇಯಾಂಕ (Context-Aware Ranking)",
      desc: "ವಾಕ್ಯದ ಎಡ-ಬಲ ಪದಗಳ ಸಂಭಾವ್ಯತೆ (Trigram/Bigram LM) ಮತ್ತು ಆವರ್ತನಗಳನ್ನು ಸಂಯೋಜಿಸಿ ಶ್ರೇಷ್ಠ ಪದ ಆಯ್ಕೆ.",
      details: "FinalScore = α · ContextScore + β · FreqScore - γ · EditDistance",
    },
  ];

  const linguisticErrors = [
    {
      title: "1. ಹ್ರಸ್ವ - ದೀರ್ಘ ಸ್ವರ ದೋಷ (Short vs Long Vowels)",
      example: "ಹೊಗುತ್ತೇನೆ → ಹೋಗುತ್ತೇನೆ, ಜಿವನದಿ → ಜೀವನದಿ, ಸುಲಭ → ಸೂಲಭ",
      rule: "ಿ/ೀ, ು/ೂ, ೆ/ೇ, ೊ/ೋ ನಡುವಿನ ಉಚ್ಚಾರಣೆ ಮತ್ತು ಬರವಣಿಗೆ ಗೊಂದಲ.",
    },
    {
      title: "2. ಅಲ್ಪಪ್ರಾಣ - ಮಹಾಪ್ರಾಣ ದೋಷ (Aspirated Consonants)",
      example: "ಬಾರತ → ಭಾರತ, ಸುಕ → ಸುಖ, ರಾಜದಾನಿ → ರಾಜಧಾನಿ, ಕತೆ → ಕಥೆ",
      rule: "ಕ/ಖ, ಗ/ಘ, ತ/ಥ, ದ/ಧ, ಪ/ಫ, ಬ/ಭ ನಡುವೆ ಮಹಾಪ್ರಾಣ ಬಿಟ್ಟು ಬರೆಯುವ ತಪ್ಪು.",
    },
    {
      title: "3. ತಾಲವ್ಯ - ದಂತ್ಯ ಶ/ಷ/ಸ ದೋಷ (Sibilants Confusion)",
      example: "ಸಾಲೆಗೆ → ಶಾಲೆಗೆ, ಸುದ್ಧ → ಶುದ್ಧ, ಕಸ್ಟ → ಕಷ್ಟ, ವರ್ಷ → ವರ್ಸ",
      rule: "ಕನ್ನಡದಲ್ಲಿ ಮೂರು ಶಕಾರಗಳಿದ್ದು (ಶ, ಷ, ಸ) ಸಾಮಾನ್ಯ ಬಳಕೆಯಲ್ಲಿ ಒಂದನ್ನೊಂದು ಬದಲಿಸುವುದು.",
    },
    {
      title: "4. ದಂತ್ಯ - ಮೂರ್ಧನ್ಯ ಲ/ಳ, ನ/ಣ ದೋಷ (Retroflex vs Dental)",
      example: "ಕಾಲು vs ಕಾಳು, ಶಾಲೆ vs ಶಾಳೆ, ಹನ vs ಹಣ, ಕನ್ನು vs ಕಣ್ಣು",
      rule: "ಉಚ್ಚಾರಣೆಯಲ್ಲಿ ನಾಲಗೆಯ ತುದಿಯ ಮಡಿಕೆಯಿಂದ ಉಂಟಾಗುವ ಸೂಕ್ಷ್ಮ ಭೇದ.",
    },
    {
      title: "5. ಅಂತ್ಯ ಹಲಂತ & ಒತ್ತಕ್ಷರ ಲೋಪ (Halanta & Vattakshara)",
      example: "ಪುಸ್ತಕ್ → ಪುಸ್ತಕ, ಶಾಲೆಗ್ → ಶಾಲೆಗೆ, ಅಮ → ಅಮ್ಮ",
      rule: "ಹಿಂದಿ/ಇಂಗ್ಲಿಷ್ ಪ್ರಭಾವದಿಂದ ಕನ್ನಡದ ಕೊನೆಯ ಸ್ವರವನ್ನು ನುಂಗಿ ಹಲಂತ (್) ಹಾಕುವುದು.",
    },
  ];

  return (
    <div className="space-y-8 max-w-5xl mx-auto">
      {/* Overview Card */}
      <div className="bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-2xl p-6 shadow-xs space-y-3">
        <h2 className="text-xl font-bold text-slate-900 dark:text-slate-100 flex items-center gap-2">
          <BookOpenIcon className="w-6 h-6 text-amber-500" />
          ಪ್ರಾಜೆಕ್ಟ್ ವಾಸ್ತುಶಿಲ್ಪ & ವಿಧಾನ (NLP Pipeline Architecture)
        </h2>
        <p className="text-sm text-slate-600 dark:text-slate-300 leading-relaxed">
          ಕನ್ನಡವು ಶ್ರೀಮಂತ ಪದ ರಚನೆ ಮತ್ತು ವ್ಯಾಕರಣ ರಚನೆಗಳನ್ನು ಹೊಂದಿರುವ ಪ್ರಮುಖ ದ್ರಾವಿಡ ಭಾಷೆಯಾಗಿದೆ. ಕೇವಲ ನಿಘಂಟಿನ ಅಕ್ಷರ ಹೋಲಿಕೆಯನ್ನು ನಂಬದೆ, ವಾಕ್ಯದ ಸುತ್ತಮುತ್ತಲಿನ ಸಂದರ್ಭವನ್ನು (Sentence Context) ಬಳಸಿಕೊಂಡು ಕಾಗುಣಿತ ತಿದ್ದುಪಡಿಯನ್ನು ಶ್ರೇಯಾಂಕಗೊಳಿಸುವ ಸಂಶೋಧನಾ ಮಾದರಿ ಇದು.
        </p>
      </div>

      {/* 5 Stages Flow */}
      <div className="space-y-4">
        <h3 className="text-base font-bold text-slate-900 dark:text-slate-100">
          5 ಹಂತಗಳ ಪ್ರಕ್ರಿಯಾ ಹರಿವು (5-Stage Processing Workflow):
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-5 gap-3">
          {stages.map((st) => (
            <div
              key={st.num}
              className="p-4 rounded-xl bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 relative overflow-hidden flex flex-col justify-between"
            >
              <div className="absolute -right-2 -bottom-2 text-5xl font-black text-slate-100 dark:text-slate-700/40 select-none">
                {st.num}
              </div>
              <div>
                <span className="inline-block px-2 py-0.5 rounded-full text-xs font-bold bg-amber-100 text-amber-800 dark:bg-amber-950 dark:text-amber-300 mb-2">
                  ಹಂತ {st.num}
                </span>
                <h4 className="text-xs sm:text-sm font-bold text-slate-800 dark:text-slate-100 mb-1">
                  {st.title}
                </h4>
                <p className="text-xs text-slate-600 dark:text-slate-300 mb-2">
                  {st.desc}
                </p>
              </div>
              <div className="text-[11px] text-slate-400 italic pt-2 border-t border-slate-100 dark:border-slate-700">
                {st.details}
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Mathematical Formulation Card */}
      <div className="bg-slate-900 text-white rounded-2xl p-6 shadow-md space-y-4">
        <h3 className="text-sm sm:text-base font-bold text-amber-400 uppercase tracking-wider">
          ಸಂಯೋಜಿತ ಸ್ಕೋರಿಂಗ್ ಸೂತ್ರ (Combined Scoring Formulation - IDEA.md Stage 4):
        </h3>
        <div className="p-4 rounded-xl bg-slate-800/80 border border-slate-700 font-mono text-sm sm:text-base text-emerald-300 overflow-x-auto">
          FinalScore(candidate) = α · ContextScore(candidate, sentence) + β · FrequencyScore(candidate) - γ · EditDistance(candidate, original_word)
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 text-xs text-slate-300">
          <div className="p-3 rounded-lg bg-slate-800/40 border border-slate-700/60">
            <strong className="text-amber-300 block mb-1">α (Context Weight = 0.50)</strong>
            <span>ಮುಂದಿನ ಮತ್ತು ಹಿಂದಿನ ಪದಗಳೊಂದಿಗೆ ಹೊಂದಾಣಿಕೆಯ ತ್ರಿ-ಪದ/ದ್ವಿ-ಪದ (Trigram/Bigram) ಸಂಭಾವ್ಯತೆ.</span>
          </div>
          <div className="p-3 rounded-lg bg-slate-800/40 border border-slate-700/60">
            <strong className="text-amber-300 block mb-1">β (Frequency Weight = 0.25)</strong>
            <span>ಕನ್ನಡ ಕಾರ್ಪಸ್‌ನಲ್ಲಿ ಆ ಪದದ ನೈಸರ್ಗಿಕ ಬಳಕೆಯ ಆವರ್ತನ (Log-normalized frequency).</span>
          </div>
          <div className="p-3 rounded-lg bg-slate-800/40 border border-slate-700/60">
            <strong className="text-amber-300 block mb-1">γ (Distance Weight = 0.25)</strong>
            <span>ಅಕ್ಷರ ಮತ್ತು ಧ್ವನಿಶಾಸ್ತ್ರೀಯ ಲೆವೆನ್‌ಸ್ಟೀನ್ ದೂರದ ದಂಡನೆ (Normalized penalty).</span>
          </div>
        </div>
      </div>

      {/* Kannada Linguistic Errors */}
      <div className="bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-2xl p-6 shadow-xs space-y-4">
        <h3 className="text-base font-bold text-slate-900 dark:text-slate-100">
          ಕನ್ನಡದಲ್ಲಿ ಪ್ರಮುಖ ಕಾಗುಣಿತ ದೋಷ ಪ್ರಕಾರಗಳು (Linguistic Error Types):
        </h3>
        <div className="space-y-3">
          {linguisticErrors.map((err, idx) => (
            <div
              key={idx}
              className="p-3.5 rounded-xl border border-slate-200 dark:border-slate-700 bg-slate-50/50 dark:bg-slate-900/40 text-xs sm:text-sm"
            >
              <div className="font-bold text-slate-900 dark:text-slate-100">
                {err.title}
              </div>
              <div className="text-xs text-slate-600 dark:text-slate-400 mt-1">
                {err.rule}
              </div>
              <div className="mt-2 text-xs font-kannada font-semibold text-emerald-700 dark:text-emerald-300 bg-emerald-50 dark:bg-emerald-950/40 px-2.5 py-1 rounded-lg inline-block">
                ಉದಾಹರಣೆ: {err.example}
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
