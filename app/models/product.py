
from pydantic import BaseModel, Field, ConfigDict


class ProductSpecifications(BaseModel):
    model_config = ConfigDict(extra="allow")

    # Permite especificações diferentes
    # dependendo do produto.


class ProductCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    description: str | None = None
    price: float = Field(gt=0)
    category: str = Field(min_length=2, max_length=50)
    specifications: dict = Field(default_factory=dict)


class ProductUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=100)
    description: str | None = None
    price: float | None = Field(default=None, gt=0)
    category: str | None = Field(default=None, min_length=2, max_length=50)
    specifications: dict | None = None


class ProductResponse(BaseModel):
    id: str
    name: str
    description: str | None = None
    price: float
    category: str
    specifications: dict = Field(default_factory=dict)
