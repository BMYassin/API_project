/**
 * Admin Dashboard Controller
 * Loads and displays analytics data
 */

(function() {
    'use strict';

    // Require authentication
    if (!Auth.requireAuth()) return;

    /**
     * Load dashboard data
     */
    async function loadDashboard() {
        try {
            const data = await AdminAPI.getAnalyticsOverview();
            renderDashboard(data);
        } catch (error) {
            Auth.showAlert('Failed to load analytics data: ' + error.message, 'error');
            renderEmptyState();
        }
    }

    /**
     * Render dashboard with data
     */
    function renderDashboard(data) {
        // Summary cards
        if (data.datasetOverview) {
            document.getElementById('total-vehicles').textContent = 
                data.datasetOverview.totalVehicles || 0;
        }

        // Score statistics
        if (data.scoreStatistics) {
            const stats = data.scoreStatistics;
            
            if (stats.performance) {
                document.getElementById('perf-min').textContent = stats.performance.min ?? '—';
                document.getElementById('perf-max').textContent = stats.performance.max ?? '—';
                document.getElementById('perf-avg').textContent = stats.performance.avg ?? '—';
                document.getElementById('avg-performance').textContent = stats.performance.avg ?? '—';
            }
            
            if (stats.safety) {
                document.getElementById('safety-min').textContent = stats.safety.min ?? '—';
                document.getElementById('safety-max').textContent = stats.safety.max ?? '—';
                document.getElementById('safety-avg').textContent = stats.safety.avg ?? '—';
                document.getElementById('avg-safety').textContent = stats.safety.avg ?? '—';
            }
            
            if (stats.total) {
                document.getElementById('total-min').textContent = stats.total.min ?? '—';
                document.getElementById('total-max').textContent = stats.total.max ?? '—';
                document.getElementById('total-avg').textContent = stats.total.avg ?? '—';
                document.getElementById('avg-total').textContent = stats.total.avg ?? '—';
            }
        }

        // Score distributions
        if (data.scoreDistributions) {
            renderDistribution('perf-distribution', data.scoreDistributions.performance);
            renderDistribution('safety-distribution', data.scoreDistributions.safety);
            renderDistribution('total-distribution', data.scoreDistributions.total);
        }

        // Dataset breakdown
        if (data.datasetOverview) {
            renderBreakdown('body-type-breakdown', data.datasetOverview.byBodyType);
            renderBreakdown('engine-type-breakdown', data.datasetOverview.byEngineType);
        }

        // Extremes
        if (data.extremes) {
            renderCarList('top-cars', data.extremes.topCars);
            renderCarList('bottom-cars', data.extremes.bottomCars);
        }
    }

    /**
     * Render a bar chart distribution
     */
    function renderDistribution(containerId, distribution) {
        const container = document.getElementById(containerId);
        if (!container) return;

        if (!distribution || Object.keys(distribution).length === 0) {
            container.innerHTML = '<div class="no-data">No data available</div>';
            return;
        }

        const maxValue = Math.max(...Object.values(distribution), 1);
        const buckets = ['0-20', '21-40', '41-60', '61-80', '81-100'];
        
        let html = '';
        buckets.forEach(bucket => {
            const value = distribution[bucket] || 0;
            const percentage = (value / maxValue) * 100;
            html += `
                <div class="bar-row">
                    <span class="bar-label">${bucket}</span>
                    <div class="bar-track">
                        <div class="bar-fill" style="width: ${percentage}%"></div>
                    </div>
                    <span class="bar-value">${value}</span>
                </div>
            `;
        });

        container.innerHTML = html;
    }

    /**
     * Render breakdown list
     */
    function renderBreakdown(containerId, breakdown) {
        const container = document.getElementById(containerId);
        if (!container) return;

        if (!breakdown || Object.keys(breakdown).length === 0) {
            container.innerHTML = '<div class="no-data">No data available</div>';
            return;
        }

        const total = Object.values(breakdown).reduce((a, b) => a + b, 0);
        
        let html = '<ul class="breakdown-items">';
        Object.entries(breakdown)
            .sort((a, b) => b[1] - a[1])
            .forEach(([type, count]) => {
                const percentage = total > 0 ? ((count / total) * 100).toFixed(1) : 0;
                html += `
                    <li class="breakdown-item">
                        <span class="breakdown-type">${Auth.escapeHtml(type)}</span>
                        <span class="breakdown-count">${count} (${percentage}%)</span>
                    </li>
                `;
            });
        html += '</ul>';

        container.innerHTML = html;
    }

    /**
     * Render car list (top/bottom)
     */
    function renderCarList(containerId, cars) {
        const container = document.getElementById(containerId);
        if (!container) return;

        if (!cars || cars.length === 0) {
            container.innerHTML = '<div class="no-data">No data available</div>';
            return;
        }

        let html = '<ol class="car-ranking">';
        cars.forEach((car, index) => {
            html += `
                <li class="car-rank-item">
                    <span class="rank-number">${index + 1}</span>
                    <span class="rank-car">${Auth.escapeHtml(car.brand)} ${Auth.escapeHtml(car.model)} (${car.year})</span>
                    ${car.totalScore !== undefined ? 
                        `<span class="rank-score">${car.totalScore}</span>` : ''}
                </li>
            `;
        });
        html += '</ol>';

        container.innerHTML = html;
    }

    /**
     * Render empty state when data fails to load
     */
    function renderEmptyState() {
        document.getElementById('total-vehicles').textContent = '—';
        document.getElementById('avg-performance').textContent = '—';
        document.getElementById('avg-safety').textContent = '—';
        document.getElementById('avg-total').textContent = '—';

        ['perf-distribution', 'safety-distribution', 'total-distribution'].forEach(id => {
            const el = document.getElementById(id);
            if (el) el.innerHTML = '<div class="no-data">Failed to load</div>';
        });

        ['body-type-breakdown', 'engine-type-breakdown', 'top-cars', 'bottom-cars'].forEach(id => {
            const el = document.getElementById(id);
            if (el) el.innerHTML = '<div class="no-data">Failed to load</div>';
        });
    }

    // Initialize
    loadDashboard();
})();
