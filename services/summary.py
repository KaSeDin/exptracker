from sqlalchemy import select,func
from sqlalchemy.orm import Session
import rest.summary.dto as dto
import exceptions
from sqlalchemy.exc import IntegrityError,SQLAlchemyError
from datetime import datetime,timezone,date
from models import Expenses,Category



def _extract_data(text:str) -> tuple[int,int,str,str]:
    text=text.strip()
    fmt="%Y-%m"
    dt=datetime.strptime(text,fmt)
    start = datetime(dt.year, dt.month, 1, tzinfo=timezone.utc)
    if dt.month == 12:
        next_month = datetime(dt.year + 1, 1, 1, tzinfo=timezone.utc)
    else:
        next_month = datetime(dt.year, dt.month + 1, 1, tzinfo=timezone.utc)
    return dt.month,dt.year,start.isoformat(), next_month.isoformat()

def get_month_summary(input:str,db:Session) -> dto.SummaryResponse:
    if input is None or len(input)!=7:
        raise exceptions.MissingDataError("Provide valid month for summary")
    month,year,start,end=_extract_data(input)
    conditions=[Expenses.is_deleted==0,Expenses.spent_on>=start,Expenses.spent_on<end]
    groups=(
        select(
            Expenses.category_id.label("category_id"),
            Category.name.label("category_name"),
            func.sum(Expenses.amount).label("group_total")
        )
        .outerjoin(Category,Expenses.category_id==Category.id)
        .where(*conditions)
        .group_by(Expenses.category_id)
        .cte("group_sum")
    )

    total_all =db.scalar(
        select(func.coalesce(func.sum(Expenses.amount),0)).where(*conditions)
    )

    stmt= select(
        groups.c.category_id,
        groups.c.category_name,
        groups.c.group_total,
    )

    rows=db.execute(stmt).all()
    categories=[]

    for row in rows:
        share=round((row.group_total/total_all)*100,2)
        categories.append(
            dto.CategorySummary(
                id=row.category_id,
                name=row.category_name,
                group_total=row.group_total,
                share_percentage=share
            )
        )

    return dto.SummaryResponse(month=month,year=year,total=total_all,categories=categories)
