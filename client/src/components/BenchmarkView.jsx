import React, { useState, useEffect } from "react";
import { PlayIcon, RefreshCwIcon } from "./icons";
import { runBenchmark, getTestDatasets } from "../utils/api";

export default function BenchmarkView() {
  const [datasetType, setDatasetType] = useState("real_world");
  const [loading, setLoading] = useState(false);
  const [benchmarkResult, setBenchmarkResult] = useState(null);
  const [testDatasets, setTestDatasets] = useState(null);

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
    try {
      const res = await runBenchmark(datasetType);
      setBenchmarkResult(res);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6 max-w-5xl mx-auto">
      {/* Clean Header & Controls */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-4 border-b border-zinc-200/80 dark:border-zinc-800">
        <div>
          <h2 className="text-base font-bold text-zinc-900 dark:text-zinc-100">
            Model Evaluation & Research Benchmark
          </h2>
          <p className="text-xs text-zinc-500">
            Compare Baseline, Frequency, Context LM, and Combined models on test datasets.
          </p>
        </div>

        <div className="flex items-center gap-2">
          <select
            value={datasetType}
            onChange={(e) => setDatasetType(e.target.value)}
            className="text-xs px-2.5 py-1.5 rounded-lg border border-zinc-200 dark:border-zinc-800 bg-white dark:bg-zinc-900 text-zinc-800 dark:text-zinc-200 focus:outline-hidden cursor-pointer"
          >
            <option value="real_world">Real-World Errors (Curated)</option>
            <option value="synthetic">Synthetic Errors (Controlled)</option>
          </select>

          <button
            onClick={handleRunBenchmark}
            disabled={loading}
            className="px-3.5 py-1.5 rounded-xl bg-zinc-900 dark:bg-zinc-100 hover:bg-zinc-800 dark:hover:bg-white text-white dark:text-zinc-900 font-medium text-xs transition disabled:opacity-40 flex items-center gap-1.5 cursor-pointer"
          >
            {loading ? (
              <>
                <RefreshCwIcon className="w-3.5 h-3.5 animate-spin" />
                <span>Running benchmark...</span>
              </>
            ) : (
              <>
                <PlayIcon className="w-3.5 h-3.5" />
                <span>Run Benchmark</span>
              </>
            )}
          </button>
        </div>
      </div>

      {/* Dataset quick info */}
      {testDatasets && (
        <div className="flex flex-wrap gap-4 text-xs text-zinc-400">
          <span>Real-world samples: <strong className="text-zinc-700 dark:text-zinc-300">{testDatasets.real_world.count}</strong></span>
          <span>•</span>
          <span>Synthetic test samples: <strong className="text-zinc-700 dark:text-zinc-300">{testDatasets.synthetic.count}</strong></span>
          <span>•</span>
          <span>Clean control samples: <strong className="text-zinc-700 dark:text-zinc-300">{testDatasets.clean_controls.count}</strong></span>
        </div>
      )}

      {/* Results Table */}
      {benchmarkResult ? (
        <div className="border border-zinc-200 dark:border-zinc-800 rounded-xl overflow-hidden bg-white dark:bg-zinc-900">
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="bg-zinc-50 dark:bg-zinc-800/60 text-zinc-500 font-semibold border-b border-zinc-200 dark:border-zinc-800">
                <tr>
                  <th className="py-2.5 px-3">System Model</th>
                  <th className="py-2.5 px-3 text-center">Top-1 Accuracy</th>
                  <th className="py-2.5 px-3 text-center">Top-3 Accuracy</th>
                  <th className="py-2.5 px-3 text-center">CER</th>
                  <th className="py-2.5 px-3 text-center">WER</th>
                  <th className="py-2.5 px-3 text-center">Precision</th>
                  <th className="py-2.5 px-3 text-center">False Correction</th>
                  <th className="py-2.5 px-3 text-center">Latency</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-zinc-100 dark:divide-zinc-800">
                {Object.entries(benchmarkResult.models).map(([key, m]) => (
                  <tr key={key} className="hover:bg-zinc-50/50 dark:hover:bg-zinc-800/40">
                    <td className="py-2.5 px-3 font-semibold text-zinc-800 dark:text-zinc-200">
                      {m.model_name}
                    </td>
                    <td className="py-2.5 px-3 text-center font-bold text-emerald-600 dark:text-emerald-400">
                      {m.accuracy}%
                    </td>
                    <td className="py-2.5 px-3 text-center text-zinc-600 dark:text-zinc-400">
                      {m.top_3_accuracy}%
                    </td>
                    <td className="py-2.5 px-3 text-center font-mono text-zinc-500">
                      {m.cer}
                    </td>
                    <td className="py-2.5 px-3 text-center font-mono text-zinc-500">
                      {m.wer}
                    </td>
                    <td className="py-2.5 px-3 text-center text-zinc-600 dark:text-zinc-400">
                      {m.precision}%
                    </td>
                    <td className="py-2.5 px-3 text-center text-zinc-500">
                      {m.false_correction_rate}%
                    </td>
                    <td className="py-2.5 px-3 text-center font-mono text-zinc-400">
                      {m.avg_latency_ms} ms
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      ) : (
        <div className="py-12 text-center text-xs text-zinc-400 border border-dashed border-zinc-200 dark:border-zinc-800 rounded-xl">
          Click "Run Benchmark" above to evaluate all 4 models on the selected test dataset.
        </div>
      )}
    </div>
  );
}
