from pydantic import BaseModel, ConfigDict


class ProductRead(BaseModel):
    id: int
    wb_nm_id: int
    name: str
    description: str | None = None

    model_config = ConfigDict(from_attributes=True)
