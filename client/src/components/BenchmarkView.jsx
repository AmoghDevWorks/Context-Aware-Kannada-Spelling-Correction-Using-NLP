import React, { useState, useEffect } from "react";
import { BarChartIcon, PlayIcon, RefreshCwIcon, CheckIcon, AlertCircleIcon } from "./icons";
import { runBenchmark, getTestDatasets } from "../utils/api";

export default function BenchmarkView() {
  const [datasetType, setDatasetType] = useState("real_world");
  const [loading, setLoading] = useState(false);
  const [benchmarkResult, setBenchmarkResult] = useState(null);
  const [testDatasets, setTestDatasets] = useState(null);
  const [selectedSampleModel, setSelectedSampleModel] = useState("combined");
  const [errorMessage, setErrorMessage] = useState("");

  useEffect(() => {
    loadTestDatasets();
  }, []);

  const loadTestDatasets = async () => {
    try {
      const data = await getTestDatasets();
      setTestDatasets(data);
    } catch (err) {
      console.error(err);
    }
  };

  const handleRunBenchmark = async () => {
    setLoading(true);
    setErrorMessage("");
    try {
      const res = await runBenchmark(datasetType);
      setBenchmarkResult(res);
    } catch (err) {
      setErrorMessage(err.message || "Failed to execute benchmark.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Header card */}
      <div className="bg-gradient-to-r from-blue-50 via-indigo-50 to-purple-50 dark:from-slate-800 dark:via-slate-800/90 dark:to-slate-800 border border-indigo-200/60 dark:border-slate-700 rounded-2xl p-5 shadow-xs">
        <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
          <div>
            <h2 className="text-lg font-bold text-slate-900 dark:text-slate-100 flex items-center gap-2">
              <BarChartIcon className="w-5 h-5 text-indigo-600 dark:text-indigo-400" />
              ಪ್ರಯೋಗಗಳು ಮತ್ತು ಸಂಶೋಧನಾ ಮೌಲ್ಯಮಾಪನ (Experiments & Evaluation)
            </h2>
            <p className="text-xs sm:text-sm text-slate-600 dark:text-slate-300 mt-1">
              ಸಾಂಪ್ರದಾಯಿಕ ನಿಘಂಟು-ಆಧಾರಿತ (Model 1), ಆವರ್ತನ (Model 2), ಸಂದರ್ಭ (Model 3) ಮತ್ತು ಸಂಯೋಜಿತ (Model 4) ಮಾದರಿಗಳನ್ನು ಒಂದೇ ಪರೀಕ್ಷಾ ದತ್ತಾಂಶದ ಮೇಲೆ ತುಲನೆ ಮಾಡುವುದು.
            </p>
          </div>

          <div className="flex items-center gap-3">
            <select
              value={datasetType}
              onChange={(e) => setDatasetType(e.target.value)}
              className="text-xs sm:text-sm font-medium px-3 py-2 rounded-xl bg-white dark:bg-slate-700 border border-slate-300 dark:border-slate-600 text-slate-800 dark:text-slate-200 focus:outline-hidden cursor-pointer"
            >
              <option value="real_world">
                ನೈಜ ದೋಷ ದತ್ತಾಂಶ (Real-World Authentic Errors)
              </option>
              <option value="synthetic">
                ಸಂಶ್ಲೇಷಿತ ಪರೀಕ್ಷಾ ದತ್ತಾಂಶ (Synthetic Errors Test Set)
              </option>
            </select>

            <button
              onClick={handleRunBenchmark}
              disabled={loading}
              className="px-5 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-700 disabled:bg-slate-400 text-white font-semibold text-xs sm:text-sm flex items-center gap-2 shadow-sm transition cursor-pointer"
            >
              {loading ? (
                <>
                  <RefreshCwIcon className="w-4 h-4 animate-spin" />
                  <span>ಮೌಲ್ಯಮಾಪನ ಪ್ರಕ್ರಿಯೆ...</span>
                </>
              ) : (
                <>
                  <PlayIcon className="w-4 h-4" />
                  <span>ಬೆಂಚ್‌ಮಾರ್ಕ್ ರನ್ ಮಾಡಿ (Run Benchmark)</span>
                </>
              )}
            </button>
          </div>
        </div>
      </div>

      {/* Error display */}
      {errorMessage && (
        <div className="p-4 rounded-xl bg-rose-50 border border-rose-200 text-rose-700 text-sm flex items-center gap-2">
          <AlertCircleIcon className="w-5 h-5 text-rose-500" />
          <span>{errorMessage}</span>
        </div>
      )}

      {/* Dataset Summary Cards */}
      {testDatasets && (
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
          <div className="p-4 rounded-xl bg-white dark:bg-slate-800/80 border border-slate-200 dark:border-slate-700">
            <span className="text-xs font-semibold text-slate-500 dark:text-slate-400 uppercase">
              ನೈಜ ದೋಷ ಪರೀಕ್ಷಾ ವಾಕ್ಯಗಳು
            </span>
            <div className="text-2xl font-bold text-slate-900 dark:text-slate-100 mt-1">
              {testDatasets.real_world.count}
            </div>
            <span className="text-xs text-slate-500">
              ಮಾನವ ಸಹಜ ಕಾಗುಣಿತ ದೋಷಗಳು (Real-World Hand-Curated)
            </span>
          </div>

          <div className="p-4 rounded-xl bg-white dark:bg-slate-800/80 border border-slate-200 dark:border-slate-700">
            <span className="text-xs font-semibold text-slate-500 dark:text-slate-400 uppercase">
              ಹಿಡಿದಿಟ್ಟ ಸಂಶ್ಲೇಷಿತ ದೋಷಗಳು
            </span>
            <div className="text-2xl font-bold text-slate-900 dark:text-slate-100 mt-1">
              {testDatasets.synthetic.count}
            </div>
            <span className="text-xs text-slate-500">
              ಡೇಟಾ ಸೋರಿಕೆ ಇಲ್ಲದ ಪರೀಕ್ಷಾ ಸೆಟ್ (Leak-Free Held-out Split)
            </span>
          </div>

          <div className="p-4 rounded-xl bg-white dark:bg-slate-800/80 border border-slate-200 dark:border-slate-700">
            <span className="text-xs font-semibold text-slate-500 dark:text-slate-400 uppercase">
              ಶುದ್ಧ ನಿಯಂತ್ರಣ ವಾಕ್ಯಗಳು
            </span>
            <div className="text-2xl font-bold text-slate-900 dark:text-slate-100 mt-1">
              {testDatasets.clean_controls.count}
            </div>
            <span className="text-xs text-slate-500">
              ತಪ್ಪು ತಿದ್ದುಪಡಿ ದರ ಪರೀಕ್ಷೆಗಾಗಿ (Clean Control Sentences)
            </span>
          </div>
        </div>
      )}

      {/* Benchmark Results */}
      {benchmarkResult && (
        <div className="space-y-6 animate-in fade-in duration-200">
          {/* Main Comparative Metrics Table */}
          <div className="bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-2xl shadow-xs overflow-hidden">
            <div className="p-4 border-b border-slate-100 dark:border-slate-700 flex items-center justify-between">
              <div>
                <h3 className="text-sm font-bold text-slate-900 dark:text-slate-100">
                  ಪ್ರಾಯೋಗಿಕ ಫಲಿತಾಂಶ ಕೋಷ್ಟಕ (Quantitative Evaluation Results)
                </h3>
                <span className="text-xs text-slate-500">
                  ದತ್ತಾಂಶ:{" "}
                  <strong>
                    {benchmarkResult.dataset_type === "real_world"
                      ? "ನೈಜ ಮಾನವ ದೋಷಗಳು (Real-World Curated Errors)"
                      : "ಸಂಶ್ಲೇಷಿತ ದೋಷಗಳು (Synthetic Controlled Errors)"}
                  </strong>{" "}
                  ({benchmarkResult.total_test_instances} ಪರೀಕ್ಷಾ ನಿದರ್ಶನಗಳು)
                </span>
              </div>
            </div>

            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm">
                <thead className="bg-slate-50 dark:bg-slate-800/80 text-slate-600 dark:text-slate-400 font-semibold border-b border-slate-200 dark:border-slate-700">
                  <tr>
                    <th className="py-3 px-4">ಮಾದರಿ (System Model)</th>
                    <th className="py-3 px-4 text-center">ನಿಖರತೆ (Top-1 Accuracy)</th>
                    <th className="py-3 px-4 text-center">Top-3 ನಿಖರತೆ</th>
                    <th className="py-3 px-4 text-center">ಅಕ್ಷರ ದೋಷ ದರ (CER)</th>
                    <th className="py-3 px-4 text-center">ಪದ ದೋಷ ದರ (WER)</th>
                    <th className="py-3 px-4 text-center">ಪರಿಷ್ಕರಣೆ ಸೂಕ್ಷ್ಮತೆ (Precision)</th>
                    <th className="py-3 px-4 text-center">ತಪ್ಪು ತಿದ್ದುಪಡಿ ದರ (False Correction)</th>
                    <th className="py-3 px-4 text-center">ಸರಾಸರಿ ಸಮಯ (Latency)</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 dark:divide-slate-800 font-sans">
                  {Object.entries(benchmarkResult.models).map(([key, m]) => {
                    const isCombined = key === "combined";
                    return (
                      <tr
                        key={key}
                        className={`transition ${
                          isCombined
                            ? "bg-indigo-50/40 dark:bg-indigo-950/20 font-medium"
                            : "hover:bg-slate-50/50 dark:hover:bg-slate-800/50"
                        }`}
                      >
                        <td className="py-3.5 px-4 font-bold text-slate-800 dark:text-slate-100">
                          {m.model_name}
                          {isCombined && (
                            <span className="ml-2 text-[10px] font-bold px-1.5 py-0.5 rounded bg-indigo-100 dark:bg-indigo-900 text-indigo-700 dark:text-indigo-300">
                              Proposed
                            </span>
                          )}
                        </td>
                        <td className="py-3.5 px-4 text-center">
                          <span className="inline-block px-2.5 py-0.5 rounded-full font-bold bg-emerald-100 dark:bg-emerald-950/80 text-emerald-800 dark:text-emerald-300">
                            {m.accuracy}%
                          </span>
                        </td>
                        <td className="py-3.5 px-4 text-center text-slate-700 dark:text-slate-300 font-semibold">
                          {m.top_3_accuracy}%
                        </td>
                        <td className="py-3.5 px-4 text-center font-mono text-slate-700 dark:text-slate-300">
                          {m.cer}
                        </td>
                        <td className="py-3.5 px-4 text-center font-mono text-slate-700 dark:text-slate-300">
                          {m.wer}
                        </td>
                        <td className="py-3.5 px-4 text-center text-slate-700 dark:text-slate-300">
                          {m.precision}%
                        </td>
                        <td className="py-3.5 px-4 text-center font-semibold text-rose-600 dark:text-rose-400">
                          {m.false_correction_rate}%
                        </td>
                        <td className="py-3.5 px-4 text-center text-slate-500 font-mono text-xs">
                          {m.avg_latency_ms} ms
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          </div>

          {/* Qualitative Sample Inspector */}
          <div className="bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-2xl p-5 shadow-xs">
            <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3 mb-4">
              <div>
                <h3 className="text-sm font-bold text-slate-900 dark:text-slate-100">
                  ನಿದರ್ಶನಗಳ ಆಳವಾದ ವಿಶ್ಲೇಷಣೆ (Qualitative Sample Case Inspection)
                </h3>
                <span className="text-xs text-slate-500">
                  ಪರೀಕ್ಷಾ ವಾಕ್ಯಗಳಲ್ಲಿ ಮಾದರಿಯ ನಿರ್ಧಾರಗಳು ಮತ್ತು ತಿದ್ದುಪಡಿಗಳು
                </span>
              </div>

              {/* Sample model switcher */}
              <div className="flex items-center gap-1 bg-slate-100 dark:bg-slate-700/80 p-1 rounded-xl text-xs">
                {Object.keys(benchmarkResult.models).map((mKey) => (
                  <button
                    key={mKey}
                    onClick={() => setSelectedSampleModel(mKey)}
                    className={`px-2.5 py-1 rounded-lg capitalize font-medium transition cursor-pointer ${
                      selectedSampleModel === mKey
                        ? "bg-white dark:bg-slate-900 text-slate-900 dark:text-white font-bold shadow-xs"
                        : "text-slate-600 dark:text-slate-300"
                    }`}
                  >
                    {mKey}
                  </button>
                ))}
              </div>
            </div>

            {/* List of sample cases */}
            <div className="space-y-3">
              {(
                benchmarkResult.models[selectedSampleModel]?.sample_details || []
              ).map((sample, sIdx) => (
                <div
                  key={sIdx}
                  className={`p-3.5 rounded-xl border text-xs sm:text-sm ${
                    sample.is_correct
                      ? "bg-emerald-50/40 dark:bg-emerald-950/20 border-emerald-200 dark:border-emerald-900/40"
                      : "bg-rose-50/40 dark:bg-rose-950/20 border-rose-200 dark:border-rose-900/40"
                  }`}
                >
                  <div className="flex items-center justify-between font-semibold mb-1.5">
                    <div className="flex items-center gap-2">
                      <span
                        className={`w-5 h-5 rounded-full flex items-center justify-center text-white text-[10px] font-bold ${
                          sample.is_correct ? "bg-emerald-600" : "bg-rose-600"
                        }`}
                      >
                        {sample.is_correct ? "✓" : "✗"}
                      </span>
                      <span className="text-slate-700 dark:text-slate-300">
                        ನಿದರ್ಶನ #{sIdx + 1}
                      </span>
                    </div>
                    <div className="text-[11px] text-slate-500 font-mono">
                      CER: {sample.cer} | WER: {sample.wer}
                    </div>
                  </div>

                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 mt-2">
                    <div>
                      <span className="text-[11px] text-slate-400 block font-medium">
                        ದೋಷಪೂರಿತ ವಾಕ್ಯ (Corrupted Input):
                      </span>
                      <p className="font-kannada text-slate-800 dark:text-slate-200 mt-0.5">
                        {sample.corrupted_sentence}
                      </p>
                    </div>
                    <div>
                      <span className="text-[11px] text-slate-400 block font-medium">
                        ಮಾದರಿಯ ತಿದ್ದುಪಡಿ (Model Output):
                      </span>
                      <p className="font-kannada text-slate-800 dark:text-slate-200 mt-0.5">
                        {sample.corrected_sentence}
                      </p>
                    </div>
                  </div>

                  <div className="mt-2.5 pt-2 border-t border-slate-200/60 dark:border-slate-700/60 flex flex-wrap items-center gap-4 text-xs">
                    <div>
                      <span className="text-slate-400">ಗುರಿ ಪದ: </span>
                      <strong className="font-kannada text-slate-700 dark:text-slate-200">
                        {sample.gold_word}
                      </strong>
                    </div>
                    <div>
                      <span className="text-slate-400">ಆಯ್ಕೆಯಾದ ಪದ: </span>
                      <strong
                        className={`font-kannada ${
                          sample.is_correct
                            ? "text-emerald-700 dark:text-emerald-400"
                            : "text-rose-700 dark:text-rose-400"
                        }`}
                      >
                        {sample.selected_word || "None"}
                      </strong>
                    </div>
                    <div>
                      <span className="text-slate-400">ಅಭ್ಯರ್ಥಿ ಪಟ್ಟಿ: </span>
                      <span className="font-kannada text-slate-600 dark:text-slate-300">
                        {sample.candidates.join(", ")}
                      </span>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
