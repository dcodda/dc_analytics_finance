"""
Endpoints de estadísticas, KPIs y resúmenes analíticos para DC Analytics.
"""
from typing import List, Optional, Dict
from datetime import datetime
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, extract

from app.database import get_db
from app.models import User, Transaction, TransactionType, CurrencyType
from app.schemas import (
    KPISummary,
    BreakdownResponse,
    CategoryBreakdownItem,
    MonthlyEvolutionItem
)
from app.auth import get_current_user

router = APIRouter(prefix="/api/stats", tags=["Estadísticas y Analítica"])


@router.get("/summary", response_model=KPISummary)
def get_kpi_summary(
    moneda: CurrencyType = Query(CurrencyType.ARS, description="Divisa seleccionada (ARS o USD)"),
    mes: Optional[int] = Query(None, ge=1, le=12, description="Mes opcional"),
    anio: Optional[int] = Query(None, ge=2000, le=2100, description="Año opcional"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Retorna el resumen de KPIs (Ingresos, Gastos, Inversiones y Balance Neto)
    para la moneda y periodo seleccionados.
    """
    base_query = db.query(Transaction).filter(
        Transaction.user_id == current_user.id,
        Transaction.moneda == moneda
    )

    if mes:
        base_query = base_query.filter(extract('month', Transaction.fecha) == mes)
    if anio:
        base_query = base_query.filter(extract('year', Transaction.fecha) == anio)

    # Calcular totales por tipo
    ingresos = base_query.filter(Transaction.tipo == TransactionType.INCOME).with_entities(func.coalesce(func.sum(Transaction.monto), 0.0)).scalar()
    gastos = base_query.filter(Transaction.tipo == TransactionType.EXPENSE).with_entities(func.coalesce(func.sum(Transaction.monto), 0.0)).scalar()
    inversiones = base_query.filter(Transaction.tipo == TransactionType.INVESTMENT).with_entities(func.coalesce(func.sum(Transaction.monto), 0.0)).scalar()

    total_ingresos = round(float(ingresos), 2)
    total_gastos = round(float(gastos), 2)
    total_inversiones = round(float(inversiones), 2)
    balance_neto = round(total_ingresos - total_gastos, 2)

    return KPISummary(
        moneda=moneda,
        total_ingresos=total_ingresos,
        total_gastos=total_gastos,
        total_inversiones=total_inversiones,
        balance_neto=balance_neto
    )


@router.get("/breakdown", response_model=BreakdownResponse)
def get_breakdown(
    moneda: CurrencyType = Query(CurrencyType.ARS),
    mes: Optional[int] = Query(None, ge=1, le=12),
    anio: Optional[int] = Query(None, ge=2000, le=2100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Retorna el desglose por categorías/orígenes/plataformas para Ingresos, Gastos e Inversiones.
    """
    def build_type_breakdown(tx_type: TransactionType) -> List[CategoryBreakdownItem]:
        query = db.query(
            Transaction.categoria_origen_destino.label("cat"),
            func.sum(Transaction.monto).label("total")
        ).filter(
            Transaction.user_id == current_user.id,
            Transaction.moneda == moneda,
            Transaction.tipo == tx_type
        )
        if mes:
            query = query.filter(extract('month', Transaction.fecha) == mes)
        if anio:
            query = query.filter(extract('year', Transaction.fecha) == anio)

        results = query.group_by(Transaction.categoria_origen_destino).all()
        
        sum_total = sum(r.total for r in results) if results else 0.0

        breakdown_items = []
        for r in results:
            monto = float(r.total)
            porcentaje = (monto / sum_total * 100.0) if sum_total > 0 else 0.0
            breakdown_items.append(
                CategoryBreakdownItem(
                    categoria=r.cat,
                    monto=round(monto, 2),
                    porcentaje=round(porcentaje, 1)
                )
            )
        # Ordenar por monto descendente
        breakdown_items.sort(key=lambda x: x.monto, reverse=True)
        return breakdown_items

    return BreakdownResponse(
        moneda=moneda,
        ingresos=build_type_breakdown(TransactionType.INCOME),
        gastos=build_type_breakdown(TransactionType.EXPENSE),
        inversiones=build_type_breakdown(TransactionType.INVESTMENT)
    )


@router.get("/monthly-evolution", response_model=List[MonthlyEvolutionItem])
def get_monthly_evolution(
    moneda: CurrencyType = Query(CurrencyType.ARS),
    anio: Optional[int] = Query(None, ge=2000, le=2100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Retorna la evolución mensual (12 meses) de Ingresos, Gastos e Inversiones para el año indicado.
    """
    target_year = anio if anio else datetime.utcnow().year

    # Obtener todas las transacciones del año seleccionado para el usuario y divisa
    transactions = db.query(Transaction).filter(
        Transaction.user_id == current_user.id,
        Transaction.moneda == moneda,
        extract('year', Transaction.fecha) == target_year
    ).all()

    # Inicializar meses 1-12
    monthly_data: Dict[int, Dict[str, float]] = {
        m: {"ingresos": 0.0, "gastos": 0.0, "inversiones": 0.0} for m in range(1, 13)
    }

    for tx in transactions:
        m = tx.fecha.month
        if tx.tipo == TransactionType.INCOME:
            monthly_data[m]["ingresos"] += tx.monto
        elif tx.tipo == TransactionType.EXPENSE:
            monthly_data[m]["gastos"] += tx.monto
        elif tx.tipo == TransactionType.INVESTMENT:
            monthly_data[m]["inversiones"] += tx.monto

    NOMBRES_MESES = [
        "Ene", "Feb", "Mar", "Abr", "May", "Jun",
        "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"
    ]

    result: List[MonthlyEvolutionItem] = []
    for m in range(1, 13):
        period_str = f"{NOMBRES_MESES[m-1]} {target_year}"
        result.append(
            MonthlyEvolutionItem(
                periodo=period_str,
                ingresos=round(monthly_data[m]["ingresos"], 2),
                gastos=round(monthly_data[m]["gastos"], 2),
                inversiones=round(monthly_data[m]["inversiones"], 2)
            )
        )

    return result
