"""
Configuración de la base de datos local SQLite y SQLAlchemy para DC Analytics.
"""
from typing import Generator
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker, Session
import os

# Ruta de la base de datos SQLite (almacenada en la raíz del backend o workspace)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "finance.db")
DATABASE_URL = f"sqlite:///{DB_PATH}"

# Creación del motor SQLAlchemy para SQLite
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}  # Necesario para SQLite en FastAPI
)

# Fabrica de sesiones
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Clase Base para los modelos declarativos
Base = declarative_base()


def get_db() -> Generator[Session, None, None]:
    """
    Inyector de dependencia para obtener una sesión de base de datos por petición.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
