from fastapi import APIRouter, Depends
from sqlmodel import Session, select, func
from database import get_session
from models.equipos import Equipo
from models.ordenes import OrdenTrabajo
from models.repuestos import Repuesto

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])

@router.get("/metrics")
def get_dashboard_metrics(session: Session = Depends(get_session)):
    """
    Endpoint para obtener métricas globales del Dashboard.
    Retorna:
    - total_equipos: Total de equipos registrados.
    - equipos_operativos: Equipos en estado "Operativo".
    - equipos_no_operativos: Equipos NO en estado "Operativo".
    - ot_pendientes: Órdenes de trabajo en estado "Pendiente".
    - ot_en_progreso: Órdenes de trabajo en estado "En Progreso".
    - ot_completadas: Órdenes de trabajo en estado "Completada".
    - repuestos_criticos: Repuestos con stock < 5.
    """
    # Métricas de equipos
    total_equipos = session.exec(select(func.count(Equipo.id))).one()
    equipos_operativos = session.exec(
        select(func.count(Equipo.id)).where(Equipo.estado == "Operativo")
    ).one()
    equipos_no_operativos = total_equipos - equipos_operativos

    # Métricas de órdenes de trabajo
    ot_pendientes = session.exec(
        select(func.count(OrdenTrabajo.id)).where(OrdenTrabajo.estado == "Pendiente")
    ).one()
    ot_en_progreso = session.exec(
        select(func.count(OrdenTrabajo.id)).where(OrdenTrabajo.estado == "En Progreso")
    ).one()
    ot_completadas = session.exec(
        select(func.count(OrdenTrabajo.id)).where(OrdenTrabajo.estado == "Completada")
    ).one()

    # Métricas de inventario (repuestos críticos: stock < 5)
    repuestos_criticos = session.exec(
        select(func.count(Repuesto.id)).where(Repuesto.cantidad_disponible < 5)
    ).one()

    return {
        "total_equipos": total_equipos,
        "equipos_operativos": equipos_operativos,
        "equipos_no_operativos": equipos_no_operativos,
        "ot_pendientes": ot_pendientes,
        "ot_en_progreso": ot_en_progreso,
        "ot_completadas": ot_completadas,
        "repuestos_criticos": repuestos_criticos
    }