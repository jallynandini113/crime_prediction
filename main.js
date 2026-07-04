/* ══════════════════════════════════════════════════════
   CrimeSight — Main JS
   Handles: prediction, charts, hotspot table
   ══════════════════════════════════════════════════════ */

// ── Chart.js global defaults ────────────────────────────────
Chart.defaults.color          = "#64748b";
Chart.defaults.borderColor    = "#1e2230";
Chart.defaults.font.family    = "'JetBrains Mono', monospace";
Chart.defaults.font.size      = 11;
Chart.defaults.plugins.legend.display = false;

const ACCENT  = "#ff4655";
const ACCENT2 = "#00d4ff";
const MUTED   = "#1e2230";

// ── Prediction ───────────────────────────────────────────────
async function predict() {
  const btn = document.querySelector(".btn-predict");
  btn.textContent = "Running…";
  btn.disabled = true;

  const body = new FormData();
  body.append("hour",      document.getElementById("hour").value);
  body.append("day",       document.getElementById("day").value);
  body.append("month",     document.getElementById("month").value);
  body.append("latitude",  document.getElementById("latitude").value);
  body.append("longitude", document.getElementById("longitude").value);
  body.append("district",  document.getElementById("district").value);

  try {
    const res  = await fetch("/predict", { method: "POST", body });
    const data = await res.json();

    if (!data.success) throw new Error(data.error);

    // Show result box
    const box = document.getElementById("result-box");
    box.style.display = "block";

    document.getElementById("result-crime").textContent = data.prediction;

    const badge = document.getElementById("risk-badge");
    badge.textContent = data.risk_level + " RISK";
    badge.className   = "risk-badge risk-" + data.risk_level;

    // Probability bars
    const probContainer = document.getElementById("prob-bars");
    probContainer.innerHTML = "";
    const sorted = Object.entries(data.probabilities).sort((a,b) => b[1] - a[1]);
    for (const [crime, pct] of sorted) {
      probContainer.innerHTML += `
        <div class="prob-row">
          <span class="prob-name">${crime}</span>
          <div class="prob-bar-wrap">
            <div class="prob-bar-fill" style="width: ${pct}%"></div>
          </div>
          <span class="prob-pct">${pct}%</span>
        </div>`;
    }
    box.scrollIntoView({ behavior: "smooth", block: "nearest" });

  } catch (err) {
    alert("Prediction failed: " + err.message);
  } finally {
    btn.innerHTML = "<span>Run Prediction</span> →";
    btn.disabled  = false;
  }
}

// ── Load Charts ─────────────────────────────────────────────
async function loadCharts() {
  const res  = await fetch("/chart-data");
  const data = await res.json();

  // 1. Crime Type — Doughnut
  new Chart(document.getElementById("crimeTypeChart"), {
    type: "doughnut",
    data: {
      labels:   Object.keys(data.crime_counts),
      datasets: [{
        data: Object.values(data.crime_counts),
        backgroundColor: ["#ff4655","#00d4ff","#f59e0b","#22c55e","#a855f7"],
        borderWidth: 2,
        borderColor: "#111318",
      }]
    },
    options: {
      plugins: { legend: { display: true, position: "right", labels: { boxWidth: 10 } } },
      cutout: "60%",
    }
  });

  // 2. Hourly — Line
  new Chart(document.getElementById("hourlyChart"), {
    type: "line",
    data: {
      labels:   data.hourly.hours,
      datasets: [{
        data:        data.hourly.counts,
        borderColor: ACCENT2,
        backgroundColor: "rgba(0,212,255,0.08)",
        tension: 0.4,
        fill: true,
        pointRadius: 3,
        pointBackgroundColor: ACCENT2,
      }]
    },
    options: {
      scales: {
        x: { grid: { color: MUTED }, title: { display: true, text: "Hour" } },
        y: { grid: { color: MUTED }, beginAtZero: true },
      }
    }
  });

  // 3. Daily — Bar
  new Chart(document.getElementById("dailyChart"), {
    type: "bar",
    data: {
      labels:   data.daily.days,
      datasets: [{
        data:            data.daily.counts,
        backgroundColor: ACCENT,
        borderRadius:    6,
        hoverBackgroundColor: "#e03040",
      }]
    },
    options: {
      scales: {
        x: { grid: { display: false } },
        y: { grid: { color: MUTED }, beginAtZero: true },
      }
    }
  });

  // 4. Arrest Rate — Horizontal Bar
  new Chart(document.getElementById("arrestChart"), {
    type: "bar",
    data: {
      labels:   Object.keys(data.arrest_rate),
      datasets: [{
        data:            Object.values(data.arrest_rate),
        backgroundColor: "#a855f7",
        borderRadius:    6,
        hoverBackgroundColor: "#9333ea",
      }]
    },
    options: {
      indexAxis: "y",
      scales: {
        x: { grid: { color: MUTED }, max: 100, title: { display: true, text: "%" } },
        y: { grid: { display: false } },
      }
    }
  });
}

// ── Load Hotspot Table ───────────────────────────────────────
async function loadHotspots() {
  const res    = await fetch("/hotspots");
  const data   = await res.json();
  const tbody  = document.getElementById("hotspot-body");
  tbody.innerHTML = "";

  data.forEach((row, idx) => {
    const level = row.count >= 5 ? "HIGH" : row.count >= 3 ? "MEDIUM" : "LOW";
    tbody.innerHTML += `
      <tr>
        <td>${idx + 1}</td>
        <td>${row.latitude.toFixed(4)}</td>
        <td>${row.longitude.toFixed(4)}</td>
        <td>${row.count}</td>
        <td><span class="risk-dot dot-${level}"></span>${level}</td>
      </tr>`;
  });
}

// ── Sidebar active link on scroll ───────────────────────────
function updateNav() {
  const sections = ["dashboard","predict","charts","hotspots"];
  let active = "dashboard";
  for (const id of sections) {
    const el = document.getElementById(id);
    if (el && el.getBoundingClientRect().top <= 120) active = id;
  }
  document.querySelectorAll(".nav-link").forEach(link => {
    link.classList.toggle("active", link.getAttribute("href") === "#" + active);
  });
}

// ── Init ─────────────────────────────────────────────────────
document.addEventListener("DOMContentLoaded", () => {
  loadCharts();
  loadHotspots();
  window.addEventListener("scroll", updateNav);
});
