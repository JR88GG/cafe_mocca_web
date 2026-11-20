"""
Esquemas Pydantic: definen qué forma deben tener los datos que ENTRAN
(...Create) y qué forma tienen los datos que SALEN (...Out) de la API.

Solo están resueltos Usuario/Auth y Categoría — son el patrón para que
armes los del resto de tablas (Producto, Inventario, Pedido, etc).
Fíjate que UsuarioOut nunca incluye password_hash: es intencional, así
la contraseña (ni siquiera su hash) nunca sale en una respuesta de la API.
"""

from datetime import datetime
from decimal import Decimal
from typing import Literal
from pydantic import BaseModel, EmailStr, Field, model_validator


# ---------- Usuario / Autenticación ----------

class UsuarioCreate(BaseModel):
    nombre: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=72)


class UsuarioOut(BaseModel):
    id: int
    nombre: str
    email: EmailStr
    rol: str
    creado_en: datetime

    class Config:
        from_attributes = True  # permite construir esto desde un objeto SQLAlchemy


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ---------- Categoría ----------

class CategoriaCreate(BaseModel):
    nombre: str = Field(min_length=2, max_length=100)


class CategoriaOut(BaseModel):
    id: int
    nombre: str

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ---------- Producto ----------
class ProductoCreate(BaseModel):
    nombre: str = Field(min_length=2, max_length=150)
    categoria_id: int = Field(gt=0)
    descripcion: str | None = Field(default=None, max_length=500)
    precio_base: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    imagen_url: str | None = Field(default=None, max_length=255)
    es_personalizable: bool = False
    disponibilidad: Literal["inmediata", "bajo_pedido"] = "inmediata"
    horas_anticipacion: int = Field(default=0, ge=0, le=720)
    alergenos: str | None = Field(default=None, max_length=255)

    @model_validator(mode="after")
    def validar_anticipacion(self):
        if self.disponibilidad == "bajo_pedido" and self.horas_anticipacion <= 0:
            raise ValueError("bajo_pedido requiere horas_anticipacion mayor a 0")
        return self



class ProductoOut(BaseModel):
    id: int
    categoria_id: int
    nombre: str
    descripcion: str | None = None
    precio_base: Decimal
    imagen_url: str | None = None
    es_personalizable: bool
    disponibilidad: str
    horas_anticipacion: int
    alergenos: str | None = None

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

# ---------- Inventario de producto terminado ----------

class InventarioProductoCreate(BaseModel):
    cantidad_disponible: int = Field(default=0, ge=0)
    stock_minimo: int = Field(default=0, ge=0)


class InventarioProductoUpdate(BaseModel):
    cantidad_disponible: int | None = Field(default=None, ge=0)
    stock_minimo: int | None = Field(default=None, ge=0)


class ProductoBasicoOut(BaseModel):
    id: int
    nombre: str
    disponibilidad: str

    class Config:
        from_attributes = True


class InventarioProductoOut(BaseModel):
    producto: ProductoBasicoOut
    producto_id: int
    cantidad_disponible: int
    stock_minimo: int
    actualizado_en: datetime

    class Config:
        from_attributes = True

# ---------- Catálogos de apoyo ----------

class EmpresaOut(BaseModel):
    nombre_comercial: str
    eslogan: str | None = None
    ciudad: str | None = None
    pais: str | None = None
    telefono: str | None = None
    correo: str | None = None
    direccion: str | None = None
    logo_url: str | None = None
    moneda: str

    class Config:
        from_attributes = True


class HorarioOut(BaseModel):
    dias: str
    horario: str


class MetodoPagoOut(BaseModel):
    id: int
    nombre: str
    requiere_comprobante: bool

    class Config:
        from_attributes = True


class UnidadMedidaOut(BaseModel):
    id: int
    codigo: str
    nombre: str
    tipo: str
    factor_a_base: Decimal

    class Config:
        from_attributes = True