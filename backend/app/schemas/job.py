import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, model_validator


class ProcessingOptions(BaseModel):
    transcript: bool = False
    translate: bool = False
    dub: bool = False
    lip_sync: bool = False
    upscale: bool = False
    captions: bool = False


class JobCreate(BaseModel):
    source_type: Literal["url", "upload"]
    source_url: str | None = None
    source_storage_key: str | None = None
    target_language: str | None = None
    options_selected: ProcessingOptions = ProcessingOptions()

    @model_validator(mode="after")
    def check_source(self):
        if self.source_type == "url" and not self.source_url:
            raise ValueError("source_url is required when source_type='url'")
        if self.source_type == "upload" and not self.source_storage_key:
            raise ValueError("source_storage_key is required when source_type='upload'")
        return self


class AddStepRequest(BaseModel):
    step_name: Literal[
        "enhancing", "transcribing", "translating", "dubbing", "lip_syncing",
    ]


class JobStepOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    step_name: str
    step_order: int
    status: str
    started_at: datetime | None
    completed_at: datetime | None
    error_log: str | None


class JobOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    is_free_trial: bool
    source_type: str
    source_url: str | None
    source_storage_key: str | None
    target_language: str | None
    options_selected: dict
    status: str
    error_message: str | None
    credits_charged: int | None
    created_at: datetime
    completed_at: datetime | None
    steps: list[JobStepOut] = []
    preview_url: str | None = None


class JobListItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    is_free_trial: bool
    source_type: str
    target_language: str | None
    status: str
    created_at: datetime
    completed_at: datetime | None


class PaymentRequiredOut(BaseModel):
    payment_required: Literal[True] = True
    razorpay_order: dict
    amount_usd: float
    detail: str
