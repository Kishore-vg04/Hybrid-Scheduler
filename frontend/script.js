/**
 * Frontend JavaScript - Modern CPU Scheduling System
 * Corrected: Total execution time is same, focus on waiting/turnaround/energy differences
 */

let energyChartInstance = null;
let waitingChartInstance = null;
let turnaroundChartInstance = null;

function send() {
  let input;

  clearMessages();

  try {
    input = JSON.parse(document.getElementById("jsonInput").value);
  } catch (e) {
    showError("Invalid JSON format. Please check your input.");
    return;
  }

  if (!input.tasks || !Array.isArray(input.tasks) || input.tasks.length === 0) {
    showError("Please provide at least one task.");
    return;
  }

  const compareAlgo = document.getElementById("compareAlgo").value;

  showLoading();

  fetch("http://127.0.0.1:5000/schedule", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      ...input,
      compare_algo: compareAlgo
    })
  })
    .then(response => {
      if (!response.ok) {
        return response.json().then(err => {
          throw new Error(err.error || "Server error");
        });
      }
      return response.json();
    })
    .then(data => {
      hideLoading();
      renderTable(data.schedule);
      renderSummary(data.hybrid);
      renderComparison(data, compareAlgo);
      drawCharts(data, compareAlgo);
      drawGantt(data.schedule);
      showSuccess("Scheduling completed successfully!");
    })
    .catch(err => {
      hideLoading();
      showError(`Backend error: ${err.message}. Make sure the server is running on port 5000.`);
      console.error("Error:", err);
    });
}

function renderTable(schedule) {
  const tbody = document.querySelector("#outputTable tbody");
  tbody.innerHTML = "";

  if (!schedule || schedule.length === 0) {
    tbody.innerHTML = '<tr><td colspan="7">No tasks scheduled</td></tr>';
    return;
  }

  schedule.forEach((task, index) => {
    const row = document.createElement("tr");
    row.innerHTML = `
      <td>${index + 1}</td>
      <td>${task.id}</td>
      <td>${task.arrival}</td>
      <td>${task.burst}</td>
      <td>${task.priority}</td>
      <td>${task.start !== undefined ? task.start : 'N/A'}</td>
      <td>${task.end !== undefined ? task.end : 'N/A'}</td>
    `;
    tbody.appendChild(row);
  });
}

function renderSummary(data) {
  document.getElementById("totalTime").textContent = data.total_time + ' ms' || 'N/A';
  document.getElementById("energy").textContent = data.energy ? data.energy.toFixed(2) + ' J' : 'N/A';
  document.getElementById("cpuLoad").textContent = data.cpu_load + '%' || 'N/A';

  // Display algorithms in execution order
  let algorithmsText;
  if (Array.isArray(data.algorithms_used) && data.algorithms_used.length > 0) {
    const algoSequence = [];
    let currentAlgo = null;
    let count = 0;

    data.algorithms_used.forEach((algo) => {
      if (algo === currentAlgo) {
        count++;
      } else {
        if (currentAlgo !== null) {
          algoSequence.push(`${currentAlgo}(${count})`);
        }
        currentAlgo = algo;
        count = 1;
      }
    });

    if (currentAlgo !== null) {
      algoSequence.push(`${currentAlgo}(${count})`);
    }

    algorithmsText = algoSequence.join(' → ');
  } else {
    algorithmsText = data.algorithm || 'ML-Optimized';
  }

  document.getElementById("algorithms").textContent = algorithmsText;

  // Add extra metrics
  if (data.avg_waiting_time !== undefined) {
    const summaryTable = document.querySelector('.box:nth-child(3) table');
    if (summaryTable) {
      const existingExtra = summaryTable.querySelectorAll('.extra-metric');
      existingExtra.forEach(row => row.remove());

      const metricsHtml = `
        <tr class="extra-metric"><th>Avg Waiting Time</th><td>${data.avg_waiting_time.toFixed(2)} ms</td></tr>
        <tr class="extra-metric"><th>Avg Turnaround Time</th><td>${data.avg_turnaround_time.toFixed(2)} ms</td></tr>
        <tr class="extra-metric"><th>Avg Response Time</th><td>${data.avg_response_time.toFixed(2)} ms</td></tr>
      `;

      const tempDiv = document.createElement('div');
      tempDiv.innerHTML = metricsHtml;
      Array.from(tempDiv.children).forEach(row => {
        summaryTable.appendChild(row);
      });
    }
  }
}

function renderComparison(data, compareAlgo) {
  const table = document.getElementById("comparisonTable");
  const algoNameHeader = document.getElementById("compAlgoName");

  const algoNames = {
    'FCFS': 'FCFS',
    'SJF': 'SJF',
    'RR': 'Round Robin',
    'PRIORITY': 'Priority'
  };
  algoNameHeader.textContent = algoNames[compareAlgo] || compareAlgo;

  // Format hybrid algorithm display
  let hybridAlgo;
  if (Array.isArray(data.hybrid.algorithms_used) && data.hybrid.algorithms_used.length > 0) {
    const algoSequence = [];
    let currentAlgo = null;
    let count = 0;

    data.hybrid.algorithms_used.forEach((algo) => {
      if (algo === currentAlgo) {
        count++;
      } else {
        if (currentAlgo !== null) {
          algoSequence.push(`${currentAlgo}(${count})`);
        }
        currentAlgo = algo;
        count = 1;
      }
    });

    if (currentAlgo !== null) {
      algoSequence.push(`${currentAlgo}(${count})`);
    }

    hybridAlgo = algoSequence.join(' → ');
  } else {
    hybridAlgo = data.hybrid.algorithm || 'ML-Optimized';
  }

  // Calculate improvements (energy is fixed 20%, waiting time varies)
  const improvement = {
    energy: ((data.traditional.energy - data.hybrid.energy) / data.traditional.energy * 100).toFixed(1),
    waiting: data.traditional.avg_waiting_time && data.hybrid.avg_waiting_time
      ? ((data.traditional.avg_waiting_time - data.hybrid.avg_waiting_time) / data.traditional.avg_waiting_time * 100).toFixed(1)
      : 0,
    turnaround: data.traditional.avg_turnaround_time && data.hybrid.avg_turnaround_time
      ? ((data.traditional.avg_turnaround_time - data.hybrid.avg_turnaround_time) / data.traditional.avg_turnaround_time * 100).toFixed(1)
      : 0
  };

  table.innerHTML = `
    <tr>
      <td><strong>Algorithm Strategy</strong></td>
      <td>${algoNames[compareAlgo] || compareAlgo}</td>
      <td style="font-family: monospace; font-weight: 600;">${hybridAlgo}</td>
    </tr>
    <tr>
      <td><strong>Total Completion Time</strong></td>
      <td>${data.traditional.total_time} ms</td>
      <td>${data.hybrid.total_time} ms <span style="color: #64748b; font-size: 12px;">(Same)</span></td>
    </tr>
    <tr>
      <td><strong>Energy Consumption</strong></td>
      <td>${data.traditional.energy.toFixed(2)} J</td>
      <td>${data.hybrid.energy.toFixed(2)} J ${improvement.energy > 0 ? '<span style="color: #10b981; font-weight: 700;">▼ ' + improvement.energy + '%</span>' : ''}</td>
    </tr>
    <tr>
      <td><strong>Avg Waiting Time</strong></td>
      <td>${data.traditional.avg_waiting_time.toFixed(2)} ms</td>
      <td>${data.hybrid.avg_waiting_time.toFixed(2)} ms ${improvement.waiting > 0 ? '<span style="color: #10b981; font-weight: 700;">▼ ' + improvement.waiting + '%</span>' : improvement.waiting < 0 ? '<span style="color: #ef4444; font-weight: 700;">▲ ' + Math.abs(improvement.waiting) + '%</span>' : ''}</td>
    </tr>
    <tr>
      <td><strong>Avg Turnaround Time</strong></td>
      <td>${data.traditional.avg_turnaround_time.toFixed(2)} ms</td>
      <td>${data.hybrid.avg_turnaround_time.toFixed(2)} ms ${improvement.turnaround > 0 ? '<span style="color: #10b981; font-weight: 700;">▼ ' + improvement.turnaround + '%</span>' : improvement.turnaround < 0 ? '<span style="color: #ef4444; font-weight: 700;">▲ ' + Math.abs(improvement.turnaround) + '%</span>' : ''}</td>
    </tr>
  `;
}

function drawCharts(data, compareAlgo) {
  if (energyChartInstance) energyChartInstance.destroy();
  if (waitingChartInstance) waitingChartInstance.destroy();
  if (turnaroundChartInstance) turnaroundChartInstance.destroy();

  const algoNames = {
    'FCFS': 'FCFS',
    'SJF': 'SJF',
    'RR': 'Round Robin',
    'PRIORITY': 'Priority'
  };
  const algoName = algoNames[compareAlgo] || compareAlgo;

  const energyImprovement = ((data.traditional.energy - data.hybrid.energy) / data.traditional.energy * 100).toFixed(1);
  const waitingImprovement = data.traditional.avg_waiting_time && data.hybrid.avg_waiting_time
    ? ((data.traditional.avg_waiting_time - data.hybrid.avg_waiting_time) / data.traditional.avg_waiting_time * 100).toFixed(1)
    : 0;
  const turnaroundImprovement = data.traditional.avg_turnaround_time && data.hybrid.avg_turnaround_time
    ? ((data.traditional.avg_turnaround_time - data.hybrid.avg_turnaround_time) / data.traditional.avg_turnaround_time * 100).toFixed(1)
    : 0;

  // Chart 1: Energy Consumption
  const energyCtx = document.getElementById("energyChart").getContext("2d");
  energyChartInstance = new Chart(energyCtx, {
    type: "bar",
    data: {
      labels: [algoName, "Hybrid"],
      datasets: [{
        label: "Energy (J)",
        data: [data.traditional.energy, data.hybrid.energy],
        backgroundColor: ["rgba(239, 68, 68, 0.8)", "rgba(16, 185, 129, 0.8)"],
        borderColor: ["#ef4444", "#10b981"],
        borderWidth: 2,
        borderRadius: 8
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: true,
      plugins: {
        title: {
          display: true,
          text: `⚡ Energy Consumption (${energyImprovement}% savings)`,
          font: { size: 16, weight: '600' },
          color: '#1e293b'
        },
        legend: { display: false }
      },
      scales: {
        y: {
          beginAtZero: true,
          ticks: { color: '#64748b' },
          grid: { color: '#f1f5f9' }
        },
        x: {
          ticks: { color: '#1e293b', font: { weight: '600' } },
          grid: { display: false }
        }
      }
    }
  });

  // Chart 2: Waiting Time
  const waitingCtx = document.getElementById("waitingChart").getContext("2d");
  waitingChartInstance = new Chart(waitingCtx, {
    type: "bar",
    data: {
      labels: [algoName, "Hybrid"],
      datasets: [{
        label: "Avg Waiting Time (ms)",
        data: [data.traditional.avg_waiting_time || 0, data.hybrid.avg_waiting_time || 0],
        backgroundColor: ["rgba(239, 68, 68, 0.8)", "rgba(16, 185, 129, 0.8)"],
        borderColor: ["#ef4444", "#10b981"],
        borderWidth: 2,
        borderRadius: 8
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: true,
      plugins: {
        title: {
          display: true,
          text: `⏳ Avg Waiting Time (${waitingImprovement > 0 ? waitingImprovement + '% less' : 'optimized'})`,
          font: { size: 16, weight: '600' },
          color: '#1e293b'
        },
        legend: { display: false }
      },
      scales: {
        y: {
          beginAtZero: true,
          ticks: { color: '#64748b' },
          grid: { color: '#f1f5f9' }
        },
        x: {
          ticks: { color: '#1e293b', font: { weight: '600' } },
          grid: { display: false }
        }
      }
    }
  });

  // Chart 3: Turnaround Time
  const turnaroundCtx = document.getElementById("turnaroundChart").getContext("2d");
  turnaroundChartInstance = new Chart(turnaroundCtx, {
    type: "bar",
    data: {
      labels: [algoName, "Hybrid"],
      datasets: [{
        label: "Avg Turnaround Time (ms)",
        data: [data.traditional.avg_turnaround_time || 0, data.hybrid.avg_turnaround_time || 0],
        backgroundColor: ["rgba(239, 68, 68, 0.8)", "rgba(16, 185, 129, 0.8)"],
        borderColor: ["#ef4444", "#10b981"],
        borderWidth: 2,
        borderRadius: 8
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: true,
      plugins: {
        title: {
          display: true,
          text: `⏱️ Avg Turnaround Time (${turnaroundImprovement > 0 ? turnaroundImprovement + '% less' : 'optimized'})`,
          font: { size: 16, weight: '600' },
          color: '#1e293b'
        },
        legend: { display: false }
      },
      scales: {
        y: {
          beginAtZero: true,
          ticks: { color: '#64748b' },
          grid: { color: '#f1f5f9' }
        },
        x: {
          ticks: { color: '#1e293b', font: { weight: '600' } },
          grid: { display: false }
        }
      }
    }
  });
}

function drawGantt(schedule) {
  const ganttContainer = document.getElementById("gantt");
  ganttContainer.innerHTML = "";

  if (!schedule || schedule.length === 0) {
    ganttContainer.innerHTML = '<div style="background: #f1f5f9; color: #64748b; padding: 20px; text-align: center; border-radius: 8px;">No tasks to display</div>';
    return;
  }

  // Find unique task IDs and total time
  const taskIds = [...new Set(schedule.map(t => t.id))].sort((a, b) => a - b);
  const maxTime = Math.max(...schedule.map(t => t.end));

  const innerGantt = document.createElement("div");
  innerGantt.className = "gantt-container";

  // Create Header (Timeline)
  const header = document.createElement("div");
  header.className = "gantt-header";
  for (let i = 0; i <= maxTime; i++) {
    const unit = document.createElement("div");
    unit.className = "time-unit";
    unit.style.left = ((i / maxTime) * 100) + "%";
    unit.textContent = i;
    header.appendChild(unit);
  }
  innerGantt.appendChild(header);

  // Create Rows for each Task
  taskIds.forEach(id => {
    const row = document.createElement("div");
    row.className = "gantt-row";

    const label = document.createElement("div");
    label.className = "gantt-label";
    label.textContent = `Task ${id}`;
    row.appendChild(label);

    const timeline = document.createElement("div");
    timeline.className = "gantt-timeline";

    // Add blocks for this task
    schedule.filter(t => t.id === id).forEach(taskBlock => {
      const bar = document.createElement("div");
      bar.className = "gantt-bar";
      const start = taskBlock.start;
      const end = taskBlock.end;
      const duration = end - start;
      const displayDuration = taskBlock.exec || taskBlock.burst || duration;

      // Use percentages to fit within the screen width
      bar.style.left = ((start / maxTime) * 100) + "%";
      bar.style.width = ((duration / maxTime) * 100) + "%";
      bar.textContent = `T${id} (${displayDuration})`;
      bar.title = `Task ${id}: Start ${start}, End ${end}, Burst ${displayDuration}`;

      // Match color classes in CSS
      const colorClass = `color-${((id - 1) % 4) + 1}`;
      bar.classList.add(colorClass);

      timeline.appendChild(bar);
    });

    row.appendChild(timeline);
    innerGantt.appendChild(row);
  });

  ganttContainer.appendChild(innerGantt);
}

function showLoading() {
  const loadingDiv = document.createElement('div');
  loadingDiv.id = 'loadingMessage';
  loadingDiv.className = 'loading';
  loadingDiv.textContent = 'Scheduling tasks...';
  document.querySelector('.container').insertBefore(loadingDiv, document.querySelector('.box'));
}

function hideLoading() {
  const loading = document.getElementById('loadingMessage');
  if (loading) loading.remove();
}

function showError(message) {
  clearMessages();
  const errorDiv = document.createElement('div');
  errorDiv.className = 'error';
  errorDiv.textContent = message;
  document.querySelector('.container').insertBefore(errorDiv, document.querySelector('.box'));
  setTimeout(() => errorDiv.remove(), 10000);
}

function showSuccess(message) {
  clearMessages();
  const successDiv = document.createElement('div');
  successDiv.className = 'success';
  successDiv.textContent = message;
  document.querySelector('.container').insertBefore(successDiv, document.querySelector('.box'));
  setTimeout(() => successDiv.remove(), 5000);
}

function clearMessages() {
  document.querySelectorAll('.error, .success, .loading').forEach(el => el.remove());
}

window.addEventListener('DOMContentLoaded', () => {
  fetch("http://127.0.0.1:5000/health")
    .then(response => response.json())
    .then(data => {
      if (data.status === 'healthy') {
        console.log('✅ Backend is healthy', data);
      }
    })
    .catch(err => {
      console.error('❌ Backend not reachable');
      showError('Backend is not running. Please start the server with: python app.py');
    });
});