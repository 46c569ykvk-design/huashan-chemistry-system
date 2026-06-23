document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll(".js-confirm").forEach((button) => {
    button.addEventListener("click", (event) => {
      if (!window.confirm("确认执行该操作吗？")) {
        event.preventDefault();
      }
    });
  });

  const dashboardCanvas = document.getElementById("dashboardChart");
  if (dashboardCanvas && window.Chart) {
    new Chart(dashboardCanvas, {
      type: "bar",
      data: {
        labels: JSON.parse(dashboardCanvas.dataset.labels || "[]"),
        datasets: [{
          label: "数量",
          data: JSON.parse(dashboardCanvas.dataset.values || "[]"),
          backgroundColor: ["#8B3A3A", "#C19A6B", "#6F7D4E", "#7D6B8A", "#A85D42"]
        }]
      },
      options: { responsive: true, plugins: { legend: { display: false } } }
    });
  }

  const evaluationCanvas = document.getElementById("evaluationChart");
  if (evaluationCanvas && window.Chart) {
    new Chart(evaluationCanvas, {
      type: "radar",
      data: {
        labels: JSON.parse(evaluationCanvas.dataset.labels || "[]"),
        datasets: [{
          label: "平均分",
          data: JSON.parse(evaluationCanvas.dataset.values || "[]"),
          borderColor: "#8B3A3A",
          backgroundColor: "rgba(139,58,58,.18)",
          pointBackgroundColor: "#C19A6B"
        }]
      },
      options: { scales: { r: { beginAtZero: true } } }
    });
  }
});
