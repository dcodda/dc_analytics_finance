# DC Analytics - Personal Finance Dashboard (V1.0)

![DC Analytics](https://img.shields.io/badge/DC%20Analytics-Personal%20Finance-06b6d4?style=for-the-badge)
![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![TailwindCSS](https://img.shields.io/badge/Tailwind_CSS-38B2AC?style=for-the-badge&logo=tailwind-css&logoColor=white)

**DC Analytics - Personal Finance** es una aplicación web local completa para la gestión y análisis de finanzas personales con soporte multimoneda explícito (**Pesos Argentinos - ARS** y **Dólares - USD**), autenticación multiusuario con hashing seguro bcrypt y gráficos interactivos con Chart.js.

---

## 🚀 Requisitos Previos

- **Python 3.10** o superior (Probado en Python 3.14).
- Navegador web moderno (Chrome, Firefox, Edge, Safari).

---

## 🛠️ Estructura del Proyecto

```text
dc_analytics_finance/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py            # Instancia principal FastAPI ('DC Analytics Finance API')
│   │   ├── database.py        # Configuración SQLite local (finance.db)
│   │   ├── models.py          # Modelos SQLAlchemy (User, Transaction)
│   │   ├── schemas.py         # Validaciones Pydantic v2
│   │   ├── auth.py            # Hashing bcrypt y Tokens JWT
│   │   └── routers/           # Endpoints: auth, transactions, stats
│   │       ├── __init__.py
│   │       ├── auth.py
│   │       ├── transactions.py
│   │       └── stats.py
│   └── requirements.txt       # Dependencias backend
├── frontend/
│   ├── templates/             # Vistas HTML (login, register, dashboard)
│   └── static/                # CSS, JS, Chart.js
│       ├── css/
│       │   └── custom.css
│       └── js/
│           ├── auth.js
│           ├── charts.js
│           └── dashboard.js
└── README.md
```

---

## ⚡ Instrucciones de Instalación y Ejecución Local

### 1. Clonar / Navegar al directorio del proyecto

```bash
cd "c:/Mis Finanzas/dc_analytics_finance/backend"
```

### 2. Crear e Iniciar el Entorno Virtual (Opcional pero recomendado)

En Windows (PowerShell):
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

En Linux / macOS:
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Instalar Requerimientos

```bash
pip install -r requirements.txt
```

### 4. Iniciar el Servidor Web

```bash
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

### 5. Abrir en el Navegador

Ingresa a: **`http://localhost:8000`**

---

## 📊 Funcionalidades V1.0

1. **Gestión de Autenticación:**
   - Registro de usuarios con validación de seguridad.
   - Inicio de sesión seguro con JWT almacenado localmente.
   - Aislamiento estricto de datos por usuario (`user_id`).

2. **Soporte Multimoneda:**
   - Selector en la barra superior para alternar instantáneamente entre **ARS ($)** y **USD (US$)**.
   - Los saldos, reportes y gráficos se filtran independientemente por divisa.

3. **Tipificación de Movimientos:**
   - **Ingresos (`INCOME`):** Clasificación por Origen/Fuente (Sueldo, Freelance, Rendimientos, etc.).
   - **Gastos (`EXPENSE`):** Clasificación por Destino/Categoría (Supermercado, Alquiler, Servicios, Ocio, etc.).
   - **Inversiones (`INVESTMENT`):** Clasificación por Plataforma/Activo (Broker, Cripto, Plazo Fijo) con notas de variación de tasa/activo.

4. **Tablero de Control e Analítica:**
   - Tarjetas KPI: Total Ingresos, Total Gastos, Total Inversiones y Balance Neto.
   - Gráfico de Evolución Mensual Comparativa (Ingresos vs. Gastos vs. Inversiones).
   - Gráficos de Dona interactivos para desgloses por categoría y plataforma.
   - Filtro mensual y anual.

5. **Gestión de Movimientos y Exportación:**
   - Tabla de transacciones con buscador por texto y filtro por tipo.
   - Edición y eliminación en tiempo real con ventana modal.
   - Exportación de reportes a formato **CSV**.

---

## 🔒 Licencia y Créditos

Desarrollado para la marca **DC Analytics** - *Personal Finance Dashboard*.
