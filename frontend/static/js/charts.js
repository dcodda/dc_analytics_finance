/**
 * Módulo de Visualización de Gráficos con Chart.js para DC Analytics
 */

const Charts = {
    instances: {},

    // Paleta de colores profesionales para analítica
    palette: [
        '#06b6d4', // Cyan 500
        '#10b981', // Emerald 500
        '#3b82f6', // Blue 500
        '#8b5cf6', // Purple 500
        '#f59e0b', // Amber 500
        '#ec4899', // Pink 500
        '#14b8a6', // Teal 500
        '#6366f1', // Indigo 500
        '#f97316', // Orange 500
        '#84cc16'  // Lime 500
    ],

    destroyChart(chartId) {
        if (this.instances[chartId]) {
            this.instances[chartId].destroy();
            delete this.instances[chartId];
        }
    },

    formatCurrency(value, currency = 'ARS') {
        const symbol = currency === 'ARS' ? '$' : 'US$';
        return `${symbol} ${Number(value).toLocaleString('es-AR', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
    },

    /**
     * Renderiza el gráfico de Evolución Mensual Comparativa (Barras dobles / triples)
     */
    renderMonthlyChart(canvasId, monthlyData, currency = 'ARS') {
        this.destroyChart(canvasId);

        const ctx = document.getElementById(canvasId).getContext('2d');
        const labels = monthlyData.map(d => d.periodo);
        const ingresos = monthlyData.map(d => d.ingresos);
        const gastos = monthlyData.map(d => d.gastos);
        const inversiones = monthlyData.map(d => d.inversiones);

        this.instances[canvasId] = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: labels,
                datasets: [
                    {
                        label: 'Ingresos',
                        data: ingresos,
                        backgroundColor: 'rgba(16, 185, 129, 0.75)',
                        borderColor: '#10b981',
                        borderWidth: 1.5,
                        borderRadius: 4
                    },
                    {
                        label: 'Gastos',
                        data: gastos,
                        backgroundColor: 'rgba(239, 68, 68, 0.75)',
                        borderColor: '#ef4444',
                        borderWidth: 1.5,
                        borderRadius: 4
                    },
                    {
                        label: 'Inversiones',
                        data: inversiones,
                        backgroundColor: 'rgba(59, 130, 246, 0.75)',
                        borderColor: '#3b82f6',
                        borderWidth: 1.5,
                        borderRadius: 4
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        labels: { color: '#94a3b8', font: { family: 'Inter', size: 12 } }
                    },
                    tooltip: {
                        callbacks: {
                            label: (context) => {
                                return ` ${context.dataset.label}: ${this.formatCurrency(context.raw, currency)}`;
                            }
                        }
                    }
                },
                scales: {
                    x: {
                        grid: { color: 'rgba(255, 255, 255, 0.05)' },
                        ticks: { color: '#94a3b8', font: { family: 'Inter', size: 11 } }
                    },
                    y: {
                        grid: { color: 'rgba(255, 255, 255, 0.05)' },
                        ticks: {
                            color: '#94a3b8',
                            font: { family: 'Inter', size: 11 },
                            callback: (value) => this.formatCurrency(value, currency)
                        }
                    }
                }
            }
        });
    },

    /**
     * Renderiza un gráfico tipo Dona para desgloses categóricos
     */
    renderDoughnutChart(canvasId, breakdownItems, title, currency = 'ARS') {
        this.destroyChart(canvasId);

        const canvas = document.getElementById(canvasId);
        if (!canvas) return;

        const ctx = canvas.getContext('2d');

        if (!breakdownItems || breakdownItems.length === 0) {
            // Mostrar estado vacío
            ctx.clearRect(0, 0, canvas.width, canvas.height);
            ctx.fillStyle = '#64748b';
            ctx.font = '14px Inter';
            ctx.textAlign = 'center';
            ctx.fillText('Sin datos registrados', canvas.width / 2, canvas.height / 2);
            return;
        }

        const labels = breakdownItems.map(item => item.categoria);
        const data = breakdownItems.map(item => item.monto);
        const colors = breakdownItems.map((_, idx) => this.palette[idx % this.palette.length]);

        this.instances[canvasId] = new Chart(ctx, {
            type: 'doughnut',
            data: {
                labels: labels,
                datasets: [{
                    data: data,
                    backgroundColor: colors,
                    borderColor: '#1e293b',
                    borderWidth: 2
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                cutout: '65%',
                plugins: {
                    legend: {
                        position: 'right',
                        labels: {
                            color: '#cbd5e1',
                            font: { family: 'Inter', size: 11 },
                            boxWidth: 12
                        }
                    },
                    tooltip: {
                        callbacks: {
                            label: (context) => {
                                const item = breakdownItems[context.dataIndex];
                                return ` ${item.categoria}: ${this.formatCurrency(item.monto, currency)} (${item.porcentaje}%)`;
                            }
                        }
                    }
                }
            }
        });
    }
};
