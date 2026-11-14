# Context-Aware Kannada Spelling Correction Using Natural Language Processing

## 1. Project Overview

Kannada is a major Dravidian language with rich word formation and
grammatical structures. Words can change their forms depending on tense,
person, number, gender and grammatical role. Although basic
spell-checking tools can identify words that are not present in a
dictionary, they may struggle when a word is valid on its own but does
not fit the sentence in which it is used.

This project proposes a **Kannada spelling correction system that uses
both word-level spelling information and sentence context**. Rather than
selecting a correction only because it looks similar to the misspelled
word, the system generates possible corrections and uses the surrounding
words to help rank them.

The project is intended as an applied NLP research assignment. Its
central experiment is to compare a traditional dictionary-based spell
checker with a context-aware correction approach and measure whether
sentence context improves correction quality.

## 2. Problem Statement

Traditional spell checkers commonly rely on a dictionary:

1.  Split a sentence into words.
2.  Check whether each word appears in a vocabulary.
3.  Flag words that are not found.
4.  Suggest similar words based on spelling distance.

This approach is useful for **non-word errors**---misspellings that do
not form a recognised word. However, it has two important limitations:

-   A valid Kannada word may be used in an unsuitable context. A
    dictionary will usually accept it because the word exists.
-   Several words may be similarly spelled, so choosing the closest
    spelling does not always produce the intended correction.

The project will investigate whether contextual information can help
choose a more appropriate correction.

## 3. Project Objectives

-   Build a basic Kannada spell checker using a vocabulary and
    character-level similarity.
-   Generate a list of possible corrections for a suspected spelling
    error.
-   Explore a contextual language-model approach for ranking candidate
    corrections.
-   Compare traditional and context-aware approaches on the same test
    data.
-   Evaluate correction quality using suitable quantitative metrics.
-   Demonstrate the system with a simple text input and corrected
    output.

## 4. Scope and Important Distinction

The project focuses on spelling correction, not full grammar correction.

There are two useful error categories:

### 4.1 Non-word errors

The misspelled form is not present in the vocabulary.

Illustrative example:

-   Incorrect: `ಹೊಗುತ್ತೇನೆ`
-   Intended: `ಹೋಗುತ್ತೇನೆ`

A vocabulary lookup can flag the suspicious form. Character similarity
can help generate the intended form as a candidate.

### 4.2 Real-word or context-sensitive errors

The word is valid, but it may be unsuitable in the sentence.

Illustrative example:

-   `ಅವನು ಶಾಲೆಗೆ ಹೋಗುತ್ತಾಳೆ.`
-   Intended: `ಅವನು ಶಾಲೆಗೆ ಹೋಗುತ್ತಾನೆ.`

Both verb forms are valid Kannada words, but the subject and verb do not
agree in this example. A dictionary alone cannot detect this. Contextual
or grammatical information is needed.

**Research focus:** The system should first handle non-word errors
reliably. Context-sensitive real-word correction can be explored as an
additional experiment, because it is harder and requires carefully
labelled examples. Not every unusual sentence is necessarily a spelling
error.

## 5. Proposed System Workflow

``` text
             Kannada sentence
                    |
                    v
          Text normalisation
                    |
                    v
             Tokenisation
                    |
                    v
       Vocabulary-based detection
                    |
          +---------+---------+
          |                   |
          v                   v
     Word is known       Word is unknown
          |                   |
          |                   v
          |           Candidate generation
          |           (edit distance, etc.)
          |                   |
          +---------+---------+
                    |
                    v
       Candidate ranking and selection
          (frequency / context model)
                    |
                    v
          Corrected Kannada text
                    |
                    v
          Evaluation and display
```

### Stage 1: Kannada text input and preprocessing

The system accepts a Kannada sentence or paragraph.

Preprocessing may include:

-   Unicode normalisation.
-   Handling punctuation and whitespace.
-   Tokenising the text into words.
-   Preserving the original sentence so that corrections can be mapped
    back to their positions.

Kannada is written using Unicode, so normalisation is important. The
implementation should avoid treating visually similar but differently
encoded text as unrelated strings.

### Stage 2: Error detection

Each token is checked against a Kannada vocabulary or lexicon.

-   If a token is found, it is treated as a recognised word for the
    initial baseline.
-   If it is not found, it is marked as a possible spelling error.
-   Known inflected forms should be included where possible, or handled
    through morphological analysis.

A word missing from the vocabulary is not automatically wrong. Names,
new words, dialect forms and spelling variants may also be absent. The
system should therefore treat dictionary lookup as a signal, not as
unquestionable proof of an error.

### Stage 3: Candidate generation

For a suspected error, the system searches for words that are similar in
spelling.

A practical starting method is **Levenshtein distance**, which counts
the minimum number of character insertions, deletions and substitutions
needed to transform one string into another.

For example, the system may compare a suspected word with vocabulary
entries and retain candidates within a chosen distance threshold.

Candidate generation can later be improved with:

-   Kannada-specific character and akshara handling.
-   Commonly confused character patterns.
-   Word frequency.
-   Morphological information, such as roots and suffixes.

The output of this stage is a shortlist of possible corrections, not a
final answer.

### Stage 4: Candidate ranking using context

This is the main research component.

Suppose the system has generated several possible replacement words.
Instead of selecting only the candidate with the smallest edit distance,
it considers the sentence around the error.

A contextual model can estimate how suitable each candidate is in that
sentence. The system can then rank the candidates using contextual
evidence, spelling similarity and, if available, word frequency.

Possible approaches include:

1.  **Frequency-based ranking:** Prefer candidates that occur more often
    in the Kannada corpus. This is a useful intermediate baseline, but
    it does not fully understand sentence meaning.
2.  **Contextual language model:** Use a suitable pretrained
    Kannada-capable or Indic language model to score candidate words in
    context.
3.  **Combined scoring:** Combine spelling distance, word frequency and
    contextual score. The weights should be selected using validation
    data, not guessed from test results.

A possible scoring formulation is:

``` text
FinalScore(candidate) =
    alpha * ContextScore(candidate, sentence)
  + beta  * FrequencyScore(candidate)
  - gamma * EditDistance(candidate, original_word)
```

Here, `alpha`, `beta` and `gamma` are weights tuned on validation data.
The scores must be normalised or calibrated so that they can be combined
meaningfully.

**Model note:** IndicBERT is one model family worth investigating, but
not every checkpoint supports masked-token prediction. Before choosing a
model, verify its architecture, Kannada coverage, tokenizer and
available prediction objective. If a masked-language-model checkpoint is
used, candidate scoring must account for tokenisation; a Kannada word
may split into multiple subword tokens. If a suitable checkpoint is
unavailable, begin with a character-level or n-gram language model and
report the limitation honestly.

### Stage 5: Correction and output

The system selects the highest-ranked candidate when its confidence is
sufficient.

The output can show:

-   The original sentence.
-   The suspected incorrect word.
-   Suggested replacement candidates.
-   The selected correction.
-   The corrected sentence.

If confidence is low, the system should show alternatives or leave the
word unchanged rather than silently replacing it.

## 6. Dataset Strategy

A reliable dataset is essential. The project needs Kannada sentences
with correct reference text and examples containing spelling errors.

### 6.1 Clean Kannada text

Collect Kannada sentences from suitable public sources, such as openly
licensed text corpora, news datasets or other sources whose terms permit
research use.

The clean text can be used to:

-   Build a vocabulary.
-   Estimate word frequencies.
-   Train or adapt a language model, if the project scope allows.
-   Create controlled spelling-error examples.

Record the source, licence, language variety and any preprocessing
applied.

### 6.2 Create synthetic spelling errors

If a sufficiently large labelled error dataset is not available, create
corrupted versions of clean Kannada sentences.

Possible corruption types:

-   Character insertion.
-   Character deletion.
-   Character substitution.
-   Adjacent-character transposition.
-   Commonly confused Kannada character or vowel-sign patterns.
-   Selected word-form or suffix errors, where linguistically
    appropriate.

Each corrupted sentence should be stored with its original clean
sentence and the position/type of the introduced error.

Example format:

  -----------------------------------------------------------------------
  Corrupted sentence                  Correct sentence
  ----------------------------------- -----------------------------------
  A sentence containing an            The original clean Kannada sentence
  intentionally altered Kannada word  

  -----------------------------------------------------------------------

The examples used in a report should be checked by a fluent Kannada
reader. Random character changes do not always represent realistic human
spelling mistakes.

### 6.3 Real-world errors

Where possible, collect a small set of naturally occurring Kannada
spelling errors and manually correct them with the help of a fluent
Kannada speaker.

This set is valuable for testing whether the system works beyond
artificial errors. Keep it separate from training and model tuning.

### 6.4 Avoid data leakage

Split the clean source sentences into training, validation and test
partitions **before** generating corrupted versions. Otherwise, a
corrupted version of a test sentence could appear in training and make
the results look better than they really are.

Keep the test set untouched until the final evaluation.

## 7. Experiments and Baselines

The project should compare a small number of clearly defined systems.

  -----------------------------------------------------------------------
  Experiment              Method                  Purpose
  ----------------------- ----------------------- -----------------------
  Model 1                 Dictionary lookup +     Traditional baseline
                          edit distance           

  Model 2                 Candidate generation +  Test whether frequency
                          word frequency          improves selection

  Model 3                 Candidate generation +  Test the value of
                          contextual              sentence context
                          language-model scoring  

  Optional                Combined spelling,      Test whether combining
                          frequency and context   signals helps
                          scores                  
  -----------------------------------------------------------------------

Use the same test examples for every experiment. Report results
separately for non-word errors and real-word/context-sensitive errors,
if both are included.

## 8. Evaluation Metrics

Use metrics that reflect the correction task:

-   **Correction accuracy:** Percentage of error cases for which the
    intended correction is selected.
-   **Character Error Rate (CER):** Character-level edit distance
    between the system output and the reference text, divided by the
    number of reference characters.
-   **Word Error Rate (WER):** Word-level edit distance between the
    system output and the reference text, divided by the number of
    reference words.
-   **Precision of corrections:** Of all changes made by the system, how
    many were correct?
-   **False correction rate:** How often does the system alter a word or
    sentence that was already correct?

Also test clean sentences with no errors. A good spell checker should
avoid changing correct text unnecessarily.

## 9. Suggested Technology Stack

  -----------------------------------------------------------------------
  Component                           Suggested tools
  ----------------------------------- -----------------------------------
  Programming language                Python

  Text processing                     Indic NLP Library and Python
                                      Unicode utilities

  Vocabulary and frequency            Custom Kannada lexicon and corpus
                                      counts

  Candidate generation                Levenshtein-distance library or
                                      implementation

  Baseline language modelling         Word or character n-gram model

  Contextual modelling                A verified Kannada-capable
                                      Indic/pretrained language model

  Model integration                   Hugging Face Transformers, if
                                      compatible with the selected
                                      checkpoint

  Evaluation                          Python scripts for CER, WER and
                                      correction metrics

  Optional demonstration              Streamlit or a simple web interface
  -----------------------------------------------------------------------

The first working version does not need a web application. A Python
script or notebook is enough to demonstrate the NLP pipeline.

## 10. Expected Outcome

The expected outcome is a prototype that accepts Kannada text, detects
likely spelling errors, generates possible corrections and ranks them
using spelling and contextual information.

The experiments should show whether adding word frequency or sentence
context improves correction performance over a
dictionary-and-edit-distance baseline. The project should also identify
cases where the system fails, such as unseen words, dialect forms, rare
inflections and ambiguous sentences.

No accuracy improvement should be claimed before the experiments are
run.

## 11. Research Question and Contribution

**Main research question:**

> Does using sentence context improve Kannada spelling correction
> compared with traditional dictionary-based correction?

The applied research contribution is the design and evaluation of a
Kannada spelling-correction pipeline that compares:

-   Dictionary and edit-distance correction.
-   Frequency-based candidate ranking.
-   Context-aware candidate ranking.

The project will investigate the benefits and limitations of contextual
information for Kannada, a language for which NLP resources are less
extensive than those available for English.

This is a focused applied research contribution. It does not claim to
invent a new language model or solve all Kannada grammar and spelling
problems.

## 12. Limitations and Risks

-   A comprehensive, freely usable Kannada spelling-error dataset may be
    difficult to find. Synthetic data may be needed.
-   Synthetic errors may not represent the mistakes people make
    naturally.
-   A general Indic model may not handle every Kannada word form or
    dialect equally well.
-   Dictionary coverage may be incomplete, especially for names, dialect
    words and inflected forms.
-   Contextual models may suggest a fluent but incorrect replacement.
-   Real-word error correction is harder than detecting words that are
    absent from a dictionary and should be treated as an extension
    unless enough labelled examples are available.

These limitations should be measured and discussed rather than hidden.

## 13. Suggested Implementation Milestones

1.  **Literature review:** Study Kannada NLP, spelling correction,
    morphological analysis and contextual language modelling.
2.  **Data preparation:** Identify a clean Kannada corpus, create a
    vocabulary and prepare a small manually checked test set.
3.  **Baseline:** Implement tokenisation, dictionary lookup, candidate
    generation and edit-distance correction.
4.  **Frequency model:** Add word-frequency ranking and evaluate it.
5.  **Contextual model:** Verify a suitable Kannada-capable checkpoint
    and integrate contextual candidate scoring.
6.  **Evaluation:** Compare all systems using the same held-out test
    data and report CER, WER, correction accuracy and false corrections.
7.  **Demonstration and report:** Build a small interface if time
    permits, analyse errors and document findings.

## 14. References and Starting Resources

These are starting points for exploring tools and models. Check each
project's documentation, licence and model-card details before using it.

-   [Indic NLP
    Library](https://github.com/anoopkunchukuttan/indic_nlp_library) ---
    Indic-language text processing utilities.
-   [AI4Bharat](https://github.com/AI4Bharat) --- Indian-language
    datasets, models and research resources.
-   [IndicBERT on Hugging
    Face](https://huggingface.co/ai4bharat/indic-bert) --- A pretrained
    Indic language model; verify the selected checkpoint's task and
    tokenizer compatibility.
-   [Hugging Face Datasets](https://huggingface.co/datasets) --- Search
    for Kannada text datasets and inspect their licences and
    annotations.

------------------------------------------------------------------------

## Short Summary

This project aims to build a Kannada spelling correction system that
goes beyond checking whether a word exists in a dictionary. It first
detects suspicious words and generates possible corrections using
character-level similarity. It then explores whether word frequency and
sentence context can help select the intended correction. By comparing
these methods on carefully prepared Kannada text, the project will
measure whether contextual NLP techniques improve spelling correction
and identify where they still struggle.
