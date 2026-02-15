from __future__ import annotations

from enum import Enum
from typing import List, Optional, Literal
from pydantic import BaseModel, Field


class RiskLevel(str, Enum):
    conservative = "conservative"
    balanced = "balanced"
    aggressive = "aggressive"


class RunRequest(BaseModel):
    symbol: str = Field(default="NVDA", min_length=1)
    trade_date: str = Field(default="2026-01-15")
    timeframe: Literal["1d", "1h", "15m"] = "1d"
    risk_level: RiskLevel = RiskLevel.balanced
    research_depth: int = Field(default=1, ge=1, le=5)
    analysts: List[str] = Field(default_factory=lambda: ["market", "social", "news", "fundamentals"])
    llm_provider: str = "openai"
    deep_model: str = "gpt-5.2"
    quick_model: str = "gpt-5-mini"
    mock_mode: bool = True


class RunStartResponse(BaseModel):
    run_id: str


class RunStatusResponse(BaseModel):
    run_id: str
    status: Literal["queued", "running", "completed", "failed"]
    progress: int
    logs: List[str]
    result: Optional[dict] = None
    error: Optional[str] = None
