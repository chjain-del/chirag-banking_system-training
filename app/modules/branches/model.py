
from datetime import datetime

from sqlalchemy import (
    Integer,
    String,
    Boolean,
    DateTime,
    ForeignKey,
    Text,
    UniqueConstraint,
    func,
)

from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class Branch(Base):

    __tablename__ = "branches"

    __table_args__ = (
        UniqueConstraint(
            "bank_id",
            "branch_code",
            name="uq_branch_bank_code"
        ),
        UniqueConstraint(
            "ifsc_code",
            name="uq_branch_ifsc_code"
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True
    )

    bank_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("banks.id", ondelete="RESTRICT"),
        nullable=False,
        index=True
    )

    name: Mapped[str] = mapped_column(
        String(150),
        nullable=False
    )

    branch_code: Mapped[str] = mapped_column(
        String(30),
        nullable=False
    )

    ifsc_code: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        index=True
    )

    address: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    city: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    state: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    postal_code: Mapped[str] = mapped_column(
        String(10),
        nullable=False
    )

    country: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        default="India"
    )

    phone: Mapped[str | None] = mapped_column(
        String(20),
        nullable=True
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )

    bank = relationship(
        "Bank",
        back_populates="branches"
    )
    accounts = relationship("Account", back_populates="branch")
