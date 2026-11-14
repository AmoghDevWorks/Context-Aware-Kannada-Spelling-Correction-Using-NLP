# Context-Aware Kannada Spelling Correction Using Natural Language Processing

An applied NLP research and engineering system for Kannada spelling correction that goes beyond traditional dictionary lookups by combining **character-level spelling similarity**, **corpus word frequency**, and **sentence-context language modeling**.

---

## 📌 Project Overview & Research Question

Traditional spell checkers commonly rely on a dictionary:
1. Split sentence into words.
2. Flag words absent from the lexicon (non-word errors).
3. Suggest words with the lowest edit distance (Levenshtein distance).

**The Core Problem:**
- Multiple words often share the exact same edit distance to a misspelling.
- A dictionary alone cannot determine which candidate makes semantic and grammatical sense in the sentence.

**The Research Question:**
> *Does using sentence context improve Kannada spelling correction compared with traditional dictionary-based correction?*

---

## 🏗️ 5-Stage System Architecture

```text
               Kannada Text Input
                       │
                       ▼
          1. Text Normalisation (Unicode NFC, ZWNJ/ZWJ cleanup)
                       │
                       ▼
          2. Tokenisation & Character Spans (Offsets & Punctuation preserved)
                       │
                       ▼
          3. Lexicon Detection (BK-Tree metric search over Kannada vocabulary)
                       │
          ┌────────────┴────────────┐
          ▼                         ▼
     Known Word                Unknown Word (Suspected Error)
          │                         │
          │                         ▼
          │            4. Candidate Generation
          │               - Levenshtein & Damerau-Levenshtein
          │               - Kannada Phonetic Weighted Distance (Alpaprana/Mahaprana, 
          │                 short/long vowels, sibilants, retroflex)
          │                         │
          └────────────┬────────────┘
                       │
                       ▼
          5. Candidate Ranking & Selection
             - Model 1: Traditional Baseline (Edit Distance)
             - Model 2: Candidate Generation + Word Frequency
             - Model 3: Contextual Language Model Scoring (Trigram/Bigram smoothed LM)
             - Model 4: Combined Hybrid Scoring
                       │
                       ▼
             Reconstructed Corrected Kannada Text
                       │
                       ▼
             Evaluation & Side-by-Side Comparison
```

---

## 🔬 Experimental Models Compared

| Model | Method | Purpose |
|---|---|---|
| **Model 1: Baseline** | Dictionary Lookup + Edit Distance | Traditional spell checker baseline |
| **Model 2: Frequency** | Candidate Generation + Word Frequency | Tests if corpus frequency improves selection |
| **Model 3: Contextual LM** | Candidate Generation + Sentence Context LM | Tests value of surrounding sentence context |
| **Model 4: Combined Hybrid** | $\text{FinalScore} = \alpha \cdot \text{Context} + \beta \cdot \text{Freq} - \gamma \cdot \text{Distance}$ | Full proposed system with tunable weights |

---

## 📊 Evaluation Metrics (IDEA.md Section 8)

- **Correction Accuracy (Top-1 & Top-3)**: % of error cases where the intended gold correction is chosen.
- **Character Error Rate (CER)**: Levenshtein distance between system output and reference text / reference character count.
- **Word Error Rate (WER)**: Word-level edit distance / reference word count.
- **Precision**: Proportion of changes made that were correct.
- **False Correction Rate**: Rate at which clean, error-free words are erroneously modified (evaluated on held-out clean control sentences).

---

## 📁 Repository Structure

```text
.
├── IDEA.md                     # Research proposal & problem specification
├── README.md                   # Complete system documentation
├── server/                     # FastAPI Backend Server
│   ├── main.py                 # FastAPI application entry point
│   ├── requirements.txt        # Backend dependencies
│   ├── controllers/            # API Controllers
│   │   ├── spell_controller.py   # Text correction & candidate inspection
│   │   ├── eval_controller.py    # Benchmark execution & dataset queries
│   │   └── dataset_controller.py # Corpus stats & error synthesizer
│   ├── routes/                 # FastAPI Route Definitions
│   │   ├── spell_routes.py       # /api/spell/check, /api/spell/compare, /api/spell/candidates
│   │   ├── eval_routes.py        # /api/eval/benchmark, /api/eval/datasets
│   │   └── dataset_routes.py     # /api/dataset/stats, /api/dataset/synthesize
│   ├── services/               # Core NLP Services
│   │   ├── spell_service.py      # Spell checking coordinator service
│   │   ├── data_builder.py       # Corpus processor & leak-free dataset builder
│   │   └── nlp/
│   │       ├── normalizer.py     # Kannada Unicode NFC & diacritic normalizer
│   │       ├── akshara.py        # Syllable parser & phonetic confusion matrix
│   │       ├── tokenizer.py      # Sentence & word tokenizer with exact spans
│   │       ├── distance.py       # Levenshtein, Damerau, & Weighted Phonetic distance
│   │       ├── lexicon.py        # BK-Tree metric tree for sub-ms candidate lookup
│   │       ├── language_model.py # Interpolated Trigram & Bigram Kannada LM
│   │       ├── rankers.py        # Model 1, Model 2, Model 3, and Model 4 implementations
│   │       ├── error_synthesizer.py # Authentic Kannada phonetic error generator
│   │       └── evaluator.py      # CER, WER, Accuracy, Precision & FCR calculator
│   ├── data/                   # Data assets (held-out partitions)
│   │   ├── kannada_corpus.txt    # Clean Kannada sentence corpus
│   │   ├── kannada_vocab.json    # Vocabulary frequency index
│   │   ├── test_synthetic.json   # Held-out synthetic test set (leak-free)
│   │   ├── test_real_world.json  # Hand-curated authentic Kannada errors
│   │   └── test_clean.json       # Clean control sentences
│   └── tests/                  # Unit and integration test suite
│       └── test_nlp_pipeline.py  # Comprehensive test cases
└── client/                     # React + Vite + Tailwind CSS Frontend
    ├── src/
    │   ├── App.jsx             # Main interactive application
    │   ├── components/
    │   │   ├── Navbar.jsx            # Header & tab navigation
    │   │   ├── SpellChecker.jsx      # Interactive corrector & live diff
    │   │   ├── CandidateModal.jsx    # Candidate ranking inspector drawer
    │   │   ├── BenchmarkView.jsx     # Side-by-side research benchmark runner
    │   │   ├── SynthesizerView.jsx   # Synthetic error sandbox & corpus stats
    │   │   ├── ArchitectureGuide.jsx # Interactive 5-stage NLP architecture guide
    │   │   └── icons.jsx             # Embedded SVG icons
    │   ├── utils/
    │   │   └── api.js                # Backend API client
    │   └── index.css                 # Tailwind CSS & Kannada font utilities
    └── package.json
```

---

## 🚀 Getting Started

### 1. Start the Backend Server (FastAPI)

```bash
cd server

# Activate the existing virtual environment (Windows PowerShell)
.\venv\Scripts\Activate.ps1

# (Optional) Run tests to verify the pipeline
python -m unittest discover -s tests

# Start FastAPI development server
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

- API Base URL: `http://localhost:8000`
- Interactive OpenAPI Docs: `http://localhost:8000/docs`

### 2. Start the Frontend (React + Vite)

```bash
cd client

# Start Vite development server
npm run dev
```

- Client Application URL: `http://localhost:5173`

---

## 🌟 Key Features

1. **Interactive Spell Corrector**:
   - Real-time token highlighting and clickable candidates modal.
   - 4-Model Switcher: Test Model 1 (Baseline), Model 2 (Frequency), Model 3 (Context), or Model 4 (Combined).
   - "Compare All Models" mode to see side-by-side corrections from all four models simultaneously.
   - Hyperparameter sliders to tune $\alpha$, $\beta$, and $\gamma$ weights live.

2. **Automated Evaluation Benchmark**:
   - Compare all four models on held-out **Real-World** and **Synthetic** datasets.
   - Instant calculation of **Accuracy**, **Top-3 Accuracy**, **CER**, **WER**, **Precision**, **False Correction Rate**, and **Latency**.
   - Sample-by-sample analysis showing where Context-Aware ranking succeeded.

3. **Synthetic Error Generation Lab**:
   - Inject realistic Kannada phonetic mistakes (Alpaprana/Mahaprana, vowel length, sibilants, retroflex) into any clean sentence.
   - Directly transfer synthesized sentences into the corrector.

4. **100% Zero-Leakage Guarantee**:
   - Sentences were partitioned into Train, Validation, and Held-Out Test sets **before** error injection (as prescribed in IDEA.md Section 6.4).
