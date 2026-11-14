# Backend Server - Kannada NLP Spelling Correction

FastAPI backend API server powering the Context-Aware Kannada Spelling Correction NLP research system.

## Project Structure

```text
server/
├── main.py                     # FastAPI app with CORS & lifespan initialization
├── requirements.txt            # Python dependencies
├── controllers/
│   ├── spell_controller.py     # Text checking & candidate inspection
│   ├── eval_controller.py      # Benchmark evaluation runner
│   └── dataset_controller.py   # Corpus statistics & error synthesis
├── routes/
│   ├── spell_routes.py         # /api/spell endpoints
│   ├── eval_routes.py          # /api/eval endpoints
│   └── dataset_routes.py       # /api/dataset endpoints
├── services/
│   ├── spell_service.py        # Central NLP service coordinator
│   ├── data_builder.py         # Leak-free dataset & vocabulary builder
│   └── nlp/
│       ├── normalizer.py       # Unicode NFC & zero-width character handling
│       ├── akshara.py          # Kannada syllable & confusion matrix
│       ├── tokenizer.py        # Tokenizer with character span tracking
│       ├── distance.py         # Levenshtein, Damerau, & Weighted Phonetic distance
│       ├── lexicon.py          # BK-Tree metric tree for sub-ms candidate search
│       ├── language_model.py   # Interpolated Trigram & Bigram Kannada LM
│       ├── rankers.py          # Model 1, Model 2, Model 3, Model 4 rankers
│       ├── error_synthesizer.py# Linguistic error injection
│       └── evaluator.py        # CER, WER, Accuracy, Precision, FCR
├── data/
│   ├── kannada_corpus.txt      # Clean Kannada sentence corpus
│   ├── kannada_vocab.json      # Vocabulary frequency index
│   ├── test_synthetic.json     # Held-out synthetic test set
│   ├── test_real_world.json    # Hand-curated authentic Kannada errors
│   └── test_clean.json         # Clean control sentences
└── tests/
    └── test_nlp_pipeline.py    # Unit & integration tests
```

## Running the Server

### 1. Activate Virtual Environment
```powershell
.\venv\Scripts\Activate.ps1
```

### 2. Run Test Suite
```bash
python -m unittest discover -s tests
```

### 3. Start Development Server
```bash
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

- API Base URL: `http://localhost:8000`
- Interactive OpenAPI Swagger Docs: `http://localhost:8000/docs`

## Key API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/spell/check` | Check and correct text using selected model |
| `POST` | `/api/spell/compare` | Run all 4 models simultaneously on a sentence |
| `POST` | `/api/spell/candidates` | Inspect candidates and distances for a single word |
| `GET` | `/api/eval/benchmark` | Run quantitative benchmark on test datasets |
| `GET` | `/api/eval/datasets` | Retrieve test dataset records |
| `GET` | `/api/dataset/stats` | View vocabulary, tokens, and n-gram LM statistics |
| `POST` | `/api/dataset/synthesize` | Inject realistic spelling error into clean sentence |
