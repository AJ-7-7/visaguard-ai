"""Validated minimal domain models. No government identifiers belong here."""

from datetime import date
from enum import StrEnum
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class CaseIssue(StrEnum):
    NONE = "none"
    DURATION = "duration of status"
    CONFLICT = "conflicting records"
    PENDING = "pending extension or change of status"


class Admission(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    classification: str = Field(max_length=12)
    arrival: date
    admit_until: date | None = None
    timezone: str = "America/New_York"
    confirmed: bool = False
    issue: CaseIssue = CaseIssue.NONE
    synthetic: bool = True

    @field_validator("classification")
    @classmethod
    def normalize_class(cls, value: str) -> str:
        return value.strip().upper().replace("B1", "B-1").replace("B2", "B-2")

    @field_validator("timezone")
    @classmethod
    def valid_timezone(cls, value: str) -> str:
        try:
            ZoneInfo(value)
        except (ZoneInfoNotFoundError, ValueError) as exc:
            raise ValueError("Choose a recognized IANA time zone.") from exc
        return value

    @model_validator(mode="after")
    def chronology(self):
        if self.admit_until and self.admit_until < self.arrival:
            raise ValueError("The admit-until date cannot precede arrival.")
        return self

    def tracking_problem(self) -> str | None:
        if self.issue != CaseIssue.NONE:
            return "This case requires official verification or qualified immigration assistance."
        if self.classification not in {"B-1", "B-2"}:
            return "Use the actual B-1 or B-2 admission class, not a combined visa label."
        if self.admit_until is None:
            return "An explicit official admit-until date is required; no date will be assumed."
        if not self.confirmed:
            return "Confirm the extracted or entered admission details before tracking."
        return None


class ReminderPreferences(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    weekly: bool = True
    offsets: tuple[int, ...] = (14, 7, 3, 1, 0)
    follow_up: bool = False
    hour: int = Field(default=9, ge=0, le=23)
    include_details: bool = False

    @field_validator("offsets")
    @classmethod
    def bounded_offsets(cls, values):
        if len(values) > 10 or any(v < 0 or v > 90 for v in values):
            raise ValueError("Use at most ten offsets between zero and 90 days.")
        return tuple(sorted(set(values), reverse=True))
