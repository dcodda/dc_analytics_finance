"""
Endpoints CRUD de transacciones con protección contra ataques IDOR en Mis Finanzas.
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import extract, or_

from app.database import get_db
from app.models import User, Transaction, TransactionType, CurrencyType
from app.schemas import TransactionCreate, TransactionUpdate, TransactionResponse
from app.auth import get_current_user

router = APIRouter(prefix="/api/transactions", tags=["Transacciones"])


@router.get("", response_model=List[TransactionResponse])
def get_transactions(
    moneda: Optional[CurrencyType] = Query(None, description="Filtrar por divisa (ARS/USD)"),
    tipo: Optional[TransactionType] = Query(None, description="Filtrar por tipo (INCOME/EXPENSE/INVESTMENT)"),
    mes: Optional[int] = Query(None, ge=1, le=12, description="Mes (1-12)"),
    anio: Optional[int] = Query(None, ge=2000, le=2100, description="Año (ej. 2026)"),
    search: Optional[str] = Query(None, max_length=100, description="Búsqueda por texto"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Obtiene la lista de transacciones perteneciente EXCLUSIVAMENTE al usuario autenticado.
    """
    query = db.query(Transaction).filter(Transaction.user_id == current_user.id)

    if moneda:
        query = query.filter(Transaction.moneda == moneda)
    if tipo:
        query = query.filter(Transaction.tipo == tipo)
    if mes:
        query = query.filter(extract('month', Transaction.fecha) == mes)
    if anio:
        query = query.filter(extract('year', Transaction.fecha) == anio)
    if search:
        search_pattern = f"%{search.strip()}%"
        query = query.filter(
            or_(
                Transaction.categoria_origen_destino.ilike(search_pattern),
                Transaction.descripcion.ilike(search_pattern),
                Transaction.notas.ilike(search_pattern)
            )
        )

    return query.order_by(Transaction.fecha.desc(), Transaction.id.desc()).all()


@router.post("", response_model=TransactionResponse, status_code=status.HTTP_201_CREATED)
def create_transaction(
    tx_in: TransactionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Registra una nueva transacción garantizando que el user_id asignado sea el del usuario en sesión.
    """
    new_tx = Transaction(
        user_id=current_user.id,
        tipo=tx_in.tipo,
        monto=tx_in.monto,
        moneda=tx_in.moneda,
        fecha=tx_in.fecha,
        categoria_origen_destino=tx_in.categoria_origen_destino,
        descripcion=tx_in.descripcion,
        notas=tx_in.notas
    )
    db.add(new_tx)
    db.commit()
    db.refresh(new_tx)
    return new_tx


@router.get("/{tx_id}", response_model=TransactionResponse)
def get_transaction(
    tx_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Obtiene el detalle de un movimiento. Retorna 404 Not Found si el registro pertenece a otro usuario (Anti-IDOR).
    """
    tx = db.query(Transaction).filter(
        Transaction.id == tx_id,
        Transaction.user_id == current_user.id
    ).first()

    if not tx:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Movimiento no encontrado."
        )
    return tx


@router.put("/{tx_id}", response_model=TransactionResponse)
def update_transaction(
    tx_id: int,
    tx_in: TransactionUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Actualiza un movimiento existente. Garantiza aislamiento de usuario (Anti-IDOR).
    """
    tx = db.query(Transaction).filter(
        Transaction.id == tx_id,
        Transaction.user_id == current_user.id
    ).first()

    if not tx:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Movimiento no encontrado."
        )

    update_data = tx_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(tx, field, value)

    db.commit()
    db.refresh(tx)
    return tx


@router.delete("/{tx_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_transaction(
    tx_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Elimina un movimiento financiero garantizando la propiedad del recurso (Anti-IDOR).
    """
    tx = db.query(Transaction).filter(
        Transaction.id == tx_id,
        Transaction.user_id == current_user.id
    ).first()

    if not tx:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Movimiento no encontrado."
        )

    db.delete(tx)
    db.commit()
    return None
