from pydantic import BaseModel, Field


class PresignRequest(BaseModel):
    filename: str
    content_type: str
    file_size: int = Field(gt=0)


class PresignResponse(BaseModel):
    upload_url: str
    storage_key: str
    expires_in_seconds: int
