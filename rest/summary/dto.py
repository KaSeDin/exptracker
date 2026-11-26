from pydantic import BaseModel,ConfigDict

class CategorySummary(BaseModel):
    model_config= ConfigDict(from_attributes=True)
    id:str | None = None
    name:str | None = None
    group_total:int | None = None
    share_percentage: float | None = None

class SummaryResponse(BaseModel):
    month: int | None = None
    year: int | None = None
    total: int | None = None
    categories: list[CategorySummary] | None = None
