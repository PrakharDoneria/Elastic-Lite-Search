from flask import Flask, request, jsonify, send_from_directory
import json
import os
import re
import time
from collections import defaultdict, Counter
import difflib

# Optional psutil for server load / process info
try:
    import psutil
except Exception:
    psutil = None

APP_DIR = os.path.dirname(__file__)
DB_PATH = os.path.join(APP_DIR, "sample_db.json")

app = Flask(__name__, static_folder="frontend", static_url_path="/")

# ---- Utilities ----
_word_re = re.compile(r"\w+")

def tokenize(text):
    return [t.lower() for t in _word_re.findall(text)]

# ---- Load DB and build inverted index ----
with open(DB_PATH, "r", encoding="utf-8") as f:
    documents = json.load(f)  # list of dicts with id/title/body

# Add a map id -> document
doc_map = {doc["id"]: doc for doc in documents}

# Build inverted index: token -> {doc_id: frequency}
inverted_index = defaultdict(lambda: defaultdict(int))
vocab = set()

for doc in documents:
    text = (doc.get("title","") + " " + doc.get("body",""))
    tokens = tokenize(text)
    counts = Counter(tokens)
    for token, cnt in counts.items():
        inverted_index[token][doc["id"]] = cnt
        vocab.add(token)

# For suggestions we use the sorted vocabulary list
vocab_list = sorted(vocab)

# ---- Search implementation ----
def search_query(query, top_k=10):
    """
    Basic boolean/inverted-index search:
      - tokenize the query
      - for each token, fetch posting list (doc_id -> freq)
      - score = sum of token frequencies (TF simple)
      - return ranked results
    """
    tokens = tokenize(query)
    if not tokens:
        return [], 0, 0  # no tokens

    # Theoretical time complexity reasoning (returned as string)
    # For a query with q tokens, and average posting list length L:
    # time ~ O(q * L + m log m) where m is number of matched documents (to sort).
    q = len(tokens)

    # Score documents
    scores = defaultdict(int)
    posting_lengths = []
    for t in tokens:
        posting = inverted_index.get(t, {})
        posting_lengths.append(len(posting))
        for doc_id, freq in posting.items():
            scores[doc_id] += freq

    matched_docs = list(scores.items())  # (doc_id, score)
    m = len(matched_docs)

    # Sort results by score desc then doc id
    matched_docs.sort(key=lambda x: (-x[1], x[0]))
    results = []
    for doc_id, score in matched_docs[:top_k]:
        doc = doc_map.get(doc_id, {})
        results.append({
            "id": doc_id,
            "title": doc.get("title",""),
            "snippet": doc.get("body","")[:200],
            "score": score
        })

    # Estimated theoretical complexity description
    avg_posting_len = sum(posting_lengths)/len(posting_lengths) if posting_lengths else 0
    complexity = {
        "query_tokens": q,
        "avg_posting_length": avg_posting_len,
        "theoretical_time": f"O(q * L + m log m) where q={q}, L≈{avg_posting_len:.2f}, m={m}"
    }

    return results, complexity, m

# ---- Suggestion implementation ----
def suggest(query, n=5):
    """
    Use difflib.get_close_matches against the vocabulary (fast and dependency-free).
    For multi-word queries suggestion tries to suggest on last token.
    """
    tokens = tokenize(query)
    if not tokens:
        return []
    last = tokens[-1]
    # get close matches for the last token
    matches = difflib.get_close_matches(last, vocab_list, n=n, cutoff=0.6)
    # if query had multiple tokens, propose full suggestions combining prefix + match
    if len(tokens) > 1:
        prefix = " ".join(tokens[:-1])
        return [prefix + " " + m for m in matches]
    else:
        return matches

# ---- Metrics helpers ----
def get_server_stats():
    stats = {}
    # Process CPU and memory
    if psutil:
        p = psutil.Process()
        stats["cpu_percent"] = psutil.cpu_percent(interval=0.1)
        stats["process_cpu_percent"] = p.cpu_percent(interval=0)
        mem = p.memory_info()
        stats["memory_rss_bytes"] = mem.rss
        stats["memory_vms_bytes"] = mem.vms
    else:
        stats["note"] = "psutil not installed; install psutil to get CPU/memory stats"
    return stats

# ---- API endpoints ----
@app.route("/search", methods=["GET"])
def api_search():
    q = request.args.get("q", "")
    top_k = int(request.args.get("k", 10))
    runs = int(request.args.get("runs", 1))  # number of repetitions to compute average

    timings = []
    results = None
    complexity = None
    matched_count = 0
    for _ in range(runs):
        t0 = time.perf_counter()
        r, cplx, m = search_query(q, top_k=top_k)
        t1 = time.perf_counter()
        timings.append((t1 - t0) * 1000.0)  # ms
        results = r
        complexity = cplx
        matched_count = m

    avg_ms = sum(timings)/len(timings) if timings else 0.0

    response = {
        "query": q,
        "results": results,
        "metrics": {
            "measured_times_ms": timings,
            "avg_time_ms": avg_ms,
            "matched_documents": matched_count,
            "theoretical_complexity": complexity["theoretical_time"],
            "query_tokens": complexity["query_tokens"],
            "avg_posting_length": complexity["avg_posting_length"]
        },
        "server": get_server_stats()
    }
    return jsonify(response)

@app.route("/suggest", methods=["GET"])
def api_suggest():
    q = request.args.get("q", "")
    n = int(request.args.get("n", 5))
    suggestions = suggest(q, n=n)
    return jsonify({"query": q, "suggestions": suggestions})

# Serve frontend
@app.route("/")
def index():
    return send_from_directory(app.static_folder, "index.html")

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
