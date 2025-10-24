# 🔍 Elastic-Lite Search Engine

*A lightweight search engine demo built with Python and JSON, inspired by Google Search.*

---

## 🧠 Overview

**Elastic-Lite** is a small-scale project designed to **understand how modern search engines like Google or Elasticsearch work under the hood** — focusing on indexing, searching, suggestions, and performance metrics.

It uses:

* 🐍 **Python (Flask)** for backend logic and API routes
* 📄 **JSON** as a lightweight sample database
* 🌐 **HTML, CSS, and JavaScript** for an interactive frontend

The project measures and displays:

* Average search time
* Theoretical time complexity
* Server load (CPU, memory)
* Real-time search suggestions (Google-style)

---

## 🎯 Learning Goals

This project was created to:

1. Explore how **inverted indexes** improve search speed.
2. Understand **time complexity and performance trade-offs** in text search.
3. Learn to build a **search API** from scratch using Python.
4. Implement **Google-like search suggestions** and an interactive frontend.
5. Visualize **server metrics and search efficiency** in real time.

---

## 🏗️ Features

✅ Inverted Index based search (fast term lookup)
✅ Search suggestions (auto-complete with close word matches)
✅ Performance metrics — average query time, complexity estimation
✅ Server stats — CPU usage, memory footprint (via `psutil`)
✅ Modern frontend with dropdown suggestions and keyboard navigation

---

## 🧩 Tech Stack

| Layer            | Technology                   |
| ---------------- | ---------------------------- |
| Backend          | Python (Flask)               |
| Data             | JSON file (sample database)  |
| Frontend         | HTML, CSS, JavaScript        |
| Optional Metrics | psutil (for CPU/memory info) |

---

## 📂 Project Structure

```
elastic-lite/
├── app.py                # Flask backend (indexing + API)
├── sample_db.json        # Example dataset
├── requirements.txt      # Dependencies
└── frontend/
    ├── index.html        # Main webpage
    ├── style.css         # Styling
    └── script.js         # Frontend logic
```

---

## 🚀 Getting Started

### 1️⃣ Clone the Repository

```bash
git clone https://github.com/PrakharDoneria/Elastic-Lite-Search
cd elastic-lite-search
```

### 2️⃣ Create and Activate a Virtual Environment

```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate
```

### 3️⃣ Install Dependencies

```bash
pip install -r requirements.txt
```

### 4️⃣ Run the App

```bash
python app.py
```

### 5️⃣ Open in Browser

Navigate to 👉 **[http://localhost:5000](http://localhost:5000)**

You’ll see the search bar, Google-like suggestions, and results with performance metrics.

---

## 🧮 How It Works

1. **Indexing:**

   * On startup, the app loads all documents from `sample_db.json`
   * Builds an **inverted index** mapping words → document IDs

2. **Searching:**

   * Query is tokenized and matched against the index
   * Results are scored by word frequency
   * Complexity `O(q * L + m log m)` is displayed (`q`=query tokens, `L`=avg posting length, `m`=matches)

3. **Suggestions:**

   * Implemented using `difflib.get_close_matches()`
   * Displays top similar words or phrases dynamically as you type

4. **Metrics:**

   * Real-time timing and CPU/memory stats shown in search results
   * Useful for understanding performance under different query sizes

---

## 📊 Example Output

```
Query: python guide  
Avg Time: 1.25 ms  
Theoretical: O(q * L + m log m)  
Matched Docs: 3  
CPU: 2% | RSS: 41 MB
```

---

## 🧱 Future Improvements

* Implement TF-IDF or BM25 ranking
* Add stemming and stop-word filtering
* Use a trie or BK-tree for faster suggestion matching
* Visualize metrics with charts (Chart.js / Recharts)
* Store larger datasets or integrate SQLite / ElasticSearch backend

---

## 🧑‍💻 Author

**Prakhar Doneria**
📘 Built as a learning project to understand the foundations of information retrieval and search engine design.