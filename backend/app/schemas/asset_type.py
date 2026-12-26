from pydantic import BaseModel, ConfigDict


class AssetTypeResponse(BaseModel):
    id: int
    code: str
    name: str

    model_config = ConfigDict(
        from_attributes=True
    )