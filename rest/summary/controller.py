from fastapi import Depends,APIRouter,Query
from typing import Annotated
from sqlalchemy.orm import Session
from components.db import get_db
import rest.summary.dto as dto
import rest.summary.service as service
from fastapi import status

router=APIRouter(prefix="/summary")
dbsession=Annotated[Session,Depends(get_db)]

@router.get("",response_model=dto.SummaryResponse,status_code=status.HTTP_200_OK)
def get_month_summary(db:dbsession,month: str | None = None):
    return service.get_month_summary(input=month,db=db)
