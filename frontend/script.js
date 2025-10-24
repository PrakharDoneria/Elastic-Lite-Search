const qInput = document.getElementById("q");
const suggList = document.getElementById("suggestions");
const resultsDiv = document.getElementById("results");

let suggestions = [];
let activeIndex = -1;
let debounceTimer = null;

qInput.addEventListener("input", () => {
  clearTimeout(debounceTimer);
  debounceTimer = setTimeout(fetchSuggestions, 200);
});

qInput.addEventListener("keydown", (e) => {
  const items = suggList.querySelectorAll("li");
  if (suggList.style.display === "none" || items.length === 0) return;

  if (e.key === "ArrowDown") {
    e.preventDefault();
    activeIndex = (activeIndex + 1) % items.length;
    updateActiveSuggestion(items);
  } else if (e.key === "ArrowUp") {
    e.preventDefault();
    activeIndex = (activeIndex - 1 + items.length) % items.length;
    updateActiveSuggestion(items);
  } else if (e.key === "Enter") {
    e.preventDefault();
    if (activeIndex >= 0 && activeIndex < items.length) {
      qInput.value = items[activeIndex].textContent;
    }
    hideSuggestions();
    doSearch();
  } else if (e.key === "Escape") {
    hideSuggestions();
  }
});

document.addEventListener("click", (e) => {
  if (!e.target.closest(".search-box")) hideSuggestions();
});

function updateActiveSuggestion(items) {
  items.forEach((item, i) => {
    item.classList.toggle("active", i === activeIndex);
  });
}

function fetchSuggestions() {
  const q = qInput.value.trim();
  if (!q) {
    hideSuggestions();
    return;
  }

  fetch(`/suggest?q=${encodeURIComponent(q)}&n=5`)
    .then(res => res.json())
    .then(data => {
      suggestions = data.suggestions || [];
      renderSuggestions();
    })
    .catch(() => hideSuggestions());
}

function renderSuggestions() {
  suggList.innerHTML = "";
  activeIndex = -1;
  if (suggestions.length === 0) {
    hideSuggestions();
    return;
  }

  suggestions.forEach(s => {
    const li = document.createElement("li");
    li.textContent = s;
    li.addEventListener("mousedown", () => {
      qInput.value = s;
      hideSuggestions();
      doSearch();
    });
    suggList.appendChild(li);
  });

  suggList.style.display = "block";
}

function hideSuggestions() {
  suggList.style.display = "none";
  suggestions = [];
  activeIndex = -1;
}

function doSearch() {
  const q = qInput.value.trim();
  if (!q) return;
  hideSuggestions();
  resultsDiv.innerHTML = "<div class='card'>Searching…</div>";

  const url = `/search?q=${encodeURIComponent(q)}&k=10&runs=5`;
  fetch(url)
    .then(r => r.json())
    .then(renderResults)
    .catch(e => {
      resultsDiv.innerHTML = `<div class="card">Error: ${e}</div>`;
    });
}

function formatBytes(n) {
  if (n == null) return "n/a";
  if (n < 1024) return n + " B";
  if (n < 1024 * 1024) return (n / 1024).toFixed(1) + " KB";
  return (n / (1024 * 1024)).toFixed(2) + " MB";
}

function renderResults(data) {
  const r = data;
  let html = `<div class="card"><strong>Query</strong>: ${r.query}<br/>`;

  html += `<div class="metrics">
    <strong>Avg time</strong>: ${r.metrics.avg_time_ms.toFixed(3)} ms (runs: ${r.metrics.measured_times_ms.map(x => x.toFixed(3)).join(", ")})<br/>
    <strong>Theoretical:</strong> ${r.metrics.theoretical_complexity}<br/>
    <strong>Matched documents:</strong> ${r.metrics.matched_documents}<br/>
    <strong>Query tokens:</strong> ${r.metrics.query_tokens}, 
    <strong>avg posting len:</strong> ${r.metrics.avg_posting_length.toFixed(2)}
  </div></div>`;

  html += `<div class="card"><strong>Server</strong>: `;
  if (r.server.note)
    html += r.server.note;
  else
    html += `CPU%: ${r.server.cpu_percent}% | process CPU%: ${r.server.process_cpu_percent}% | RSS: ${formatBytes(r.server.memory_rss_bytes)}`;
  html += `</div>`;

  html += `<div class="card"><strong>Results</strong><br/>`;
  if (r.results.length === 0) {
    html += "<em>No results</em>";
  } else {
    r.results.forEach(res => {
      html += `<div class="result">
        <strong>${res.title}</strong> (score ${res.score})
        <div>${res.snippet}...</div>
      </div>`;
    });
  }
  html += `</div>`;

  resultsDiv.innerHTML = html;
}
