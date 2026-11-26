from datetime import datetime,date,timezone
from uuid import uuid4
from sqlalchemy.orm import DeclarativeBase,Mapped,mapped_column,relationship
from sqlalchemy import CheckConstraint,Text,String,Integer,ForeignKey

def new_uuid() -> str:
    return str(uuid4())

def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()

class Base(DeclarativeBase):
    pass 

class Category(Base):
    __tablename__ = "categories"
    __table_args__ = (
        CheckConstraint("length(TRIM(name)) > 0", name="ck_categories_name_not_blank"),
        CheckConstraint("length(name) < 30", name="ck_categories_name_max_len"),
        CheckConstraint("is_deleted IN (0, 1)", name="ck_categories_is_deleted"),
    )

    id: Mapped[str] = mapped_column(Text, primary_key=True, default=new_uuid)
    name: Mapped[str] = mapped_column(String(30), unique=True, nullable=False)
    created_at: Mapped[str] = mapped_column(Text, nullable=False, default=utc_now_iso)
    is_deleted: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    expenses: Mapped[list[Expenses]] = relationship(back_populates="category")

class Expenses(Base):
    __tablename__="expenses"
    __table_args__ = (
        CheckConstraint("typeof(amount) = 'integer' AND amount > 0",name="ck_expenses_amount_positive_int"),
        CheckConstraint("length(TRIM(description)) > 0 AND length(description) <= 100",name="ck_expenses_description_valid"),
        CheckConstraint("is_deleted IN (0, 1)", name="ck_expenses_is_deleted"),
    )
    id: Mapped[str] = mapped_column(Text,primary_key=True,default=new_uuid)
    amount: Mapped[Integer] = mapped_column(Integer,nullable=False)
    description: Mapped[str] = mapped_column(Text,nullable=False,default="")
    spent_on: Mapped[str] = mapped_column(Text,default=utc_now_iso)
    created_at: Mapped[str] = mapped_column(Text, nullable=False, default=utc_now_iso)
    is_deleted: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    category_id: Mapped[str | None] = mapped_column(Text,ForeignKey("categories.id",ondelete="RESTRICT",onupdate="CASCADE"))
    category: Mapped[Category | None] = relationship(back_populates="expenses")