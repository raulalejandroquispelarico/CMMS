from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select, or_
from typing import Optional
from database import get_session
from models.equipos import Equipo
from models.estados import EstadoEquipo
from models.users import Usuario
from schemas.equipo import EquipoCreate, EquipoRead, EquipoUpdate

router = APIRouter(prefix="/equipos", tags=["Equipos"])

# Endpoint para listar técnicos (usuarios)
@router.get("/tecnicos")
def listar_tecnicos(session: Session = Depends(get_session)):
    tecnicos = session.exec(select(Usuario)).all()
    return [{"id": t.id, "username": t.username} for t in tecnicos]

# Endpoint para crear un equipo
@router.post("/", response_model=EquipoRead)
def crear_equipo(equipo: EquipoCreate, session: Session = Depends(get_session)):
    existe = session.exec(select(Equipo).where(Equipo.numero_serie == equipo.numero_serie)).first()
    if existe:
        raise HTTPException(status_code=400, detail="El número de serie ya está registrado")
    db_equipo = Equipo(**equipo.model_dump())
    session.add(db_equipo)
    session.commit()
    session.refresh(db_equipo)
    return db_equipo

# Endpoint para listar equipos (AHORA CON BÚSQUEDA)
@router.get("/", response_model=list[EquipoRead])
def listar_equipos(
    search: Optional[str] = None,  # Parámetro de búsqueda opcional
    session: Session = Depends(get_session)
):
    query = select(Equipo)
    if search:
        # Buscar en nombre, descripción o número de serie (case-insensitive)
        query = query.where(
            or_(
                Equipo.nombre.ilike(f"%{search}%"),
                Equipo.descripcion.ilike(f"%{search}%"),
                Equipo.numero_serie.ilike(f"%{search}%")
            )
        )
    equipos = session.exec(query).all()
    return equipos

# Endpoint para actualizar un equipo
@router.put("/{equipo_id}", response_model=EquipoRead)
def actualizar_equipo(equipo_id: int, equipo_data: EquipoUpdate, session: Session = Depends(get_session)):
    db_equipo = session.get(Equipo, equipo_id)
    if not db_equipo:
        raise HTTPException(status_code=404, detail="Equipo no encontrado")
    equipo_data_dict = equipo_data.model_dump(exclude_unset=True)
    for key, value in equipo_data_dict.items():
        setattr(db_equipo, key, value)
    session.add(db_equipo)
    session.commit()
    session.refresh(db_equipo)
    return db_equipo

# Endpoint para eliminar un equipo
@router.delete("/{equipo_id}")
def eliminar_equipo(equipo_id: int, session: Session = Depends(get_session)):
    db_equipo = session.get(Equipo, equipo_id)
    if not db_equipo:
        raise HTTPException(status_code=404, detail="Equipo no encontrado")
    session.delete(db_equipo)
    session.commit()
    return {"ok": True, "message": "Equipo eliminado"}

# Endpoint para listar estados de equipos
@router.get("/estados")
def listar_estados(session: Session = Depends(get_session)):
    estados = session.exec(select(EstadoEquipo)).all()
    return estados

# Endpoint para crear un nuevo estado (solo para administración)
@router.post("/estados")
def crear_estado(nombre_estado: str, session: Session = Depends(get_session)):
    nuevo_estado = EstadoEquipo(nombre_estado=nombre_estado)
    session.add(nuevo_estado)
    session.commit()
    session.refresh(nuevo_estado)
    return nuevo_estado