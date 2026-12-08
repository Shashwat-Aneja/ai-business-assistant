# AI Business Assistant (CLI)

A lightweight command-line chatbot that assists with business-related queries using rule-based logic. It answers finance concepts, KPI formulas, business terms, and basic growth strategy questions.

---

## 💬 Example Conversations

```
> What is profit margin?
Profit margin = (Profit / Revenue) × 100

> How do I increase revenue?
Improve sales strategy, reduce expenses, optimize pricing, or increase product value.
```

---

## 🚀 Usage

### 1. Clone repo
```bash
git clone https://github.com/Shashwat-Aneja/ai-business-assistant
cd ai-business-assistant
```

### 2. Run directly
```bash
python assistant.py
```

---

### Run tests

The regression tests use Python's standard `unittest` framework and require no extra test dependency:

```bash
python -m unittest discover -s tests -v
```

## 🧠 Supported Questions

| Supported query | Response |
|-----------------|----------|
| `profit` | Profit formula |
| `revenue` | Revenue formula |
| `profit margin` | Profit-margin formula |
| `roi` | Return-on-investment formula |
| `kpi` | KPI definition and examples |
| `increase revenue` | Revenue-growth suggestions |
| `reduce expenses` | Cost-reduction suggestions |
| `business growth` | Growth-strategy suggestions |
| `automation` | Automation overview |

---

## 📌 Project Structure

```
ai-business-assistant/
│
├── assistant.py
├── README.md
└── tests/
    └── test_assistant.py
```

---

## 🛠 Future Enhancements
- Integrate OpenAI API for advanced responses
- Connect KPIs from actual business data
- Use voice input
- Deploy as API with FastAPI

---

Developed by **Shashwat Aneja**


### Additional finance topics

The assistant also answers common operating-finance questions:

- **Cash flow:** net cash flow is cash inflows minus cash outflows. Consider timing, not only the total.
- **Gross margin:** `((Revenue - Cost of Goods Sold) / Revenue) × 100`. Revenue must be non-zero when calculating the ratio.

Try asking `How should I track cash flow?` or `Explain gross margin` in the CLI.


### Working capital

Ask about **working capital** to get the basic formula: current assets minus current liabilities. The guidance also reminds users to consider short-term obligations and operating cash needs when interpreting the result.


Pass a quoted query to answer once without prompting: `python assistant.py "cash flow" --json`. Without a query, the interactive loop remains available.

`--topics` lists the supported rule-based topics, and `--topics --json` exposes the same sorted inventory for integrations. No financial guidance has been added by these CLI modes.

Use `--queries-file queries.txt` for ordered JSONL answers from UTF-8 (optional BOM) nonblank lines. The complete file is validated before answers: max 1 MiB, 1–1000 queries, max 16384 characters per query. No external model/API is called.

`--all-matches` answers distinct topics in query order for a one-shot query or batch file. Longer overlapping matches take precedence; repeated topics are deduplicated. JSON adds structured `matches`; default single-topic behavior is unchanged.

`--suggestions` adds up to three similar supported topics only for unmatched one-shot or batch queries. It keeps the fallback answer and never treats a fuzzy suggestion as an exact match.

Batch query input must be a regular file, checked on the opened descriptor before reading. Nonblocking opens where supported reject FIFOs without waiting for a writer, including path-replacement races. Symlinks to regular files remain supported; existing byte/query bounds still apply.

`--search-topics margin --json` discovers supported topic names without generating answers. Every normalized search word must appear in the normalized topic name; results use the existing sorted topic order and Unicode normalization. Empty searches and incompatible answer-mode flags are usage errors. Search input is limited to 16384 characters.

The 16384-character query budget now applies before normalization/matching in library, one-shot and interactive modes as well as batch files. One-shot over-budget input is a controlled usage error; interactive input reports the error and continues. This bounds query processing, not the initial allocation performed by a caller or terminal input routine.

`--exact-topic` (or `query_record(..., exact_topic=True)`) requires the complete normalized topic name for one-shot or bounded batch queries. Case, Unicode normalization and punctuation still normalize; surrounding question words no longer trigger phrase matches. Unknown names return the existing unsupported-topic response. This mode cannot combine with suggestions or all-match lookup.

`--fail-unmatched` adds `matched` to JSON answer records and returns exit status 1 if any query lacks a supported topic. Batches still emit every row; exact-topic mode uses whole-topic matching. Default responses/output shapes stay unchanged. Python callers can request `include_match_status=True` from `query_record`.

Python `query_record` requires real booleans for `all_matches` and `suggestions`. Truthy strings such as `"false"` no longer silently enable extra matching or suggestion work; invalid modes fail before processing the query. Valid CLI/default response behavior is preserved.

`--suggestion-limit N` with `--suggestions` (or `query_record(..., suggestion_limit=N)`) limits fuzzy topic suggestions to 1..10 names. The default remains three; one-shot and batch modes use the same limit.

--suggestion-cutoff P with --suggestions / query_record(..., suggestion_cutoff=P) selects a finite fuzzy similarity threshold in [0,1]. The default remains 0.65; exact topic matches are unchanged. Single and batch queries share the threshold and existing suggestion limit. Similarity is a string-matching score, not a probability.
