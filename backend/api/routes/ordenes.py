from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select, or_
from typing import Optional
from database import get_session
from models.ordenes import OrdenTrabajo, EstadoOT
from models.repuestos import Repuesto, OtRepuestoUtilizado
from schemas.orden_trabajo import OrdenTrabajoCreate, OrdenTrabajoRead, OrdenTrabajoUpdate

router = APIRouter(prefix="/ordenes", tags=["Ordenes de Trabajo"])

# Endpoint para crear estados de OT
@router.post("/estados/", tags=["Estados OT"])
def crear_estado_ot(nombre: str, session: Session = Depends(get_session)):
    nuevo_estado = EstadoOT(nombre_estado=nombre)
    session.add(nuevo_estado)
    session.commit()
    session.refresh(nuevo_estado)
    return nuevo_estado

# Endpoint para listar estados de OT
@router.get("/estados/", tags=["Estados OT"])
def listar_estados_ot(session: Session = Depends(get_session)):
    return session.exec(select(EstadoOT)).all()

# Endpoint para crear una OT
@router.post("/", response_model=OrdenTrabajoRead)
def crear_orden(orden: OrdenTrabajoCreate, session: Session = Depends(get_session)):
    db_orden = OrdenTrabajo(**orden.model_dump())
    session.add(db_orden)
    session.commit()
    session.refresh(db_orden)
    return db_orden

# Endpoint para listar OTs (AHORA CON BÚSQUEDA Y FILTRO POR equipo_id)
@router.get("/", response_model=list[OrdenTrabajoRead])
def listar_ordenes(
    equipo_id: Optional[int] = None,
    search: Optional[str] = None,  # Parámetro de búsqueda opcional
    session: Session = Depends(get_session)
):
    query = select(OrdenTrabajo)
    if equipo_id:
        query = query.where(OrdenTrabajo.equipo_id == equipo_id)
    if search:
        # Buscar en descripción o estado (case-insensitive)
        query = query.where(
            or_(
                OrdenTrabajo.descripcion.ilike(f"%{search}%"),
                OrdenTrabajo.estado.ilike(f"%{search}%")
            )
        )
    ordenes = session.exec(query).all()
    return ordenes

# Endpoint para obtener una OT por ID
@router.get("/{ot_id}", response_model=OrdenTrabajoRead)
def obtener_orden(ot_id: int, session: Session = Depends(get_session)):
    db_ot = session.get(OrdenTrabajo, ot_id)
    if not db_ot:
        raise HTTPException(status_code=404, detail="Orden de Trabajo no encontrada")
    repuestos = session.exec(
        select(OtRepuestoUtilizado).where(OtRepuestoUtilizado.orden_trabajo_id == ot_id)
    ).all()
    data = db_ot.model_dump()
    data["repuestos_usados"] = repuestos
    return data

# Endpoint para actualizar una OT
@router.put("/{ot_id}", response_model=OrdenTrabajoRead)
def actualizar_orden(ot_id: int, ot_data: OrdenTrabajoUpdate, session: Session = Depends(get_session)):
    db_ot = session.get(OrdenTrabajo, ot_id)
    if not db_ot:
        raise HTTPException(status_code=404, detail="Orden de Trabajo no encontrada")
    ot_data_dict = ot_data.model_dump(exclude_unset=True)
    repuestos_recibidos = ot_data_dict.pop("repuestos_utilizados", None)
    for key, value in ot_data_dict.items():
        setattr(db_ot, key, value)
    if repuestos_recibidos:
        for item in repuestos_recibidos:
            rep_id = item['repuesto_id']
            cant = item['cantidad']
            db_rep = session.get(Repuesto, rep_id)
            if not db_rep:
                raise HTTPException(status_code=404, detail=f"Repuesto ID {rep_id} no encontrado")
            if db_rep.cantidad_disponible < cant:
                raise HTTPException(status_code=400, detail=f"Stock insuficiente de {db_rep.nombre_repuesto}")
            db_rep.cantidad_disponible -= cant
            session.add(db_rep)
            uso = OtRepuestoUtilizado(
                orden_trabajo_id=ot_id,
                repuesto_id=rep_id,
                cantidad_utilizada=cant
            )
            session.add(uso)
    session.add(db_ot)
    session.commit()
    session.refresh(db_ot)
    return db_ot

# Endpoint para eliminar una OT
@router.delete("/{ot_id}")
def eliminar_orden(ot_id: int, session: Session = Depends(get_session)):
    db_ot = session.get(OrdenTrabajo, ot_id)
    if not db_ot:
        raise HTTPException(status_code=404, detail="Orden no encontrada")
    session.delete(db_ot)
    session.commit()
    return {"ok": True, "message": "Orden eliminada"}