
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    Integer,
    String,
    Numeric,
    DateTime,
    ForeignKey,
    CheckConstraint,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class Account(Base):
    __tablename__ = "accounts"

    __table_args__ = (
        UniqueConstraint(
            "account_number",
            name="uq_accounts_account_number"
        ),
        CheckConstraint(
            "account_type IN ('savings', 'current')",
            name="check_account_type"
        ),
        CheckConstraint(
            "status IN ('pending', 'active', 'rejected', 'frozen', 'closed')",
            name="check_account_status"
        ),
        CheckConstraint(
            "balance >= 0",
            name="check_account_balance"
        ),
    )

    # Primary Key
    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True
    )

    # Unique Account Number
    account_number: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        index=True
    )

    # Customer Relationship
    user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
        index=True
    )

    # Bank Relationship
    bank_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("banks.id", ondelete="RESTRICT"),
        nullable=False,
        index=True
    )

    # Branch Relationship
    branch_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("branches.id", ondelete="RESTRICT"),
        nullable=False,
        index=True
    )

    # Account Type
    account_type: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    # Account Balance
    balance: Mapped[Decimal] = mapped_column(
        Numeric(18, 2),
        default=Decimal("0.00"),
        server_default="0.00",
        nullable=False
    )

    # Currency
    currency: Mapped[str] = mapped_column(
        String(3),
        default="INR",
        server_default="INR",
        nullable=False
    )

    # Account Status
    status: Mapped[str] = mapped_column(
        String(20),
        default="pending",
        server_default="pending",
        nullable=False,
        index=True
    )

    # Timestamps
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

    # Relationships
    user = relationship("User", back_populates="accounts")
    bank = relationship("Bank", back_populates="accounts")
    branch = relationship("Branch", back_populates="accounts")
