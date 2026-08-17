"""
Modelos de datos con SQLAlchemy para la base de datos de DC Analytics.
"""
from datetime import datetime, date
from typing import List, Optional
from sqlalchemy import String, Float, Date, DateTime, ForeignKey, Text, Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
import enum

from app.database import Base


class TransactionType(str, enum.Enum):
    """Tipos de movimiento financiero permitidos."""
    INCOME = "INCOME"
    EXPENSE = "EXPENSE"
    INVESTMENT = "INVESTMENT"


class CurrencyType(str, enum.Enum):
    """Divisas soportadas en la aplicación."""
    ARS = "ARS"
    USD = "USD"


class User(Base):
    """Modelo ORM para usuarios del sistema DC Analytics."""
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, index=True, autoincrement=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)

    # Relación con las transacciones del usuario
    transactions: Mapped[List["Transaction"]] = relationship("Transaction", back_populates="user", cascade="all, delete-orphan")


class Transaction(Base):
    """Modelo ORM para registros de Ingresos, Gastos e Inversiones."""
    __tablename__ = "transactions"

    id: Mapped[int] = mapped_column(primary_key=True, index=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True, nullable=False)
    
    tipo: Mapped[TransactionType] = mapped_column(SQLEnum(TransactionType), nullable=False)
    monto: Mapped[float] = mapped_column(Float, nullable=False)
    moneda: Mapped[CurrencyType] = mapped_column(SQLEnum(CurrencyType), nullable=False)
    fecha: Mapped[date] = mapped_column(Date, nullable=False)
    
    # Origen (INCOME), Destino (EXPENSE) o Plataforma/Activo (INVESTMENT)
    categoria_origen_destino: Mapped[str] = mapped_column(String(100), nullable=False)
    
    descripcion: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    notas: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)

    # Relación inversa con el usuario
    user: Mapped["User"] = relationship("User", back_populates="transactions")
