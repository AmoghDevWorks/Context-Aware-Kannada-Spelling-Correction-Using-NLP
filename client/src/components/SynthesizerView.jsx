import React, { useState, useEffect } from "react";
import { FlaskIcon, SparklesIcon, RefreshCwIcon, ArrowRightIcon } from "./icons";
import { synthesizeError, getDatasetStats } from "../utils/api";

const SAMPLE_CLEAN_SENTENCES = [
  "ಕನ್ನಡವು ಭಾರತದ ಪ್ರಮುಖ ದ್ರಾವಿಡ ಭಾಷೆಗಳಲ್ಲಿ ಒಂದಾಗಿದೆ.",
  "ಶಿಕ್ಷಕರು ತರಗತಿಯಲ್ಲಿ ಪಾಠವನ್ನು ಸುಲಭವಾಗಿ ವಿವರಿಸಿದರು.",
  "ಕಾವೇರಿ ನದಿಯು ಕರ್ನಾಟಕದ ಜೀವನದಿ ಎಂದು ಪೂಜಿಸಲ್ಪಡುತ್ತದೆ.",
  "ರೈತರು ನಮ್ಮ ದೇಶದ ಬೆನ್ನೆಲುಬು ಮತ್ತು ಅನ್ನದಾತರು.",
  "ಪರಿಸರ ಸಂರಕ್ಷಣೆ ಪ್ರತಿಯೊಬ್ಬ ನಾಗರಿಕನ ಪ್ರಮುಖ ಕರ್ತವ್ಯವಾಗಿದೆ.",
  "ಜ್ಞಾನಪೀಠ ಪ್ರಶಸ್ತಿ ಪಡೆದ ಮೊದಲ ಕನ್ನಡ ಸಾಹಿತಿ ಕುವೆಂಪು.",
];

export default function SynthesizerView({ onSendToCorrector }) {
  const [cleanSentence, setCleanSentence] = useState(SAMPLE_CLEAN_SENTENCES[0]);
  const [loading, setLoading] = useState(false);
  const [synthesizedResult, setSynthesizedResult] = useState(null);
  const [stats, setStats] = useState(null);
  const [errorMessage, setErrorMessage] = useState("");

  useEffect(() => {
    loadStats();
  }, []);

  const loadStats = async () => {
    try {
      const data = await getDatasetStats();
      setStats(data);
    } catch (err) {
      console.error(err);
    }
  };

  const handleSynthesize = async () => {
    if (!cleanSentence.trim()) return;
    setLoading(true);
    setErrorMessage("");
    try {
      const res = await synthesizeError(cleanSentence.trim());
      if (res.success) {
        setSynthesizedResult(res.instance);
      } else {
        setErrorMessage(res.message);
      }
    } catch (err) {
      setErrorMessage(err.message || "Failed to synthesize error.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Banner */}
      <div className="bg-gradient-to-r from-purple-50 via-pink-50 to-rose-50 dark:from-slate-800 dark:via-slate-800/90 dark:to-slate-800 border border-purple-200/60 dark:border-slate-700 rounded-2xl p-5 shadow-xs">
        <h2 className="text-lg font-bold text-slate-900 dark:text-slate-100 flex items-center gap-2">
          <FlaskIcon className="w-5 h-5 text-purple-600 dark:text-purple-400" />
          ಕೃತಕ ಕಾಗುಣಿತ ದೋಷ ಸಂಶ್ಲೇಷಕ (Synthetic Spelling Error Generator)
        </h2>
        <p className="text-xs sm:text-sm text-slate-600 dark:text-slate-300 mt-1">
          ಶುದ್ಧ ಕನ್ನಡ ವಾಕ್ಯಗಳಿಗೆ ಭಾಷಾಶಾಸ್ತ್ರೀಯ ನಿಯಮಗಳ ಆಧಾರದ ಮೇಲೆ ನೈಜ ಮಾದರಿಯ ಕಾಗುಣಿತ ದೋಷಗಳನ್ನು ಚುಚ್ಚಿ ಪರೀಕ್ಷಿಸುವುದು (IDEA.md Section 6.2).
        </p>
      </div>

      {/* Main Generator Card */}
      <div className="bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-2xl p-5 shadow-xs space-y-4">
        {/* Sample pickers */}
        <div>
          <label className="text-xs font-semibold uppercase tracking-wider text-slate-500 dark:text-slate-400 block mb-2">
            ಶುದ್ಧ ವಾಕ್ಯವನ್ನು ಆರಿಸಿ (Select Clean Sentence to Corrupt):
          </label>
          <div className="flex flex-wrap gap-2">
            {SAMPLE_CLEAN_SENTENCES.map((sent, idx) => (
              <button
                key={idx}
                onClick={() => {
                  setCleanSentence(sent);
                  setSynthesizedResult(null);
                }}
                className="text-xs px-2.5 py-1 rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 hover:border-purple-400 text-slate-700 dark:text-slate-300 transition cursor-pointer font-kannada"
              >
                {sent.slice(0, 32)}...
              </button>
            ))}
          </div>
        </div>

        {/* Input box */}
        <div>
          <label className="text-xs font-semibold uppercase tracking-wider text-slate-500 dark:text-slate-400 block mb-1">
            ಶುದ್ಧ ವಾಕ್ಯ (Clean Kannada Sentence):
          </label>
          <textarea
            rows={2}
            value={cleanSentence}
            onChange={(e) => setCleanSentence(e.target.value)}
            className="w-full p-3 rounded-xl border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-900/50 text-base font-kannada text-slate-800 dark:text-slate-100 focus:outline-hidden focus:border-purple-500"
          />
        </div>

        <div className="flex justify-end">
          <button
            onClick={handleSynthesize}
            disabled={loading || !cleanSentence.trim()}
            className="px-5 py-2 rounded-xl bg-purple-600 hover:bg-purple-700 disabled:bg-slate-300 text-white font-semibold text-xs sm:text-sm flex items-center gap-2 shadow-xs transition cursor-pointer"
          >
            {loading ? (
              <>
                <RefreshCwIcon className="w-4 h-4 animate-spin" />
                <span>ದೋಷ ಸೃಷ್ಟಿಸಲಾಗುತ್ತಿದೆ...</span>
              </>
            ) : (
              <>
                <SparklesIcon className="w-4 h-4" />
                <span>ದೋಷ ಚುಚ್ಚಿ (Inject Synthetic Error)</span>
              </>
            )}
          </button>
        </div>

        {errorMessage && (
          <div className="p-3 rounded-xl bg-rose-50 text-rose-700 text-xs">
            {errorMessage}
          </div>
        )}

        {/* Output card */}
        {synthesizedResult && (
          <div className="mt-4 p-4 rounded-xl bg-purple-50/50 dark:bg-slate-900/60 border border-purple-200 dark:border-purple-900/50 space-y-3 animate-in fade-in duration-200">
            <div className="flex items-center justify-between">
              <span className="text-xs font-bold uppercase tracking-wider px-2 py-0.5 rounded-full bg-purple-100 text-purple-800 dark:bg-purple-900 dark:text-purple-200">
                ದೋಷ ಪ್ರಕಾರ: {synthesizedResult.error_type} ({synthesizedResult.category})
              </span>
              <button
                onClick={() => onSendToCorrector(synthesizedResult.corrupted_sentence)}
                className="px-3 py-1 rounded-lg bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-semibold flex items-center gap-1.5 transition cursor-pointer"
              >
                <span>ತಿದ್ದುಪಡಿ ಪರೀಕ್ಷೆಗೆ ಕಳುಹಿಸಿ (Send to Corrector)</span>
                <ArrowRightIcon className="w-3.5 h-3.5" />
              </button>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-sm">
              <div className="p-3 rounded-lg bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700">
                <span className="text-[11px] text-slate-400 font-medium block">
                  ಮೂಲ ಶುದ್ಧ ಪದ (Original Word):
                </span>
                <span className="text-base font-bold text-emerald-600 font-kannada">
                  {synthesizedResult.original_word}
                </span>
              </div>
              <div className="p-3 rounded-lg bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700">
                <span className="text-[11px] text-slate-400 font-medium block">
                  ಸಂಶ್ಲೇಷಿತ ದೋಷಪೂರಿತ ಪದ (Corrupted Word):
                </span>
                <span className="text-base font-bold text-rose-600 font-kannada">
                  {synthesizedResult.corrupted_word}
                </span>
              </div>
            </div>

            <div>
              <span className="text-[11px] text-slate-400 font-medium block">
                ದೋಷಯುಕ್ತ ವಾಕ್ಯ (Corrupted Sentence):
              </span>
              <p className="text-base font-kannada text-slate-800 dark:text-slate-100 font-medium mt-1">
                {synthesizedResult.corrupted_sentence}
              </p>
            </div>
          </div>
        )}
      </div>

      {/* Vocabulary Statistics & Corpus Explorer */}
      {stats && (
        <div className="bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-2xl p-5 shadow-xs space-y-4">
          <h3 className="text-sm font-bold text-slate-900 dark:text-slate-100">
            ಕನ್ನಡ ಶಬ್ದಕೋಶ ಮತ್ತು ಭಾಷಾ ಮಾದರಿ ಅಂಕಿ-ಅಂಶಗಳು (Lexicon & LM Statistics)
          </h3>

          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-center">
            <div className="p-3 rounded-xl bg-slate-50 dark:bg-slate-900/40 border border-slate-200 dark:border-slate-700">
              <div className="text-xs text-slate-500">ಶಬ್ದಕೋಶ ಗಾತ್ರ (Vocabulary)</div>
              <div className="text-xl font-bold text-slate-900 dark:text-slate-100 mt-0.5">
                {stats.vocabulary_size} ಪದಗಳು
              </div>
            </div>
            <div className="p-3 rounded-xl bg-slate-50 dark:bg-slate-900/40 border border-slate-200 dark:border-slate-700">
              <div className="text-xs text-slate-500">ಒಟ್ಟು ಟೋಕನ್‌ಗಳು (Total Tokens)</div>
              <div className="text-xl font-bold text-slate-900 dark:text-slate-100 mt-0.5">
                {stats.total_tokens_indexed}
              </div>
            </div>
            <div className="p-3 rounded-xl bg-slate-50 dark:bg-slate-900/40 border border-slate-200 dark:border-slate-700">
              <div className="text-xs text-slate-500">ದ್ವಿ-ಪದ (Bigrams Indexed)</div>
              <div className="text-xl font-bold text-slate-900 dark:text-slate-100 mt-0.5">
                {stats.language_model_bigrams}
              </div>
            </div>
            <div className="p-3 rounded-xl bg-slate-50 dark:bg-slate-900/40 border border-slate-200 dark:border-slate-700">
              <div className="text-xs text-slate-500">ತ್ರಿ-ಪದ (Trigrams Indexed)</div>
              <div className="text-xl font-bold text-slate-900 dark:text-slate-100 mt-0.5">
                {stats.language_model_trigrams}
              </div>
            </div>
          </div>

          <div>
            <span className="text-xs font-semibold uppercase text-slate-400 block mb-2">
              ಅತ್ಯಧಿಕ ಆವರ್ತನದ ಕನ್ನಡ ಪದಗಳು (Top Frequent Words in Corpus):
            </span>
            <div className="flex flex-wrap gap-2">
              {stats.top_frequent_words.map((item, idx) => (
                <span
                  key={idx}
                  className="px-2.5 py-1 rounded-lg bg-slate-100 dark:bg-slate-700/60 text-slate-800 dark:text-slate-200 text-xs font-kannada flex items-center gap-1.5"
                >
                  <strong className="font-semibold">{item.word}</strong>
                  <span className="text-[10px] bg-slate-200 dark:bg-slate-600 px-1.5 py-0.2 rounded-full text-slate-600 dark:text-slate-300">
                    {item.count}
                  </span>
                </span>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
