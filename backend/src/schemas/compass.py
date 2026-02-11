"""Pydantic schemas for Compass report creation and response."""

from datetime import date, datetime
from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from src.schemas.common import PaginationMeta


class CreateCompassRequest(BaseModel):
    activity_id: str = Field(..., alias="activityId")


class DataFetchResult(BaseModel):
    status: Literal["success", "failed"]
    activity_id: UUID | None = None
    entities_created: int = Field(default=0, ge=0)
    errors: list[str] = Field(default_factory=list)


class ClientResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    id: UUID
    first_name: str = Field(..., alias="firstName")
    last_name: str = Field(..., alias="lastName")
    email: str | None = None
    phone: str | None = None
    date_of_birth: date = Field(..., alias="dateOfBirth")
    date_of_retirement: date | None = Field(None, alias="dateOfRetirement")
    is_vulnerable: bool = Field(False, alias="isVulnerable")
    has_capacity_issues: bool = Field(False, alias="hasCapacityIssues")
    is_tax_sensitive: bool = Field(False, alias="isTaxSensitive")


class AccountResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    id: UUID
    name: str
    balance: float = Field(..., ge=0)
    cumulative_distributions: float = Field(0, ge=0, alias="cumulativeDistributions")
    beneficiaries: list[dict] = Field(default_factory=list)


class PowerOfAttorneyResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    has_financial_poa: bool = Field(False, alias="hasFinancialPOA")
    status: Literal["active", "springing", "none"] = "none"


class EstatePlanResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    has_plan: bool = Field(False, alias="hasPlan")
    is_managed_by_evexia: bool = Field(False, alias="isManagedByEvexia")
    are_documents_on_file: bool = Field(False, alias="areDocumentsOnFile")
    power_of_attorney: PowerOfAttorneyResponse | None = Field(
        None, alias="powerOfAttorney"
    )


class ComfortSpectrumResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    is_on_file: bool = Field(False, alias="isOnFile")


class ReferencedDocumentResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    name: str
    type: str | None = Field(None)
    uri: str


class IncomeDepartmentResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    desired_income_years: float | None = Field(None, alias="desiredIncomeYears")
    withdrawal_rate_10_year_percentage: float | None = Field(
        None, alias="withdrawalRate10YearPercentage"
    )
    financial_goals: str | None = Field(None, alias="financialGoals")
    income_need_travel: float | None = Field(None, alias="incomeNeedTravel")
    other_goals_and_notes: str | None = Field(None, alias="otherGoalsAndNotes")
    explanation: str | None = None
    wealth_coach_notes: str | None = Field(None, alias="wealthCoachNotes")
    comfort_spectrum: ComfortSpectrumResponse | None = Field(
        None, alias="comfortSpectrum"
    )
    referenced_documents: list[ReferencedDocumentResponse] = Field(
        default_factory=list, alias="referencedDocuments"
    )


class NetWorthResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    amount: float = Field(..., ge=0)
    as_of_date: date = Field(..., alias="asOfDate")


class MeetingResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    id: UUID
    date: date
    team_notes: str | None = Field(None, alias="teamNotes")


class HouseholdResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    id: UUID
    clients: list[ClientResponse] = Field(default_factory=list)
    accounts: list[AccountResponse] = Field(default_factory=list)
    estate_plan: EstatePlanResponse | None = Field(None, alias="estatePlan")
    income_department: IncomeDepartmentResponse | None = Field(
        None, alias="incomeDepartment"
    )
    net_worth: NetWorthResponse | None = Field(None, alias="netWorth")
    risk_profile: str | None = Field(None, alias="riskProfile")
    primary_residence_value: float | None = Field(
        None, alias="primaryResidenceValue"
    )

    # Contact information
    contact_info: dict | None = Field(None, alias="contactInfo")

    # Phase 2: Advisor and demographic fields
    marital_status: str | None = Field(None, alias="maritalStatus")
    gender: str | None = None
    referred_by: str | None = Field(None, alias="referredBy")
    servicing_advisor: str | None = Field(None, alias="servicingAdvisor")
    writing_advisor: str | None = Field(None, alias="writingAdvisor")


class LastMeetingRecapResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    what_they_did: list[str] = Field(default_factory=list, alias="whatTheyDid")
    what_evexia_did: list[str] = Field(default_factory=list, alias="whatEvexiaDid")
    documents_requested: list[str] = Field(
        default_factory=list, alias="documentsRequested"
    )


class MeetingAgendaItemResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    topic_number: int = Field(..., alias="topicNumber")
    title: str
    notes_to_wealth_coach: str | None = Field(None, alias="notesToWealthCoach")
    team_notes: str | None = Field(None, alias="teamNotes")


class CompassResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    id: UUID
    status: Literal["draft", "finalized"]
    meeting: MeetingResponse
    household: HouseholdResponse
    last_meeting_recap: LastMeetingRecapResponse | None = Field(
        None, alias="lastMeetingRecap"
    )
    meeting_agenda: list[MeetingAgendaItemResponse] = Field(
        default_factory=list, alias="meetingAgenda"
    )
    created_at: datetime = Field(..., alias="createdAt")
    updated_at: datetime = Field(..., alias="updatedAt")
    finalized_at: datetime | None = Field(None, alias="finalizedAt")


class CompassUpdate(BaseModel):
    """Partial update payload for PATCH /compass/{id}."""

    model_config = ConfigDict(populate_by_name=True)

    meeting: dict | None = None
    household: dict | None = None
    last_meeting_recap: dict | None = Field(None, alias="lastMeetingRecap")
    meeting_agenda: list[dict] | None = Field(None, alias="meetingAgenda")


class CompassSummary(BaseModel):
    """Lightweight summary of a compass report for list display."""

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    id: UUID
    status: Literal["draft", "finalized"]
    meeting_date: date = Field(serialization_alias="meetingDate")
    household_name: str = Field(serialization_alias="householdName")
    created_at: datetime = Field(serialization_alias="createdAt")


class CompassListResponse(BaseModel):
    """Paginated list of compass report summaries."""

    model_config = ConfigDict(from_attributes=True)

    data: list[CompassSummary] = Field(description="List of compass summaries")
    pagination: PaginationMeta = Field(description="Pagination metadata")


class ChangedField(BaseModel):
    """A single field difference detected during compass refresh."""

    model_config = ConfigDict(populate_by_name=True)

    field: str
    from_: Any = Field(alias="from")
    to: Any


class RefreshResponse(BaseModel):
    """Response body for POST /compass/{id}/refresh."""

    model_config = ConfigDict(populate_by_name=True)

    changed_fields: list[ChangedField] = Field(
        default_factory=list, alias="changedFields"
    )
