/**
 * API client for Context-Aware Kannada Spelling Correction backend.
 */

const BASE_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

export async function checkText({
  text,
  model_type = "combined",
  alpha = 0.5,
  beta = 0.25,
  gamma = 0.25,
  max_candidates = 10,
}) {
  const res = await fetch(`${BASE_URL}/api/spell/check`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      text,
      model_type,
      alpha,
      beta,
      gamma,
      max_candidates,
    }),
  });
  if (!res.ok) {
    throw new Error(`Failed to check text: ${res.statusText}`);
  }
  return res.json();
}

export async function compareModels(sentence) {
  const res = await fetch(`${BASE_URL}/api/spell/compare`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ sentence }),
  });
  if (!res.ok) {
    throw new Error(`Failed to compare models: ${res.statusText}`);
  }
  return res.json();
}

export async function inspectCandidates(word, max_distance = 2) {
  const res = await fetch(`${BASE_URL}/api/spell/candidates`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ word, max_distance }),
  });
  if (!res.ok) {
    throw new Error(`Failed to inspect candidates: ${res.statusText}`);
  }
  return res.json();
}

export async function runBenchmark(dataset_type = "real_world") {
  const res = await fetch(
    `${BASE_URL}/api/eval/benchmark?dataset_type=${encodeURIComponent(dataset_type)}`
  );
  if (!res.ok) {
    throw new Error(`Failed to run benchmark: ${res.statusText}`);
  }
  return res.json();
}

export async function getTestDatasets() {
  const res = await fetch(`${BASE_URL}/api/eval/datasets`);
  if (!res.ok) {
    throw new Error(`Failed to fetch test datasets: ${res.statusText}`);
  }
  return res.json();
}

export async function getDatasetStats() {
  const res = await fetch(`${BASE_URL}/api/dataset/stats`);
  if (!res.ok) {
    throw new Error(`Failed to fetch dataset stats: ${res.statusText}`);
  }
  return res.json();
}

export async function synthesizeError(sentence) {
  const res = await fetch(`${BASE_URL}/api/dataset/synthesize`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ sentence }),
  });
  if (!res.ok) {
    throw new Error(`Failed to synthesize error: ${res.statusText}`);
  }
  return res.json();
}

export async function checkServerHealth() {
  try {
    const res = await fetch(`${BASE_URL}/api/test`, { signal: AbortSignal.timeout(3000) });
    return res.ok;
  } catch {
    return false;
  }
}
