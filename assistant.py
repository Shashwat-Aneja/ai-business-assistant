import re
import math
import argparse
import json
import unicodedata
import difflib
from pathlib import Path
import os
import stat


MAX_QUERY_CHARACTERS = 16384

RESPONSES = {
    "profit": "Profit = Revenue - Expenses",
    "revenue": "Revenue = Units Sold × Selling Price",
    "profit margin": "Profit Margin = (Profit / Revenue) × 100",
    "roi": "ROI = (Net Profit / Cost of Investment) × 100",
    "kpi": "KPI stands for Key Performance Indicator. Examples: revenue growth, profit margin, churn rate.",
    "increase revenue": "Improve marketing, optimize pricing, expand reach, or introduce new products.",
    "reduce expenses": "Negotiate vendor costs, optimize resources, use automation tools.",
    "business growth": "Focus on customer retention, efficiency, product innovation, and analytics.",
    "automation": "Automation improves efficiency by reducing manual work using software and AI systems.",
    "break-even point": "Break-even point = Fixed Costs / (Selling Price per Unit - Variable Cost per Unit).",
    "cash flow": "Net Cash Flow = Cash Inflows - Cash Outflows. Track timing as well as totals to anticipate shortfalls.",
    "gross margin": "Gross Margin = ((Revenue - Cost of Goods Sold) / Revenue) × 100. Revenue must be non-zero.",
    "working capital": "Working Capital = Current Assets - Current Liabilities. Positive working capital generally supports short-term obligations; compare it with operating cash needs.",
    "current ratio": "Current Ratio = Current Assets / Current Liabilities. A ratio above 1 generally means current assets exceed current liabilities; interpret it alongside cash-flow timing and industry norms.",
    "quick ratio": "Quick Ratio = (Cash + Marketable Securities + Accounts Receivable) / Current Liabilities. It excludes inventory and other less-liquid current assets.",
    "debt-to-equity ratio": "Debt-to-Equity Ratio = Total Debt / Shareholders' Equity. Interpret the result against the company's industry and financing model.",
    "operating margin": "Operating Margin = (Operating Income / Revenue) × 100. Revenue must be non-zero.",
}


def available_topics():
    return sorted(RESPONSES)


def normalize_topic(text):
    if not isinstance(text, str):
        raise ValueError("Business queries must be text.")
    if len(text) > MAX_QUERY_CHARACTERS:
        raise ValueError("Business queries must contain at most 16384 characters.")
    return " ".join(re.sub(r"[\W_]+", " ", unicodedata.normalize("NFKC", text).casefold()).split())


def respond(query):
    query = normalize_topic(query)


    # Match the most specific topic first and avoid partial-word matches.
    for key in sorted(RESPONSES, key=len, reverse=True):
        normalized_key = normalize_topic(key)
        if re.search(rf"\b{re.escape(normalized_key)}\b", query):
            return RESPONSES[key]

    return "I’m not trained for that yet. Try asking about profit, ROI, KPI, revenue, break-even point, cash flow, liquidity ratios, or operating margin."


def matching_topics(query):
    normalized = normalize_topic(query)
    candidates = []
    for key in RESPONSES:
        for match in re.finditer(rf"\b{re.escape(normalize_topic(key))}\b", normalized):
            candidates.append((match.start(), match.end(), key))
    accepted = []
    occupied = bytearray(len(normalized))
    for start, end, key in sorted(candidates, key=lambda item: (-(item[1] - item[0]), item[0], item[2])):
        if not any(occupied[start:end]):
            occupied[start:end] = b"\x01" * (end - start)
            accepted.append((start, end, key))
    return list(dict.fromkeys(key for _, _, key in sorted(accepted)))


def query_record(query, all_matches=False, suggestions=False, exact_topic=False, include_match_status=False, suggestion_limit=3, suggestion_cutoff=0.65):
    if isinstance(suggestion_cutoff, bool) or not isinstance(suggestion_cutoff, (int, float)) or not 0 <= suggestion_cutoff <= 1:
        raise ValueError("suggestion_cutoff must be a finite number from 0 to 1.")
    if isinstance(suggestion_limit, bool) or not isinstance(suggestion_limit, int) or not 1 <= suggestion_limit <= 10:
        raise ValueError("suggestion_limit must be an integer from 1 to 10.")
    for name, value in (("all_matches", all_matches), ("suggestions", suggestions)):
        if not isinstance(value, bool):
            raise ValueError(f"{name} must be a boolean.")
    if not isinstance(include_match_status, bool):
        raise ValueError("include_match_status must be a boolean.")
    if not isinstance(exact_topic, bool) or (exact_topic and (all_matches or suggestions)):
        raise ValueError("exact_topic requires a boolean and cannot combine with matches or suggestions.")
    normalized = normalize_topic(query) if exact_topic else None
    answer = next((answer for key, answer in RESPONSES.items() if normalize_topic(key) == normalized), respond("")) if exact_topic else respond(query)
    record = {"query": query, "answer": answer}
    topics = matching_topics(query) if all_matches or suggestions or include_match_status else []
    if all_matches:
        record["matches"] = [{"topic": key, "answer": RESPONSES[key]} for key in topics]
        if record["matches"]:
            record["answer"] = "\n".join(item["answer"] for item in record["matches"])
    if suggestions and not topics:
        names = {normalize_topic(key): key for key in RESPONSES}
        close = difflib.get_close_matches(normalize_topic(query), list(names), n=suggestion_limit, cutoff=suggestion_cutoff)
        record["suggestions"] = [names[key] for key in close]
    if include_match_status:
        record["matched"] = any(normalize_topic(key) == normalized for key in RESPONSES) if exact_topic else bool(topics)
    return record


def read_queries(path):
    # Read a bounded amount even if the file grows after opening.
    descriptor = os.open(path, os.O_RDONLY | getattr(os, "O_NONBLOCK", 0))
    try:
        if not stat.S_ISREG(os.fstat(descriptor).st_mode):
            raise ValueError("Query input must be a regular file")
        with os.fdopen(descriptor, "rb") as handle:
            descriptor = None
            raw = handle.read(1024 * 1024 + 1)
    finally:
        if descriptor is not None:
            os.close(descriptor)
    if len(raw) > 1024 * 1024:
        raise ValueError("Query file exceeds the 1 MiB budget")
    queries = [line.strip() for line in raw.decode("utf-8-sig").splitlines() if line.strip()]
    if not queries or len(queries) > 1000 or any(len(q) > 16384 for q in queries):
        raise ValueError("Provide 1–1000 nonblank queries of at most 16384 characters")
    return queries


def main(argv=()):
    parser = argparse.ArgumentParser(description="Look up rule-based business guidance")
    parser.add_argument("query", nargs="?", help="Answer one query without entering the interactive loop")
    parser.add_argument("--json", action="store_true", help="Emit a machine-readable single-query answer")
    parser.add_argument("--topics", action="store_true", help="List supported topics without answering a query")
    parser.add_argument("--queries-file", help="Read bounded UTF-8 queries; emit one JSON object per nonblank line")
    parser.add_argument("--all-matches", action="store_true", help="Return distinct nonoverlapping business topics in query order")
    parser.add_argument("--suggestions", action="store_true", help="Suggest up to three topics for unmatched queries")
    parser.add_argument("--search-topics", help="List topic names containing every normalized search word")
    parser.add_argument("--exact-topic", action="store_true", help="Require a whole normalized topic name instead of matching phrases within a question")
    parser.add_argument("--fail-unmatched", action="store_true", help="Report match status and return failure if any one-shot/batch query has no supported topic")
    parser.add_argument("--suggestion-limit", type=int, help="Limit fuzzy suggestions to 1..10 topic names; requires --suggestions")
    parser.add_argument("--suggestion-cutoff", type=float, help="Fuzzy similarity threshold from 0 to 1; requires --suggestions")
    args = parser.parse_args(argv)
    if args.suggestion_cutoff is not None and (not args.suggestions or not math.isfinite(args.suggestion_cutoff) or not 0 <= args.suggestion_cutoff <= 1):
        parser.error("--suggestion-cutoff requires --suggestions and a finite value from 0 to 1")
    if args.suggestion_limit is not None and (not args.suggestions or not 1 <= args.suggestion_limit <= 10):
        parser.error("--suggestion-limit requires --suggestions and a value from 1 to 10")
    if args.fail_unmatched and (args.search_topics is not None or args.topics or (args.query is None and args.queries_file is None)):
        parser.error("--fail-unmatched requires a query or query file")
    if args.exact_topic and (args.search_topics is not None or args.topics or args.all_matches or args.suggestions or (args.query is None and args.queries_file is None)):
        parser.error("--exact-topic requires a query/query file and cannot combine with topic search, listing, matches or suggestions")
    if args.search_topics is not None:
        if args.query is not None or args.topics or args.queries_file is not None or args.all_matches or args.suggestions:
            parser.error("--search-topics cannot be combined with answer modes or --topics")
        if len(args.search_topics) > 16384:
            parser.error("Topic search must contain at most 16384 characters")
        terms = normalize_topic(args.search_topics).split()
        if not terms:
            parser.error("Topic search must contain searchable words")
        matches = [topic for topic in available_topics() if all(term in normalize_topic(topic) for term in terms)]
        print(json.dumps(matches, ensure_ascii=False) if args.json else "\n".join(matches))
        return 0
    if args.suggestions and (args.topics or (args.query is None and args.queries_file is None)):
        parser.error("--suggestions requires a query or query file")
    if args.all_matches and (args.topics or (args.query is None and args.queries_file is None)):
        parser.error("--all-matches requires a query or query file")
    if args.queries_file is not None:
        if args.query is not None or args.topics:
            parser.error("--queries-file cannot be combined with a query or --topics")
        try:
            queries = read_queries(args.queries_file)
        except (OSError, UnicodeError, ValueError) as exc:
            parser.error(str(exc))
        unmatched = False
        for query in queries:
            record = query_record(query, args.all_matches, args.suggestions, args.exact_topic, include_match_status=args.fail_unmatched, **({"suggestion_cutoff": args.suggestion_cutoff} if args.suggestion_cutoff is not None else {}), **({"suggestion_limit": args.suggestion_limit} if args.suggestion_limit is not None else {}))
            unmatched |= record.get("matched") is False
            print(json.dumps(record, ensure_ascii=False))
        return 1 if unmatched else 0
    if args.topics:
        if args.query is not None:
            parser.error("--topics cannot be combined with a query")
        print(json.dumps(available_topics()) if args.json else "\n".join(available_topics()))
        return 0
    if args.query is not None:
        try:
            record = query_record(args.query, args.all_matches, args.suggestions, args.exact_topic, include_match_status=args.fail_unmatched, **({"suggestion_cutoff": args.suggestion_cutoff} if args.suggestion_cutoff is not None else {}), **({"suggestion_limit": args.suggestion_limit} if args.suggestion_limit is not None else {}))
        except ValueError as exc:
            parser.error(str(exc))
        print(json.dumps(record, ensure_ascii=False) if args.json else record["answer"] + ("\nSuggested topics: " + ", ".join(record["suggestions"]) if record.get("suggestions") else ""))
        return 1 if record.get("matched") is False else 0
    if args.json:
        parser.error("--json requires a query")
    print("\n=== AI Business Assistant ===")
    print("Type 'exit' to quit.\n")

    while True:
        try:
            query = input("> ")
        except (EOFError, KeyboardInterrupt):
            print("\nAssistant: Goodbye!")
            break
        if query.strip().casefold() in ["exit", "quit"]:
            print("Assistant: Goodbye!")
            break
        try:
            print("Assistant:", respond(query))
        except ValueError as exc:
            print("Assistant:", str(exc))


if __name__ == "__main__":
    import sys
    raise SystemExit(main(sys.argv[1:]))

