from pydantic import BaseModel


class CourierModel(BaseModel):
    id: int
    first_name: str
