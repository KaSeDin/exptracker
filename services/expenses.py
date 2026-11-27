from sqlalchemy import select
from sqlalchemy.orm import Session
import rest.expenses.dto as dto
from components.models import Expenses
import exceptions
from sqlalchemy.exc import IntegrityError,SQLAlchemyError
from rest.categories.controller import get_category_by_id
from datetime import datetime,timezone,date
from collections import defaultdict
import services.categories as services


def _parse_filter_datetime(raw_value: str) -> tuple[datetime, bool]:
    """Return (utc_datetime, is_date_only)."""
    text = raw_value.strip()

    try:
        dt = datetime.fromisoformat(text)
        dt = dt.replace(tzinfo=timezone.utc) if dt.tzinfo is None else dt.astimezone(timezone.utc)
        return dt, False
    except ValueError:
        pass

    try:
        d = date.fromisoformat(text)
        return datetime(d.year, d.month, d.day, tzinfo=timezone.utc), True
    except ValueError:
        pass

    try:
        dt = datetime.strptime(text, "%d %B %Y").replace(tzinfo=timezone.utc)
        return dt, True
    except ValueError as exc:
        raise exceptions.ValidationError(
            f"Invalid date '{raw_value}'. Use YYYY-MM-DD, ISO datetime, or 'DD Month YYYY'."
        ) from exc
    

def get_expense_by_id(id:str,db:Session) -> dto.ExpensesResponse:
    stmt= (select(Expenses).where(Expenses.id==id).where(Expenses.is_deleted==0))
    expenses=db.scalars(stmt).first()
    if expenses is None:
        raise exceptions.NotFoundError(f"The given expense id cannot be found")
    return dto.ExpensesResponse.model_validate(expenses)


def create_expense(data: dto.ExpenseCreate, db: Session) -> dto.ExpensesResponse:
    categories=get_category_by_id(data.category_id,db)
    if categories is None:
        raise exceptions.NotFoundError("Given expense's category is not found")
    
    expenses = Expenses(
        amount=data.amount,
        description=data.description,
        spent_on=data.spent_on,
        category_id=data.category_id
    )
    db.add(expenses)
    try:
        db.flush()
    except IntegrityError as exc:
        db.rollback()
        raise exceptions.ConflictError(f"Given expenses already exists.") from exc
    except SQLAlchemyError as exc:
        db.rollback()
        raise exceptions.PersistenceError("Failed to create expenses.") from exc

    db.refresh(expenses)
    return dto.ExpensesResponse.model_validate(expenses)

def update_expense(id:str,data:dto.ExpenseUpdate,db:Session) -> dto.ExpensesResponse:
    stmt= (select(Expenses).where(Expenses.id==id).where(Expenses.is_deleted==0))
    expense=db.scalars(stmt).first()
    if expense is None:
        raise exceptions.NotFoundError(f"The given expense id cannot be found")
    updates = data.model_dump(exclude_unset=True)

    if "amount" in updates and updates["amount"] is not None:
        expense.amount = updates["amount"]

    if "description" in updates and updates["description"] is not None:
        cleaned_desc = updates["description"].strip()
        if not cleaned_desc:
            raise exceptions.PersistenceError("Description cannot be blank.")
        expense.description = cleaned_desc

    if "category_id" in updates and updates["category_id"] is not None:
        target_id=updates["category_id"]
        category=get_category_by_id(id=target_id,db=db)
        if category is None:
            raise exceptions.NotFoundError(
                f"Category '{target_id}' not found."
            )
        expense.category_id = target_id

    try:
        db.flush()
    except IntegrityError as exc:
        db.rollback()
        raise exceptions.ConflictError("Expense update violates a uniqueness or check constraint.") from exc
    except SQLAlchemyError as exc:
        db.rollback()
        raise exceptions.PersistenceError("Unexpected database error during update.") from exc

    db.refresh(expense)
    return dto.ExpensesResponse.model_validate(expense)

def delete_expense_by_id(id:str,db:Session) -> bool:
    stmt= (select(Expenses).where(Expenses.id==id).where(Expenses.is_deleted==0))
    expense=db.scalars(stmt).first()
    if expense is None:
        raise exceptions.NotFoundError(f"The given expense id cannot be found")
    expense.is_deleted = 1
    try:
        db.flush()
    except IntegrityError as exc:
        db.rollback()
        raise exceptions.ConflictError(f"Cannot delete expense '{expense.name}' due to existing foreign key references.") from exc
    except SQLAlchemyError as exc:
        db.rollback()
        raise exceptions.PersistenceError("Failed to delete expense due to a database error.") from exc
    return True

def get_all_expenses(db:Session,category_id:str | None=None,from_date:str| None=None,to_date:str| None=None) -> dto.ExpensesListResponse:
    conditions = [Expenses.is_deleted==0]
    if category_id is not None:
        conditions.append(Expenses.category_id==category_id)
    if from_date is not None:
        from_dt, _ = _parse_filter_datetime(from_date.strip())
        conditions.append(Expenses.spent_on>from_dt.isoformat())
    if to_date is not None:
        to_dt,_ = _parse_filter_datetime(to_date.strip())
        conditions.append(Expenses.spent_on<to_dt.isoformat())
    stmt= (select(Expenses).where(*conditions).order_by(Expenses.spent_on.asc()))
    expenses=db.scalars(stmt).all()
    sum=0
    items=[]
    for exp in expenses:
        items.append(dto.ExpensesResponse.model_validate(exp))
        sum+=exp.amount
    return dto.ExpensesListResponse(expenses=items,total=sum)

def get_all_expenses_by_category(db:Session,category_id:str | None=None) -> dto.ExpensesListResponse:
    expenses_by_category: dict[str, list[dto.ExpenseResponse]] = defaultdict(list)
    expenses=get_all_expenses(db=db,category_id=category_id)
    sum=0
    name=None
    if (category_id is not None):
        name=services.get_category_by_id(id=category_id,db=db).name
    for exp in expenses.expenses:
        expenses_by_category[exp.category.id].append(
            dto.ExpensesResponse.model_validate(exp)
        )
        sum+=exp.amount
    return dto.ExpensesListResponse(expenses=expenses.expenses,id=category_id,name=name,total=sum)