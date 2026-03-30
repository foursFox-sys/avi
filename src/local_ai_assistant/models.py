from __future__ import annotations

from pydantic import BaseModel, Field


class PlanStep(BaseModel):
    action: str = Field(description="Action kind: answer/shell/browser/open_app/sync")
    payload: str = Field(default="")


class Plan(BaseModel):
    steps: list[PlanStep]


class LLMResult(BaseModel):
    text: str


class SyncRecord(BaseModel):
    source: str
    key: str
    value: str


class Interaction(BaseModel):
    user_text: str
    assistant_text: str
