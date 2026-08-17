"""
Esquemas Pydantic v2 con validaciones estrictas de seguridad para Mis Finanzas.
"""
import re
from datetime import date, datetime
from typing import Optional, List
from pydantic import BaseModel, Field, ConfigDict, field_validator
from app.models import TransactionType, CurrencyType


# ==========================================
# Esquemas de Usuario y Autenticación
# ==========================================

class UserCreate(BaseModel):
    """Esquema para registro de nuevo usuario con validación estricta de contraseña."""
    username: str = Field(..., min_length=3, max_length=50, description="Nombre de usuario")
    password: str = Field(..., min_length=8, max_length=100, description="Contraseña segura")

    @field_validator('username')
    @classmethod
    def validate_username(cls, v: str) -> str:
        v_clean = v.strip()
        if not re.match(r"^[a-zA-Z0-9_.-]+$", v_clean):
            raise ValueError("El nombre de usuario solo puede contener letras, números, guiones y puntos.")
        return v_clean

    @field_validator('password')
    @classmethod
    def validate_password_strength(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError("La contraseña debe tener al menos 8 caracteres.")
        if not re.search(r"[a-zA-Z]", v):
            raise ValueError("La contraseña debe contener al menos una letra.")
        if not re.search(r"[0-9!@#$%^&*(),.?\":{}|<>]", v):
            raise ValueError("La contraseña debe contener al menos un número o símbolo especial.")
        return v


class UserLogin(BaseModel):
    """Esquema para inicio de sesión."""
    username: str
    password: str


class UserResponse(BaseModel):
    """Esquema de respuesta pública de usuario."""
    id: int
    username: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class Token(BaseModel):
    """Esquema para respuesta con Token JWT."""
    access_token: str
    token_type: str = "bearer"
    username: str


class TokenData(BaseModel):
    """Datos codificados dentro del JWT."""
    username: Optional[str] = None


# ==========================================
# Esquemas de Movimientos / Transacciones
# ==========================================

class TransactionCreate(BaseModel):
    """Esquema para creación de una transacción con sanitización de entradas."""
    tipo: TransactionType
    monto: float = Field(..., gt=0, description="Monto numérico estrictamente positivo")
    moneda: CurrencyType
    fecha: date
    categoria_origen_destino: str = Field(..., min_length=1, max_length=100, description="Origen, Destino o Plataforma/Activo")
    descripcion: Optional[str] = Field(None, max_length=255)
    notas: Optional[str] = Field(None, max_length=1000)

    @field_validator('categoria_origen_destino')
    @classmethod
    def clean_category(cls, v: str) -> str:
        v_clean = v.strip()
        if not v_clean:
            raise ValueError("El campo origen/destino no puede estar vacío.")
        return v_clean

    @field_validator('descripcion', 'notas')
    @classmethod
    def clean_optional_strings(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return None
        return v.strip() or None


class TransactionUpdate(BaseModel):
    """Esquema para actualización de una transacción."""
    tipo: Optional[TransactionType] = None
    monto: Optional[float] = Field(None, gt=0)
    moneda: Optional[CurrencyType] = None
    fecha: Optional[date] = None
    categoria_origen_destino: Optional[str] = Field(None, min_length=1, max_length=100)
    descripcion: Optional[str] = Field(None, max_length=255)
    notas: Optional[str] = Field(None, max_length=1000)

    @field_validator('categoria_origen_destino')
    @classmethod
    def clean_category(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return None
        v_clean = v.strip()
        if not v_clean:
            raise ValueError("El campo origen/destino no puede estar vacío.")
        return v_clean


class TransactionResponse(BaseModel):
    """Esquema de respuesta de transacción."""
    id: int
    user_id: int
    tipo: TransactionType
    monto: float
    moneda: CurrencyType
    fecha: date
    categoria_origen_destino: str
    descripcion: Optional[str] = None
    notas: Optional[str] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ==========================================
# Esquemas de Estadísticas y Analítica
# ==========================================

class KPISummary(BaseModel):
    """Resumen de indicadores clave de rendimiento (KPIs)."""
    moneda: CurrencyType
    total_ingresos: float
    total_gastos: float
    total_inversiones: float
    balance_neto: float


class CategoryBreakdownItem(BaseModel):
    """Elemento individual de desglose categórico."""
    categoria: str
    monto: float
    porcentaje: float


class BreakdownResponse(BaseModel):
    """Respuesta con desgloses detallados por tipo."""
    moneda: CurrencyType
    ingresos: List[CategoryBreakdownItem]
    gastos: List[CategoryBreakdownItem]
    inversiones: List[CategoryBreakdownItem]


class MonthlyEvolutionItem(BaseModel):
    """Evolución mensual para gráficos comparativos."""
    periodo: str
    ingresos: float
    gastos: float
    inversiones: float
