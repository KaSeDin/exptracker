from pydantic import BaseModel,ConfigDict,Field

class CategoryResponse(BaseModel):
    model_config=ConfigDict(from_attributes=True)
    id: str
    name: str
    created_at: str

class CategoryListResponse(BaseModel):
    items: list[CategoryResponse]
    total: int

class CategoryCreate(BaseModel):
    model_config=ConfigDict(from_attributes=True)
    name: str = Field(...,min_length=1,max_length=30)
    
