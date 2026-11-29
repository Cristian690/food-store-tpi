from dataclasses import dataclass

from sqlalchemy import func, update
from sqlalchemy.orm import selectinload
from sqlmodel import select

from app.core.base_repository import BaseRepository
from app.modules.producto.models import Producto


@dataclass(frozen=True)
class ProductoReservado:
    id: int
    nombre: str
    precio_base: float


class ProductoRepository(BaseRepository[Producto]):
    model = Producto

    def list_filtered(
        self,
        skip: int,
        limit: int,
        search: str | None,
        categoria_id: int | None,
        disponible: bool | None,
    ) -> tuple[int, list[Producto]]:
        filters = [Producto.activo.is_(True)]
        if search:
            filters.append(Producto.nombre.ilike(f"%{search.strip()}%"))
        if categoria_id is not None:
            filters.append(Producto.categoria_id == categoria_id)
        if disponible is not None:
            filters.append(Producto.disponible.is_(disponible))

        total = self.session.exec(select(func.count()).select_from(Producto).where(*filters)).one()
        statement = (
            select(Producto)
            .where(*filters)
            .options(selectinload(Producto.categoria))
            .offset(skip)
            .limit(limit)
        )
        return total, list(self.session.exec(statement))

    def get(self, producto_id: int) -> Producto | None:
        statement = (
            select(Producto)
            .where(Producto.id == producto_id, Producto.activo.is_(True))
            .options(selectinload(Producto.categoria))
        )
        return self.session.exec(statement).first()

    def get_including_inactive(self, producto_id: int) -> Producto | None:
        return self.session.get(Producto, producto_id)

    def reserve_stock(self, producto_id: int, cantidad: int) -> ProductoReservado | None:
        statement = (
            update(Producto)
            .where(
                Producto.id == producto_id,
                Producto.activo.is_(True),
                Producto.disponible.is_(True),
                Producto.stock >= cantidad,
            )
            .values(stock=Producto.stock - cantidad)
            .returning(Producto.id, Producto.nombre, Producto.precio_base)
        )
        row = self.session.execute(statement).mappings().one_or_none()
        if row is None:
            return None
        return ProductoReservado(id=row["id"], nombre=row["nombre"], precio_base=row["precio_base"])

    def restore_stock(self, producto_id: int, cantidad: int) -> bool:
        statement = update(Producto).where(Producto.id == producto_id).values(stock=Producto.stock + cantidad)
        result = self.session.execute(statement)
        return result.rowcount == 1

    def get_by_normalized_name(self, nombre: str) -> Producto | None:
        productos = self.session.exec(select(Producto).where(Producto.activo.is_(True))).all()
        normalizado = nombre.strip().casefold()
        return next((p for p in productos if p.nombre.strip().casefold() == normalizado), None)
