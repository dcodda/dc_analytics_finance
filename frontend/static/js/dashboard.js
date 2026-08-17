/**
 * Módulo principal del Dashboard Interactivo de DC Analytics
 */

document.addEventListener('DOMContentLoaded', async () => {
    // Verificar autenticación
    const user = await Auth.checkAuth(true);
    if (!user) return;

    // Inicializar elementos de UI y estado
    DashboardApp.init(user);
});

const DashboardApp = {
    user: null,
    activeCurrency: localStorage.getItem('dc_analytics_currency') || 'ARS',
    selectedMonth: new Date().getMonth() + 1, // Mes actual por defecto
    selectedYear: new Date().getFullYear(),   // Año actual por defecto
    selectedTypeFilter: '',
    searchQuery: '',
    editingTxId: null,

    init(user) {
        this.user = user;
        document.getElementById('nav-username').textContent = user.username;

        // Configurar valores por defecto en los selectores
        document.getElementById('filter-month').value = this.selectedMonth;
        document.getElementById('filter-year').value = this.selectedYear;
        this.updateCurrencyToggleUI();

        // Bindear eventos
        this.bindEvents();

        // Cargar datos del dashboard
        this.loadDashboardData();
    },

    bindEvents() {
        // Selector de Moneda (ARS / USD)
        document.getElementById('btn-currency-ars').addEventListener('click', () => this.switchCurrency('ARS'));
        document.getElementById('btn-currency-usd').addEventListener('click', () => this.switchCurrency('USD'));

        // Filtros de fecha y texto
        document.getElementById('filter-month').addEventListener('change', (e) => {
            this.selectedMonth = e.target.value ? parseInt(e.target.value) : null;
            this.loadDashboardData();
        });

        document.getElementById('filter-year').addEventListener('change', (e) => {
            this.selectedYear = parseInt(e.target.value);
            this.loadDashboardData();
        });

        document.getElementById('filter-type').addEventListener('change', (e) => {
            this.selectedTypeFilter = e.target.value;
            this.loadTransactionsTable();
        });

        document.getElementById('filter-search').addEventListener('input', (e) => {
            this.searchQuery = e.target.value.trim();
            this.loadTransactionsTable();
        });

        // Botón de Cierre de Sesión
        document.getElementById('btn-logout').addEventListener('click', () => Auth.logout());

        // Botón para Abrir Modal de Nuevo Movimiento
        document.getElementById('btn-open-add-modal').addEventListener('click', () => this.openTransactionModal());

        // Cambio dinámico de campos según tipo en el Modal
        document.getElementById('tx-tipo').addEventListener('change', (e) => this.onTransactionTypeChange(e.target.value));

        // Submit del Formulario del Modal
        document.getElementById('form-transaction').addEventListener('submit', (e) => this.handleTransactionSubmit(e));

        // Botón Exportar CSV
        document.getElementById('btn-export-csv').addEventListener('click', () => this.exportToCSV());
    },

    switchCurrency(currency) {
        if (this.activeCurrency === currency) return;
        this.activeCurrency = currency;
        localStorage.setItem('dc_analytics_currency', currency);
        this.updateCurrencyToggleUI();
        this.loadDashboardData();
    },

    updateCurrencyToggleUI() {
        const btnArs = document.getElementById('btn-currency-ars');
        const btnUsd = document.getElementById('btn-currency-usd');

        if (this.activeCurrency === 'ARS') {
            btnArs.className = 'px-4 py-1.5 text-xs font-semibold rounded-md bg-cyan-600 text-white shadow-sm transition';
            btnUsd.className = 'px-4 py-1.5 text-xs font-semibold rounded-md text-slate-400 hover:text-white transition';
        } else {
            btnUsd.className = 'px-4 py-1.5 text-xs font-semibold rounded-md bg-cyan-600 text-white shadow-sm transition';
            btnArs.className = 'px-4 py-1.5 text-xs font-semibold rounded-md text-slate-400 hover:text-white transition';
        }
    },

    async loadDashboardData() {
        try {
            await Promise.all([
                this.loadKPISummary(),
                this.loadBreakdowns(),
                this.loadMonthlyEvolution(),
                this.loadTransactionsTable()
            ]);
        } catch (error) {
            console.error('Error al cargar datos del panel:', error);
        }
    },

    async apiFetch(url, options = {}) {
        const defaultOptions = {
            credentials: 'same-origin',
            headers: {
                ...Auth.getAuthHeaders(),
                ...(options.headers || {})
            }
        };
        const mergedOptions = { ...options, ...defaultOptions };
        return await fetch(url, mergedOptions);
    },

    async loadKPISummary() {
        let url = `/api/stats/summary?moneda=${this.activeCurrency}`;
        if (this.selectedMonth) url += `&mes=${this.selectedMonth}`;
        if (this.selectedYear) url += `&anio=${this.selectedYear}`;

        const res = await this.apiFetch(url);
        if (!res.ok) return;

        const kpis = await res.json();
        const symbol = this.activeCurrency === 'ARS' ? '$' : 'US$';

        document.getElementById('kpi-ingresos').textContent = `${symbol} ${kpis.total_ingresos.toLocaleString('es-AR', { minimumFractionDigits: 2 })}`;
        document.getElementById('kpi-gastos').textContent = `${symbol} ${kpis.total_gastos.toLocaleString('es-AR', { minimumFractionDigits: 2 })}`;
        document.getElementById('kpi-inversiones').textContent = `${symbol} ${kpis.total_inversiones.toLocaleString('es-AR', { minimumFractionDigits: 2 })}`;
        
        const balanceElem = document.getElementById('kpi-balance');
        balanceElem.textContent = `${symbol} ${kpis.balance_neto.toLocaleString('es-AR', { minimumFractionDigits: 2 })}`;
        
        if (kpis.balance_neto < 0) {
            balanceElem.className = 'text-2xl font-extrabold text-red-400';
        } else {
            balanceElem.className = 'text-2xl font-extrabold text-emerald-400';
        }
    },

    async loadBreakdowns() {
        let url = `/api/stats/breakdown?moneda=${this.activeCurrency}`;
        if (this.selectedMonth) url += `&mes=${this.selectedMonth}`;
        if (this.selectedYear) url += `&anio=${this.selectedYear}`;

        const res = await this.apiFetch(url);
        if (!res.ok) return;

        const data = await res.json();

        // Renderizar gráfico de Gastos
        Charts.renderDoughnutChart('chart-gastos-breakdown', data.gastos, 'Gastos por Categoría', this.activeCurrency);
        
        // Renderizar gráfico de Ingresos
        Charts.renderDoughnutChart('chart-ingresos-breakdown', data.ingresos, 'Ingresos por Origen', this.activeCurrency);

        // Renderizar gráfico de Inversiones
        Charts.renderDoughnutChart('chart-inversiones-breakdown', data.inversiones, 'Inversiones por Plataforma', this.activeCurrency);
    },

    async loadMonthlyEvolution() {
        let url = `/api/stats/monthly-evolution?moneda=${this.activeCurrency}`;
        if (this.selectedYear) url += `&anio=${this.selectedYear}`;

        const res = await this.apiFetch(url);
        if (!res.ok) return;

        const data = await res.json();
        Charts.renderMonthlyChart('chart-monthly-evolution', data, this.activeCurrency);
    },

    async loadTransactionsTable() {
        let url = `/api/transactions?moneda=${this.activeCurrency}`;
        if (this.selectedTypeFilter) url += `&tipo=${this.selectedTypeFilter}`;
        if (this.selectedMonth) url += `&mes=${this.selectedMonth}`;
        if (this.selectedYear) url += `&anio=${this.selectedYear}`;
        if (this.searchQuery) url += `&search=${encodeURIComponent(this.searchQuery)}`;

        const res = await this.apiFetch(url);
        if (!res.ok) return;

        const transactions = await res.json();
        this.currentTransactions = transactions;
        this.renderTable(transactions);
    },

    renderTable(transactions) {
        const tbody = document.getElementById('table-transactions-body');
        tbody.innerHTML = '';

        if (transactions.length === 0) {
            tbody.innerHTML = `
                <tr>
                    <td colspan="7" class="py-8 text-center text-slate-500">
                        <i class="fas fa-folder-open text-3xl mb-2 block"></i>
                        No se encontraron registros para los filtros seleccionados.
                    </td>
                </tr>
            `;
            return;
        }

        const symbol = this.activeCurrency === 'ARS' ? '$' : 'US$';

        transactions.forEach(tx => {
            const tr = document.createElement('tr');
            tr.className = 'border-b border-slate-800/60 hover:bg-slate-800/40 transition text-sm';

            let typeBadge = '';
            let amountColor = '';

            if (tx.tipo === 'INCOME') {
                typeBadge = `<span class="badge-income px-2.5 py-1 rounded-full text-xs font-medium">Ingreso</span>`;
                amountColor = 'text-emerald-400 font-semibold';
            } else if (tx.tipo === 'EXPENSE') {
                typeBadge = `<span class="badge-expense px-2.5 py-1 rounded-full text-xs font-medium">Gasto</span>`;
                amountColor = 'text-red-400 font-semibold';
            } else {
                typeBadge = `<span class="badge-investment px-2.5 py-1 rounded-full text-xs font-medium">Inversión</span>`;
                amountColor = 'text-blue-400 font-semibold';
            }

            const formattedDate = new Date(tx.fecha + 'T00:00:00').toLocaleDateString('es-AR', {
                day: '2-digit', month: '2-digit', year: 'numeric'
            });

            tr.innerHTML = `
                <td class="py-3.5 px-4 text-slate-400">${formattedDate}</td>
                <td class="py-3.5 px-4">${typeBadge}</td>
                <td class="py-3.5 px-4 font-medium text-slate-200">${this.escapeHtml(tx.categoria_origen_destino)}</td>
                <td class="py-3.5 px-4 text-slate-400 max-w-xs truncate">${this.escapeHtml(tx.descripcion || '-')}</td>
                <td class="py-3.5 px-4 ${amountColor}">${symbol} ${tx.monto.toLocaleString('es-AR', { minimumFractionDigits: 2 })}</td>
                <td class="py-3.5 px-4 text-slate-400 text-xs">${this.escapeHtml(tx.notas || '-')}</td>
                <td class="py-3.5 px-4 text-right space-x-2">
                    <button onclick="DashboardApp.editTransaction(${tx.id})" class="text-slate-400 hover:text-cyan-400 transition" title="Editar">
                        <i class="fas fa-edit"></i>
                    </button>
                    <button onclick="DashboardApp.deleteTransaction(${tx.id})" class="text-slate-400 hover:text-red-400 transition" title="Eliminar">
                        <i class="fas fa-trash-alt"></i>
                    </button>
                </td>
            `;

            tbody.appendChild(tr);
        });
    },

    onTransactionTypeChange(tipo) {
        const labelCat = document.getElementById('label-categoria');
        const inputCat = document.getElementById('tx-categoria');
        const containerNotas = document.getElementById('container-notas');

        if (tipo === 'INCOME') {
            labelCat.textContent = 'Origen / Fuente';
            inputCat.placeholder = 'Ej. Sueldo, Freelance, Rendimientos';
            containerNotas.classList.add('hidden');
        } else if (tipo === 'EXPENSE') {
            labelCat.textContent = 'Destino / Categoría';
            inputCat.placeholder = 'Ej. Supermercado, Alquiler, Servicios, Ocio';
            containerNotas.classList.add('hidden');
        } else if (tipo === 'INVESTMENT') {
            labelCat.textContent = 'Plataforma / Activo';
            inputCat.placeholder = 'Ej. Broker, Cripto, Plazo Fijo, Acciones';
            containerNotas.classList.remove('hidden');
        }
    },

    openTransactionModal(txData = null) {
        this.editingTxId = txData ? txData.id : null;
        const modal = document.getElementById('modal-transaction');
        const modalTitle = document.getElementById('modal-title');
        const form = document.getElementById('form-transaction');

        form.reset();

        if (txData) {
            modalTitle.textContent = 'Editar Movimiento';
            document.getElementById('tx-tipo').value = txData.tipo;
            document.getElementById('tx-monto').value = txData.monto;
            document.getElementById('tx-moneda').value = txData.moneda;
            document.getElementById('tx-fecha').value = txData.fecha;
            document.getElementById('tx-categoria').value = txData.categoria_origen_destino;
            document.getElementById('tx-descripcion').value = txData.descripcion || '';
            document.getElementById('tx-notas').value = txData.notas || '';
            this.onTransactionTypeChange(txData.tipo);
        } else {
            modalTitle.textContent = 'Registrar Nuevo Movimiento';
            document.getElementById('tx-moneda').value = this.activeCurrency;
            document.getElementById('tx-fecha').value = new Date().toISOString().split('T')[0];
            this.onTransactionTypeChange('INCOME');
        }

        modal.classList.remove('hidden');
    },

    closeTransactionModal() {
        document.getElementById('modal-transaction').classList.add('hidden');
        this.editingTxId = null;
    },

    async handleTransactionSubmit(event) {
        event.preventDefault();

        const tipo = document.getElementById('tx-tipo').value;
        const monto = parseFloat(document.getElementById('tx-monto').value);
        const moneda = document.getElementById('tx-moneda').value;
        const fecha = document.getElementById('tx-fecha').value;
        const categoria_origen_destino = document.getElementById('tx-categoria').value.trim();
        const descripcion = document.getElementById('tx-descripcion').value.trim();
        const notas = document.getElementById('tx-notas').value.trim();

        if (!monto || monto <= 0 || !fecha || !categoria_origen_destino) {
            alert('Por favor complete los campos obligatorios.');
            return;
        }

        const payload = {
            tipo,
            monto,
            moneda,
            fecha,
            categoria_origen_destino,
            descripcion: descripcion || null,
            notas: notas || null
        };

        try {
            let res;
            if (this.editingTxId) {
                res = await fetch(`/api/transactions/${this.editingTxId}`, {
                    method: 'PUT',
                    headers: {
                        'Content-Type': 'application/json',
                        ...Auth.getAuthHeaders()
                    },
                    body: JSON.stringify(payload)
                });
            } else {
                res = await fetch('/api/transactions', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        ...Auth.getAuthHeaders()
                    },
                    body: JSON.stringify(payload)
                });
            }

            if (!res.ok) {
                const err = await res.json();
                throw new Error(err.detail || 'Error al guardar el movimiento');
            }

            this.closeTransactionModal();
            this.loadDashboardData();
        } catch (error) {
            alert(error.message);
        }
    },

    async editTransaction(id) {
        try {
            const res = await fetch(`/api/transactions/${id}`, { headers: Auth.getAuthHeaders() });
            if (!res.ok) return;
            const tx = await res.json();
            this.openTransactionModal(tx);
        } catch (error) {
            console.error('Error al obtener transacción:', error);
        }
    },

    async deleteTransaction(id) {
        if (!confirm('¿Está seguro de que desea eliminar este movimiento?')) return;

        try {
            const res = await fetch(`/api/transactions/${id}`, {
                method: 'DELETE',
                headers: Auth.getAuthHeaders()
            });

            if (!res.ok) throw new Error('Error al eliminar');

            this.loadDashboardData();
        } catch (error) {
            alert(error.message);
        }
    },

    exportToCSV() {
        if (!this.currentTransactions || this.currentTransactions.length === 0) {
            alert('No hay datos para exportar.');
            return;
        }

        const delimiter = ';';
        const dateStr = new Date().toLocaleDateString('es-AR');
        const symbol = this.activeCurrency === 'ARS' ? 'ARS ($)' : 'USD (US$)';

        // Calcular resumen para el bloque superior del reporte
        let sumIngresos = 0;
        let sumGastos = 0;
        let sumInversiones = 0;

        this.currentTransactions.forEach(tx => {
            if (tx.tipo === 'INCOME') sumIngresos += tx.monto;
            else if (tx.tipo === 'EXPENSE') sumGastos += tx.monto;
            else if (tx.tipo === 'INVESTMENT') sumInversiones += tx.monto;
        });

        const balanceNeto = sumIngresos - sumGastos;

        // Tipo traducido al español
        const mapTipo = {
            'INCOME': 'Ingreso',
            'EXPENSE': 'Gasto',
            'INVESTMENT': 'Inversión'
        };

        // Bloque de encabezado y metadata optimizado para Hojas de Cálculo de Google
        const metaRows = [
            `"Mis Finanzas - Personal Finance Dashboard by DC Analytics"${delimiter}${delimiter}${delimiter}${delimiter}${delimiter}${delimiter}${delimiter}`,
            `"Moneda Reportada:"${delimiter}"${symbol}"${delimiter}${delimiter}${delimiter}${delimiter}${delimiter}${delimiter}`,
            `"Fecha de Exportación:"${delimiter}"${dateStr}"${delimiter}${delimiter}${delimiter}${delimiter}${delimiter}${delimiter}`,
            `"Total Ingresos:"${delimiter}"${sumIngresos.toFixed(2)}"${delimiter}${delimiter}${delimiter}${delimiter}${delimiter}${delimiter}`,
            `"Total Gastos:"${delimiter}"${sumGastos.toFixed(2)}"${delimiter}${delimiter}${delimiter}${delimiter}${delimiter}${delimiter}`,
            `"Total Inversiones:"${delimiter}"${sumInversiones.toFixed(2)}"${delimiter}${delimiter}${delimiter}${delimiter}${delimiter}${delimiter}`,
            `"Balance Neto (Ingresos - Gastos):"${delimiter}"${balanceNeto.toFixed(2)}"${delimiter}${delimiter}${delimiter}${delimiter}${delimiter}${delimiter}`,
            `${delimiter}${delimiter}${delimiter}${delimiter}${delimiter}${delimiter}${delimiter}`
        ];

        // Columnas principales
        const headers = [
            'ID',
            'Fecha',
            'Tipo de Movimiento',
            'Moneda',
            'Monto',
            'Origen / Destino / Plataforma',
            'Descripción',
            'Notas / Variaciones'
        ];

        // Filas de datos formateadas
        const dataRows = this.currentTransactions.map(tx => {
            const tipoEsp = mapTipo[tx.tipo] || tx.tipo;
            const montoStr = tx.monto.toFixed(2); // Formato decimal estándar compatible
            const origDest = `"${(tx.categoria_origen_destino || '').replace(/"/g, '""')}"`;
            const desc = `"${(tx.descripcion || '').replace(/"/g, '""')}"`;
            const notas = `"${(tx.notas || '').replace(/"/g, '""')}"`;

            return [
                tx.id,
                `"${tx.fecha}"`,
                `"${tipoEsp}"`,
                `"${tx.moneda}"`,
                montoStr,
                origDest,
                desc,
                notas
            ].join(delimiter);
        });

        // Ensamblar CSV con BOM (\uFEFF) para reconocimiento automático de UTF-8 en Google Sheets
        const csvString = '\uFEFF' + [...metaRows, headers.join(delimiter), ...dataRows].join('\n');

        // Generar descarga mediante Blob (más seguro y sin límites de URL)
        const blob = new Blob([csvString], { type: 'text/csv;charset=utf-8;' });
        const url = URL.createObjectURL(blob);
        
        const link = document.createElement('a');
        link.setAttribute('href', url);
        link.setAttribute('download', `Mis_Finanzas_${this.activeCurrency}_${new Date().toISOString().split('T')[0]}.csv`);
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
        URL.revokeObjectURL(url);
    },

    escapeHtml(str) {
        if (!str) return '';
        return str
            .replace(/&/g, "&amp;")
            .replace(/</g, "&lt;")
            .replace(/>/g, "&gt;")
            .replace(/"/g, "&quot;")
            .replace(/'/g, "&#039;");
    }
};
