// Dashboard Controller for AegisML UI
const API_BASE = window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1' 
    ? 'http://localhost:5000/api' 
    : '/api';

document.addEventListener('DOMContentLoaded', () => {
    // Nav Navigation Toggle
    const btnOverview = document.getElementById('menu-overview');
    const btnDetect = document.getElementById('menu-detect');
    const secOverview = document.getElementById('section-overview');
    const secDetect = document.getElementById('section-detect');

    btnOverview.addEventListener('click', (e) => {
        e.preventDefault();
        btnOverview.classList.add('active');
        btnDetect.classList.remove('active');
        secOverview.classList.remove('hidden');
        secDetect.classList.add('hidden');
    });

    btnDetect.addEventListener('click', (e) => {
        e.preventDefault();
        btnDetect.classList.add('active');
        btnOverview.classList.remove('active');
        secDetect.classList.remove('hidden');
        secOverview.classList.add('hidden');
    });

    // Update time
    setInterval(() => {
        document.getElementById('live-time').innerText = new Date().toLocaleTimeString();
    }, 1000);

    // Initial load and cycle
    fetchDashboardMetrics();
    fetchRecentIncidentLogs();
    setInterval(fetchDashboardMetrics, 10000); // refresh every 10s
    
    // On-demand form predict submission
    const form = document.getElementById('predict-form');
    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        const payload = {
            cpu_utilization: parseFloat(document.getElementById('f-cpu').value),
            memory_utilization: parseFloat(document.getElementById('f-mem').value),
            disk_io_read: parseFloat(document.getElementById('f-disk-r').value),
            disk_io_write: parseFloat(document.getElementById('f-disk-w').value),
            network_in: parseFloat(document.getElementById('f-net-in').value),
            network_out: parseFloat(document.getElementById('f-net-out').value),
            active_connections: parseInt(document.getElementById('f-conn').value),
            request_rate: parseInt(document.getElementById('f-req').value)
        };
        
        try {
            const res = await fetch(`${API_BASE}/predict`, {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify(payload)
            });
            const result = await res.json();
            displayPredictionResult(result);
        } catch (err) {
            console.error('Failed to run on-demand predict:', err);
        }
    });
});

async function fetchDashboardMetrics() {
    try {
        const res = await fetch(`${API_BASE}/metrics`);
        const data = await res.json();
        
        // Update top-level cards
        document.getElementById('stat-scanned').innerText = data.total_records_analyzed.toLocaleString();
        document.getElementById('stat-anomalies').innerText = data.anomalies_detected.toLocaleString();
        document.getElementById('stat-anomaly-rate').innerText = `Anomaly Rate: ${(data.anomaly_rate * 100).toFixed(2)}%`;
        
        // Render Server Health Cards
        const container = document.getElementById('servers-container');
        container.innerHTML = '';
        
        for (const [srvId, srvInfo] of Object.entries(data.server_status)) {
            const healthColor = srvInfo.health > 85 ? '#10b981' : (srvInfo.health > 60 ? '#f59e0b' : '#ef4444');
            const cardHtml = `
                <div class="server-node">
                    <div class="node-header">
                        <span class="node-name">${srvId}</span>
                        <span class="node-status ${srvInfo.status.toLowerCase()}">${srvInfo.status}</span>
                    </div>
                    <div class="node-health-circle">
                        <svg width="80" height="80">
                            <circle cx="40" cy="40" r="34" stroke="#243049" stroke-width="6" fill="transparent"/>
                            <circle cx="40" cy="40" r="34" stroke="${healthColor}" stroke-width="6" 
                                    stroke-dasharray="213" stroke-dashoffset="${213 - (213 * srvInfo.health) / 100}"
                                    stroke-linecap="round" fill="transparent" transform="rotate(-90 40 40)"/>
                        </svg>
                        <span class="health-percent" style="color: ${healthColor}">${srvInfo.health}%</span>
                    </div>
                    <div class="node-stats">
                        <div class="stat-row">
                            <span>CPU</span>
                            <span class="val">${srvInfo.cpu}%</span>
                        </div>
                        <div class="stat-row">
                            <span>Mem</span>
                            <span class="val">${srvInfo.memory}%</span>
                        </div>
                        <div class="stat-row">
                            <span>Reqs</span>
                            <span class="val">${srvInfo.request_rate}/s</span>
                        </div>
                    </div>
                </div>
            `;
            container.innerHTML += cardHtml;
        }
        
        // Render Trend Chart
        const trendChart = document.getElementById('trend-chart');
        trendChart.innerHTML = '';
        data.recent_anomaly_trend.forEach(point => {
            const maxVal = Math.max(...data.recent_anomaly_trend.map(p => p.anomalies), 1);
            // Ensure at least 15% height for visibility of non-zero points, otherwise scale
            const heightPercent = point.anomalies > 0 ? Math.max(15, (point.anomalies / maxVal) * 100) : 5;
            const barClass = point.anomalies > 0 ? 'chart-bar anomaly' : 'chart-bar';
            
            const barHtml = `
                <div class="chart-bar-wrapper">
                    <div class="${barClass}" style="height: ${heightPercent}%"></div>
                    <span class="bar-label">${point.time}</span>
                </div>
            `;
            trendChart.innerHTML += barHtml;
        });
        
    } catch (err) {
        console.error('Error loading dashboard statistics:', err);
    }
}

async function fetchRecentIncidentLogs() {
    try {
        const res = await fetch(`${API_BASE}/raw_logs?limit=8`);
        const logs = await res.json();
        
        const container = document.getElementById('alerts-container');
        container.innerHTML = '';
        
        logs.forEach(log => {
            const alertClass = log.is_anomaly === 1 ? '' : 'info';
            const logTime = log.timestamp.split(' ')[1];
            
            let message = '';
            if (log.is_anomaly === 1) {
                message = `Node <strong>${log.server_id}</strong> triggered anomalous sequence <strong>(${log.anomaly_class})</strong>: CPU at ${log.cpu_utilization}%, request flood at ${log.request_rate}/s.`;
            } else {
                message = `Node <strong>${log.server_id}</strong> heartbeat checks passed. System execution within normal variance limits.`;
            }
            
            const alertHtml = `
                <div class="alert-item ${alertClass}">
                    <span class="alert-time">${logTime}</span>
                    <div class="alert-desc">${message}</div>
                </div>
            `;
            container.innerHTML += alertHtml;
        });
    } catch (err) {
        console.error('Failed to load incident alerts feed:', err);
    }
}

function displayPredictionResult(result) {
    const panel = document.getElementById('result-panel');
    const title = document.getElementById('result-status-title');
    const badge = document.getElementById('result-badge');
    const summary = document.getElementById('result-summary');
    const explanationsContainer = document.getElementById('explanation-container');
    const deviationsList = document.getElementById('deviations-list');
    
    panel.classList.remove('hidden');
    
    if (result.is_anomaly === 1) {
        panel.classList.add('anomaly');
        title.innerText = 'Anomaly Flagged';
        title.style.color = '#ef4444';
        badge.innerText = `Likelihood: ${(result.anomaly_likelihood * 100).toFixed(1)}%`;
        summary.innerText = 'Unusual configuration found. The telemetry instance deviates significantly from standard server operating profiles.';
        
        // Populate deviations
        deviationsList.innerHTML = '';
        if (result.explanations && result.explanations.length > 0) {
            explanationsContainer.classList.remove('hidden');
            result.explanations.forEach(exp => {
                const li = document.createElement('li');
                li.innerHTML = `<strong>${exp.feature}</strong>: observed value ${exp.value} deviates from normal benchmark of ${exp.historical_mean} (Z-Score: ${exp.z_score})`;
                deviationsList.appendChild(li);
            });
        } else {
            explanationsContainer.classList.add('hidden');
        }
    } else {
        panel.classList.remove('anomaly');
        title.innerText = 'Normal Behavior';
        title.style.color = '#10b981';
        badge.innerText = `Likelihood: ${(result.anomaly_likelihood * 100).toFixed(1)}%`;
        summary.innerText = 'System telemetry profile falls inside normal variance boundaries. No remediation is necessary.';
        explanationsContainer.classList.add('hidden');
    }
}
