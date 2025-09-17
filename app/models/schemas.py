from __future__ import annotations
from typing import Optional, Any, Dict
from datetime import datetime
from pydantic import BaseModel, Field
from sqlalchemy import create_engine, Integer, String, DateTime, Float, ForeignKey, UniqueConstraint
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, sessionmaker

DATABASE_URL = "sqlite:///./financial_tracker.db"
engine = create_engine(DATABASE_URL, echo=False, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    email: Mapped[str] = mapped_column(String, unique=True, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    transactions: Mapped[list[Transaction]] = relationship("Transaction", back_populates="user")


class Transaction(Base):
    __tablename__ = "transactions"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    merchant: Mapped[str] = mapped_column(String, index=True)
    amount: Mapped[float] = mapped_column(Float)
    currency: Mapped[str] = mapped_column(String, default="INR")
    date: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)
    txn_ref: Mapped[Optional[str]] = mapped_column(String, index=True)
    raw_text: Mapped[str] = mapped_column(String)
    category: Mapped[Optional[str]] = mapped_column(String, index=True)
    confidence: Mapped[Optional[float]] = mapped_column(Float, default=0.0)

    user: Mapped[User] = relationship("User", back_populates="transactions")

    __table_args__ = (
        UniqueConstraint("user_id", "merchant", "amount", "txn_ref", "date", name="uniq_txn_hash"),
    )


class Category(Base):
    __tablename__ = "categories"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String, unique=True)


class MerchantMapping(Base):
    __tablename__ = "merchant_mappings"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    merchant: Mapped[str] = mapped_column(String, index=True)
    category: Mapped[str] = mapped_column(String, index=True)

    __table_args__ = (
        UniqueConstraint("user_id", "merchant", name="uniq_user_merchant"),
    )


class RecurringRule(Base):
    __tablename__ = "recurring_rules"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    merchant_pattern: Mapped[str] = mapped_column(String, index=True)


class PopupRule(Base):
    __tablename__ = "popup_rules"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    rule_json: Mapped[str] = mapped_column(String)


# Create tables at import-time for simplicity
Base.metadata.create_all(engine)


# Pydantic models
class TransactionIn(BaseModel):
    user_id: int
    raw_text: str
    user_rules: Optional[Dict[str, Any]] = None


class TransactionOut(BaseModel):
    id: Optional[int] = None
    user_id: int
    merchant: str
    amount: float
    currency: str = "INR"
    date: datetime
    txn_ref: Optional[str] = None
    raw_text: str
    category: Optional[str] = None
    confidence: float = 0.0


class TransactionsQuery(BaseModel):
    user_id: int
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    category: Optional[str] = None


class CategoryUpdateIn(BaseModel):
    user_id: int
    merchant: str
    category: str


class RulesIn(BaseModel):
    user_id: int
    rules: Dict[str, Any] = Field(default_factory=dict)

