"""
Aplicación Principal FastAPI para DC Analytics - Personal Finance.
"""
import os
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware

from app.database import engine, Base
from app.routers import auth, transactions, stats

# Crear tablas en SQLite si no existen
Base.metadata.create_all(bind=engine)

# Instancia de FastAPI con título oficial de la aplicación
app = FastAPI(
    title="Mis Finanzas API (DC Analytics)",
    description="API RESTful de Finanzas Personales por DC Analytics con soporte multimoneda (ARS/USD)",
    version="1.0.0"
)

# Configuración de CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Definición de rutas a los archivos estáticos y plantillas del frontend
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FRONTEND_DIR = os.path.join(BASE_DIR, "frontend")
TEMPLATES_DIR = os.path.join(FRONTEND_DIR, "templates")
STATIC_DIR = os.path.join(FRONTEND_DIR, "static")

# Montar archivos estáticos
if os.path.exists(STATIC_DIR):
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

# Incluir routers de la API
app.include_router(auth.router)
app.include_router(transactions.router)
app.include_router(stats.router)


# ==========================================
# Rutas de la Interfaz Web (HTML)
# ==========================================

@app.get("/", response_class=HTMLResponse)
def serve_index():
    """Página de inicio / Redirección."""
    file_path = os.path.join(TEMPLATES_DIR, "index.html")
    if os.path.exists(file_path):
        return FileResponse(file_path)
    return HTMLResponse("<h1>DC Analytics - Personal Finance Dashboard V1.0</h1>")


@app.get("/login", response_class=HTMLResponse)
def serve_login():
    """Pantalla de Login."""
    file_path = os.path.join(TEMPLATES_DIR, "login.html")
    return FileResponse(file_path)


@app.get("/register", response_class=HTMLResponse)
def serve_register():
    """Pantalla de Registro."""
    file_path = os.path.join(TEMPLATES_DIR, "register.html")
    return FileResponse(file_path)


@app.get("/dashboard", response_class=HTMLResponse)
def serve_dashboard():
    """Panel Principal (Dashboard)."""
    file_path = os.path.join(TEMPLATES_DIR, "dashboard.html")
    return FileResponse(file_path)
