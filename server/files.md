# Backend Architecture & File Directory Guide

This document provides a comprehensive explanation of every file and directory in the `server/` folder, detailing its specific role, underlying algorithms, data structures, and how it interacts within the Context-Aware Kannada Spelling Correction NLP pipeline.

---

## 🗺️ High-Level Directory Tree

```text
server/
├── main.py                     # FastAPI server entry point and middleware configuration
├── requirements.txt            # Python environment dependencies
├── README.md                   # Server setup and run instructions
├── files.md                    # Detailed documentation of all backend files (this file)
├── __init__.py                 # Root server package marker
│
├── controllers/                # Request validation and controller layer
│   ├── __init__.py
│   ├── spell_controller.py     # Spell checking, candidate inspection, model comparison logic
│   ├── eval_controller.py      # Benchmark evaluation runner & test dataset handler
│   └── dataset_controller.py   # Vocabulary statistics & on-demand error synthesis
│
├── routes/                     # FastAPI endpoint definitions (routing layer)
│   ├── __init__.py
│   ├── spell_routes.py         # Routes under /api/spell
│   ├── eval_routes.py          # Routes under /api/eval
│   └── dataset_routes.py       # Routes under /api/dataset
│
├── services/                   # Business logic and NLP pipeline implementation
│   ├── __init__.py
│   ├── spell_service.py        # Central coordinator service for the NLP pipeline
│   ├── data_builder.py         # Leak-free train/val/test splitter and corpus builder
│   │
│   └── nlp/                    # Core Natural Language Processing modules
│       ├── __init__.py
│       ├── normalizer.py       # Unicode NFC normalization & character classification
│       ├── akshara.py          # Kannada syllable (Akshara) parsing & confusion matrix
│       ├── tokenizer.py        # Sentence/word tokenization with exact character spans
│       ├── distance.py         # Levenshtein, Damerau, & Phonetic weighted distance
│       ├── lexicon.py          # BK-Tree metric tree for sub-millisecond candidate lookup
│       ├── language_model.py   # Interpolated Trigram/Bigram Kannada Language Model
│       ├── rankers.py          # Implementations of Models 1, 2, 3, and 4
│       ├── error_synthesizer.py# Linguistically authentic Kannada error generator
│       └── evaluator.py        # Accuracy, CER, WER, Precision & FCR metric engine
│
├── data/                       # Datasets, corpora, and vocabulary assets
│   ├── kannada_corpus.txt      # Clean Kannada sentence corpus across diverse topics
│   ├── kannada_vocab.json      # Indexed Kannada vocabulary with frequency counts
│   ├── test_synthetic.json     # Held-out synthetic test set (leak-free)
│   ├── test_real_world.json    # Hand-curated authentic human spelling mistakes
│   └── test_clean.json         # Clean control sentences for false correction rate testing
│
└── tests/                      # Automated unit and integration tests
    ├── __init__.py
    └── test_nlp_pipeline.py    # Complete test suite verifying all NLP modules
```

---

## 📄 File-by-File Detailed Guide

### 1. Root Server Files

#### `server/main.py`
- **Role**: Application Entry Point.
- **Job**:
  - Initializes the FastAPI app with OpenAPI metadata.
  - Dynamically registers the `server/` directory into `sys.path` so that modules can be loaded from both inside `server/` and from the root project folder.
  - Configures **CORS Middleware** allowing cross-origin requests from the React client (`http://localhost:5173`).
  - Implements an **async lifespan handler** that preloads and initializes the vocabulary and language model into memory on startup (eliminating cold-start latency for the first user query).
  - Mounts the route groups: `spell_routes`, `eval_routes`, and `dataset_routes`.
  - Provides root status check endpoints (`/` and `/api/test`).

#### `server/requirements.txt`
- **Role**: Dependency Specification.
- **Job**: Specifies the exact Python packages required by the backend:
  - `fastapi`: High-performance asynchronous web framework.
  - `uvicorn[standard]`: ASGI production server.
  - `pydantic`: Robust data parsing and request validation.

#### `server/README.md`
- **Role**: Developer Quickstart Guide.
- **Job**: Outlines environment setup, virtual environment activation, command-line arguments, API tables, and test commands.

---

### 2. Routes Layer (`server/routes/`)

The routing layer maps HTTP requests to their corresponding controllers while handling URL prefixes and tags for Swagger documentation.

#### `server/routes/spell_routes.py`
- **Prefix**: `/api/spell`
- **Endpoints**:
  - `POST /api/spell/check`: Accepts a text payload, runs error detection, candidate generation, and returns corrected tokens.
  - `POST /api/spell/compare`: Runs all 4 models simultaneously on a single sentence for side-by-side comparative analysis.
  - `POST /api/spell/candidates`: Returns candidate words and distances for a specific isolated word.

#### `server/routes/eval_routes.py`
- **Prefix**: `/api/eval`
- **Endpoints**:
  - `GET /api/eval/benchmark?dataset_type={real_world|synthetic}`: Executes the quantitative evaluation suite across all 4 models and returns Accuracy, CER, WER, Precision, and Latency.
  - `GET /api/eval/datasets`: Returns sample records from the curated test datasets for UI inspection.

#### `server/routes/dataset_routes.py`
- **Prefix**: `/api/dataset`
- **Endpoints**:
  - `GET /api/dataset/stats`: Returns corpus statistics, vocabulary size, total token counts, and top frequent words.
  - `POST /api/dataset/synthesize`: Takes a clean Kannada sentence and injects controlled phonetic spelling errors into it.

---

### 3. Controllers Layer (`server/controllers/`)

The controller layer defines request/response Pydantic models, validates incoming JSON payloads, and delegates processing to `spell_service`.

#### `server/controllers/spell_controller.py`
- **Job**:
  - Validates `CheckTextRequest`: text string, chosen `model_type` (`baseline`, `frequency`, `contextual`, `combined`), and optional hyperparameter weights (`alpha`, `beta`, `gamma`).
  - Validates `CompareRequest`: sentence to be compared across all models.
  - Validates `CandidateRequest`: target word and maximum edit distance threshold.
  - Calls `spell_service.check_text()`, `spell_service.compare_models()`, or lexicon candidate lookup.

#### `server/controllers/eval_controller.py`
- **Job**:
  - Handles `run_benchmark_controller()`: Loads requested test dataset (`real_world` or `synthetic`), executes the evaluation pipeline via `spell_service.run_benchmark()`, and structures the response.
  - Handles `get_test_datasets_controller()`: Reads and returns JSON datasets from `server/data/`.

#### `server/controllers/dataset_controller.py`
- **Job**:
  - Handles `get_dataset_stats_controller()`: Extracts token count metrics, vocabulary size, and unigram/bigram/trigram counts.
  - Handles `synthesize_error_controller()`: Uses `KannadaErrorSynthesizer` to inject realistic errors on demand.

---

### 4. Core Services Layer (`server/services/`)

#### `server/services/spell_service.py`
- **Role**: Central Orchestrator / Singleton Service.
- **Job**:
  - Manages the lifecycle of `KannadaLexicon`, `KannadaNGramLM`, and `KannadaErrorSynthesizer`.
  - Implements `initialize()`: Reads `kannada_vocab.json` to populate the lexicon and BK-Tree, and trains the interpolated n-gram language model on `kannada_corpus.txt`.
  - Implements `check_sentence()`: The heart of the pipeline:
    1. Normalizes the sentence.
    2. Tokenizes words with character spans.
    3. Identifies non-word errors by checking lexicon existence.
    4. For each error, queries the BK-Tree for candidates within edit distance $\le 2$.
    5. Ranks candidates using the selected model (Baseline, Frequency, Contextual LM, or Combined).
    6. Reconstructs the sentence preserving all original punctuation and whitespace offsets.
  - Implements `check_text()`: Handles multi-sentence text.
  - Implements `compare_models()`: Runs Models 1, 2, 3, and 4 on the same sentence and collates their outputs.
  - Implements `run_benchmark()`: Runs all models against the held-out test datasets.

#### `server/services/data_builder.py`
- **Role**: Dataset Preparation & Anti-Leakage Builder.
- **Job**:
  - Reads `kannada_corpus.txt`.
  - **Zero Data Leakage Split (Section 6.4)**: Strictly partitions clean sentences into **Train (70%)**, **Validation (15%)**, and **Held-Out Test (15%)** *before* any corruptions are generated.
  - Builds `kannada_vocab.json` solely from Train + Validation sentences.
  - Uses `KannadaErrorSynthesizer` on the untouched Test sentences to generate `test_synthetic.json`.
  - Saves clean test sentences into `test_clean.json` (used for False Correction Rate control testing).

---

### 5. NLP Modules Layer (`server/services/nlp/`)

#### `server/services/nlp/normalizer.py`
- **Job**: Text normalization and Kannada Unicode categorization.
- **Key Details**:
  - Normalizes text to Unicode Standard **NFC Form** (`unicodedata.normalize('NFC', text)`).
  - Removes invisible control characters: Zero-Width Non-Joiner (ZWNJ `\u200C`) and Zero-Width Joiner (ZWJ `\u200D`) which often cause identical-looking Kannada words to fail string equality checks.
  - Normalizes smart quotes, em-dashes, and multiple whitespaces.
  - Classifies Kannada characters (Consonants, Independent Vowels, Matras, Halanta, Anusvara, Visarga, Numerals).

#### `server/services/nlp/akshara.py`
- **Job**: Orthographic Syllable (Akshara) Parser & Linguistic Knowledge Base.
- **Key Details**:
  - Unlike English, Kannada writing is syllabic (*Akshara*). An akshara consists of an independent vowel, or a base consonant with optional subscript consonants (*Vattakshara* connected by Virama `್`), optional vowel signs (*Matras*), and optional Anusvara/Visarga.
  - `split_into_aksharas("ಪುಸ್ತಕ")` $\rightarrow$ `["ಪು", "ಸ್ತ", "ಕ"]`.
  - Maintains `CONFUSED_PAIRS`: Linguistic mapping of commonly confused Kannada letters:
    - **Short vs Long Vowels**: `ಿ` $\leftrightarrow$ `ೀ`, `ು` $\leftrightarrow$ `ೂ`, `ೆ` $\leftrightarrow$ `ೇ`, `ೊ` $\leftrightarrow$ `ೋ`.
    - **Alpaprana vs Mahaprana**: `ಕ` $\leftrightarrow$ `ಖ`, `ಗ` $\leftrightarrow$ `ಘ`, `ತ` $\leftrightarrow$ `ಥ`, `ದ` $\leftrightarrow$ `ಧ`, `ಬ` $\leftrightarrow$ `ಭ`, etc.
    - **Sibilants**: `ಶ` $\leftrightarrow$ `ಷ` $\leftrightarrow$ `ಸ`.
    - **Retroflex / Dental**: `ಲ` $\leftrightarrow$ `ಳ`, `ನ` $\leftrightarrow$ `ಣ`, `ರ` $\leftrightarrow$ `ಱ`.

#### `server/services/nlp/tokenizer.py`
- **Job**: Tokenization with Character Span Preservation.
- **Key Details**:
  - `tokenize_sentences()`: Splits paragraphs by punctuation (`.`, `!`, `?`, `।`, `॥`).
  - `tokenize_words_with_spans()`: Splits words while recording exact `start` and `end` character indices and separating leading/trailing punctuation (quotes, commas, brackets).
  - `reconstruct_sentence()`: Replaces error words at their exact original string slice from back to front, ensuring original whitespace and punctuation are untouched.

#### `server/services/nlp/distance.py`
- **Job**: Distance Metrics & Similarity Scoring.
- **Key Details**:
  - `levenshtein_distance()`: Standard minimum character edit distance.
  - `damerau_levenshtein_distance()`: Accounts for adjacent character transpositions.
  - `akshara_levenshtein_distance()`: Computes distance at the syllable level.
  - `weighted_kannada_distance()`: **Phonetically-informed weighted distance**. If two differing characters belong to `CONFUSED_PAIRS` (e.g. `ಿ` vs `ೀ` or `ಕ` vs `ಖ`), substitution cost is discounted to `0.5` instead of `1.0`.

#### `server/services/nlp/lexicon.py`
- **Job**: Vocabulary Manager & Burkhard-Keller (BK) Metric Tree.
- **Key Details**:
  - Linear search over thousands of Kannada words for edit distance $\le 2$ can take 20–50ms.
  - Implements a **BK-Tree (`BKTree`)**: A metric tree exploiting the triangle inequality of discrete metric spaces ($|d(u, w) - d(u, v)| \le d(v, w)$).
  - Prunes non-matching subtrees, enabling candidate generation in **$< 1$ millisecond**.
  - Computes Laplace log-normalized frequency scores: $\log(1 + \text{count}) / \log(1 + \text{max\_count})$.

#### `server/services/nlp/language_model.py`
- **Job**: Contextual Language Modeling.
- **Key Details**:
  - Implements `KannadaNGramLM`: An interpolated Trigram, Bigram, and Unigram Language Model with Jelinek-Mercer smoothing:
    $$P(w_i \mid w_{i-1}, w_{i-2}) = \lambda_3 P_3 + \lambda_2 P_2 + \lambda_1 P_1 + \epsilon$$
  - `score_candidate(candidate, sentence_tokens, target_index)`: Evaluates candidate fitness by scoring both:
    1. Left-to-candidate transition: $P(c \mid w_{i-1}, w_{i-2})$
    2. Candidate-to-right transitions: $P(w_{i+1} \mid c, w_{i-1})$ and $P(w_{i+2} \mid w_{i+1}, c)$
  - Combines log-likelihoods into a normalized context score between `0.0` and `1.0`.

#### `server/services/nlp/rankers.py`
- **Job**: Candidate Ranking across all 4 experimental models (Section 7).
- **Key Details**:
  - **`rank_model_1_baseline()`**: Ranks purely by edit distance: $\text{Score} = 1 / (1 + \text{dist})$.
  - **`rank_model_2_frequency()`**: Ranks by combining edit distance ($60\%$) and unigram corpus frequency ($40\%$).
  - **`rank_model_3_contextual()`**: Ranks by sentence context transition likelihood ($75\%$) + edit distance ($25\%$).
  - **`rank_model_4_combined()`**: The full proposed hybrid scoring formulation (Section 5 Stage 4):
    $$\text{FinalScore} = \alpha \cdot \text{ContextScore} + \beta \cdot \text{FrequencyScore} + \gamma \cdot (1 - \text{NormDistance})$$

#### `server/services/nlp/error_synthesizer.py`
- **Job**: Controlled Error Injection.
- **Key Details**:
  - Injects realistic, human-like spelling errors based on Kannada phonetics.
  - Corruption types: Vowel length confusion, Mahaprana/Alpaprana swap, Sibilant swap, Retroflex swap, adjacent transposition, character omission, and insertion.
  - Automatically classifies whether the resulting corrupted token is a `non-word` (absent from dictionary) or a `real-word` error.

#### `server/services/nlp/evaluator.py`
- **Job**: Quantitative Metric Engine (Section 8).
- **Key Details**:
  - `compute_cer(hypothesis, reference)`: Character Error Rate.
  - `compute_wer(hypothesis, reference)`: Word Error Rate.
  - `evaluate_model_pipeline()`: Computes Top-1 Accuracy, Top-3 Accuracy, CER, WER, Precision of replacements, and **False Correction Rate** on clean control sentences.

---

### 6. Data Assets Layer (`server/data/`)

- **`kannada_corpus.txt`**: Curated clean Kannada sentences spanning literature, history, science, daily conversation, and news. Used to build vocabulary and train the n-gram language model.
- **`kannada_vocab.json`**: Pre-indexed dictionary of clean Kannada words mapped to their occurrence counts.
- **`test_synthetic.json`**: Evaluation test set of sentences containing controlled synthetic errors generated on held-out sentences, annotated with gold reference words and error types.
- **`test_real_world.json`**: Hand-curated authentic human spelling errors collected from learners and daily usage (e.g. `ಸಾಲೆಗೆ` $\rightarrow$ `ಶಾಲೆಗೆ`, `ಬಾರತ` $\rightarrow$ `ಭಾರತ`, `ಜಿವನದಿ` $\rightarrow$ `ಜೀವನದಿ`, `ಸುಕ` $\rightarrow$ `ಸುಖ`).
- **`test_clean.json`**: Clean reference sentences containing zero errors, used to measure False Correction Rate (ensuring the system does not modify already-correct words).

---

### 7. Test Suite (`server/tests/`)

#### `server/tests/test_nlp_pipeline.py`
- **Job**: Automated unit and integration test suite (using Python's built-in `unittest`).
- **Test Coverage**:
  - `test_normalization`: Validates NFC normalization and ZWNJ removal.
  - `test_akshara_tokenization`: Verifies multi-consonant conjunct parsing (e.g. `ಪುಸ್ತಕ`, `ಸ್ವತಂತ್ರ`) and confusion pairs.
  - `test_distance_metrics`: Tests Levenshtein, Damerau, and phonetic discount calculation.
  - `test_tokenizer_and_reconstruction`: Tests token offset tracking and exact sentence reconstruction.
  - `test_cer_wer`: Verifies mathematical correctness of CER and WER metrics.
  - `test_spell_pipeline`: Integration test checking end-to-end correction (`ಅವನು ಸಾಲೆಗೆ ಹೊಗುತ್ತಾನೆ.` $\rightarrow$ `ಅವನು ಶಾಲೆಗೆ ಹೋಗುತ್ತಾನೆ.`).
  - `test_compare_models`: Validates simultaneous 4-model comparison output.

---

## 🔄 Data Flow Summary

```text
HTTP Request (e.g. POST /api/spell/check)
  │
  ▼
[routes/spell_routes.py]           Validates URL & HTTP verb
  │
  ▼
[controllers/spell_controller.py]   Validates JSON schema with Pydantic
  │
  ▼
[services/spell_service.py]         Orchestrates the pipeline
  ├── [normalizer.py]               1. Unicode NFC & ZWNJ cleanup
  ├── [tokenizer.py]                2. Extract tokens & character offsets
  ├── [lexicon.py (BK-Tree)]        3. Check word existence & retrieve candidates (dist <= 2)
  ├── [distance.py & akshara.py]    4. Calculate phonetically-discounted edit distance
  ├── [language_model.py]           5. Compute context transition probability
  ├── [rankers.py]                  6. Score & rank candidates using chosen model
  └── [tokenizer.py]                7. Reconstruct sentence with chosen replacement
  │
  ▼
JSON Response                       Returns corrected sentence, error tokens & candidates
```
