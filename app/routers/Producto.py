"""
CRUD de categorías — este es el ejemplo más simple del proyecto.

Úsalo como plantilla para construir Productos e Inventario: la estructura
(listar público, crear/editar/eliminar solo admin) se repite igual.

Nota de seguridad: leer categorías es público (cualquiera puede ver el
catálogo), pero crear/editar/eliminar exige get_current_admin, es decir,
un token JWT válido de un usuario con rol admin.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from sqlalchemy import or_

from app import models, schemas
from app.database import get_db
from app.dependencies import get_current_admin

router = APIRouter(prefix="/productos", tags=["Productos"])


@router.get("/", response_model=list[schemas.ProductoOut])
def listar_productos(
    buscar: str | None = None,
    categoria_id: int | None = None,
    db: Session = Depends(get_db),
):
    consulta = db.query(models.Producto).filter(models.Producto.activo.is_(True))

    if buscar:
        patron = f"%{buscar.strip()}%"
        consulta = consulta.filter(
            models.Producto.nombre.ilike(patron)
            | models.Producto.descripcion.ilike(patron)
        )
    if categoria_id is not None:
        consulta = consulta.filter(models.Producto.categoria_id == categoria_id)

    return consulta.order_by(models.Producto.nombre).all()


@router.get("/{producto_id}", response_model=schemas.ProductoOut)
def obtener_producto(producto_id: int, db: Session = Depends(get_db)):
    producto = (
        db.query(models.Producto)
        .filter(models.Producto.id == producto_id)
        .first()
    )
    if not producto:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    return producto
    
@router.get(
    "/{producto_id}/opciones",
    response_model=list[schemas.OpcionPersonalizacionOut],
)
def listar_opciones_producto(producto_id: int, db: Session = Depends(get_db)):
    """Opciones activas aplicables a un producto: globales + propias."""
    existe = (
        db.query(models.Producto.id)
        .filter(models.Producto.id == producto_id)
        .first()
    )
    if not existe:
        raise HTTPException(status_code=404, detail="Producto no encontrado")

    return (
        db.query(models.OpcionPersonalizacion)
        .filter(
            models.OpcionPersonalizacion.activa.is_(True),
            or_(
                models.OpcionPersonalizacion.producto_id.is_(None),
                models.OpcionPersonalizacion.producto_id == producto_id,
            ),
        )
        .order_by(
            models.OpcionPersonalizacion.tipo_opcion,
            models.OpcionPersonalizacion.recargo,
        )
        .all()
    )

@router.post("/", response_model=schemas.ProductoOut, status_code=status.HTTP_201_CREATED)
def crear_producto(
    datos: schemas.ProductoCreate,
    db: Session = Depends(get_db),
    admin: models.Usuario = Depends(get_current_admin),
):
    categoria = (
        db.query(models.Categoria)
        .filter(models.Categoria.id == datos.categoria_id)
        .first()
    )
    if not categoria:
        raise HTTPException(status_code=400, detail="La categoría indicada no existe")

    ya_existe = (
        db.query(models.Producto)
        .filter(
            models.Producto.categoria_id == datos.categoria_id,
            models.Producto.nombre == datos.nombre,
        )
        .first()
    )
    if ya_existe:
        raise HTTPException(
            status_code=400,
            detail="Ya existe un producto con ese nombre en esa categoría",
        )

    nueva = models.Producto(
        categoria_id=datos.categoria_id,
        nombre=datos.nombre,
        descripcion=datos.descripcion,
        precio_base=datos.precio_base,
        imagen_url=datos.imagen_url,
        es_personalizable=datos.es_personalizable,
        disponibilidad=datos.disponibilidad,
        horas_anticipacion=datos.horas_anticipacion,
        alergenos=datos.alergenos,
    )
    db.add(nueva)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="No se pudo crear el producto: datos inválidos o duplicados",
        )
    db.refresh(nueva)
    return nueva

@router.put("/{producto_id}", response_model=schemas.ProductoOut)
def actualizar_producto(
    producto_id: int,
    datos: schemas.ProductoCreate,
    db: Session = Depends(get_db),
    admin: models.Usuario = Depends(get_current_admin),
):
    producto = db.query(models.Producto).filter(models.Producto.id == producto_id).first()
    if not producto:
        raise HTTPException(status_code=404, detail="Producto no encontrado")

    if datos.categoria_id != producto.categoria_id:
        categoria = (
            db.query(models.Categoria)
            .filter(models.Categoria.id == datos.categoria_id)
            .first()
        )
        if not categoria:
            raise HTTPException(status_code=400, detail="La categoría indicada no existe")

    producto.categoria_id = datos.categoria_id
    producto.nombre = datos.nombre
    producto.descripcion = datos.descripcion
    producto.precio_base = datos.precio_base
    producto.imagen_url = datos.imagen_url
    producto.es_personalizable = datos.es_personalizable
    producto.disponibilidad = datos.disponibilidad
    producto.horas_anticipacion = datos.horas_anticipacion
    producto.alergenos = datos.alergenos

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="No se pudo actualizar: el nombre ya existe en esa categoría",
        )
    db.refresh(producto)
    return producto


@router.delete("/{producto_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_producto(
    producto_id: int,
    db: Session = Depends(get_db),
    admin: models.Usuario = Depends(get_current_admin),
):
    producto = db.query(models.Producto).filter(models.Producto.id == producto_id).first()
    if not producto:
        raise HTTPException(status_code=404, detail="Producto no encontrado")

    producto.activo = False
    db.commit()
