\
from typing import Any, Dict, List, Optional, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import select, update, delete, func

class CRUD:
    """Generic CRUD utilities for reflected ORM classes."""

    def __init__(self, session: Session, model) -> None:
        self.sess = session
        self.model = model

    def list(self, limit: int = 100, offset: int = 0, filters: Optional[Dict[str, Any]] = None):
        q = select(self.model)
        if filters:
            for k, v in filters.items():
                if v is None or v == "":
                    continue
                col = getattr(self.model, k, None)
                if col is not None:
                    if isinstance(v, str) and "%" in v:
                        q = q.where(col.like(v))
                    else:
                        q = q.where(col == v)
        q = q.limit(limit).offset(offset)
        return self.sess.execute(q).scalars().all()

    def get(self, pk_name: str, pk_value: Any):
        col = getattr(self.model, pk_name)
        q = select(self.model).where(col == pk_value)
        return self.sess.execute(q).scalar_one_or_none()

    def create(self, data: Dict[str, Any]):
        obj = self.model(**data)
        self.sess.add(obj)
        self.sess.commit()
        self.sess.refresh(obj)
        return obj

    def update(self, pk_name: str, pk_value: Any, data: Dict[str, Any]):
        col = getattr(self.model, pk_name)
        stmt = (
            update(self.model)
            .where(col == pk_value)
            .values(**data)
        )
        self.sess.execute(stmt)
        self.sess.commit()
        return self.get(pk_name, pk_value)

    def delete(self, pk_name: str, pk_value: Any):
        col = getattr(self.model, pk_name)
        stmt = delete(self.model).where(col == pk_value)
        self.sess.execute(stmt)
        self.sess.commit()
        return True

    def count(self) -> int:
        q = select(func.count("*")).select_from(self.model)
        return self.sess.execute(q).scalar_one()
