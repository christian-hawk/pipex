"""Unit tests for IncomeDepartment expanded schemas."""

import pytest
from pydantic import ValidationError

from src.schemas.compass import (
    ComfortSpectrumResponse,
    IncomeDepartmentResponse,
    ReferencedDocumentResponse,
)


class TestComfortSpectrumResponse:
    """Validate ComfortSpectrum schema serialization."""

    def test_default_is_on_file_false(self) -> None:
        schema = ComfortSpectrumResponse()
        assert schema.is_on_file is False

    def test_accepts_camel_case_alias(self) -> None:
        schema = ComfortSpectrumResponse.model_validate({"isOnFile": True})
        assert schema.is_on_file is True

    def test_accepts_snake_case(self) -> None:
        schema = ComfortSpectrumResponse.model_validate({"is_on_file": True})
        assert schema.is_on_file is True


class TestReferencedDocumentResponse:
    """Validate ReferencedDocument schema constraints."""

    def test_valid_document(self) -> None:
        schema = ReferencedDocumentResponse(
            name="Income Report", type="pdf", uri="https://docs.example.com/report"
        )
        assert schema.name == "Income Report"
        assert schema.type == "pdf"
        assert schema.uri == "https://docs.example.com/report"

    def test_name_required(self) -> None:
        with pytest.raises(ValidationError):
            ReferencedDocumentResponse.model_validate(
                {"uri": "https://docs.example.com/report"}
            )

    def test_uri_required(self) -> None:
        with pytest.raises(ValidationError):
            ReferencedDocumentResponse.model_validate({"name": "Report"})

    def test_type_optional_defaults_none(self) -> None:
        schema = ReferencedDocumentResponse(name="Report", uri="https://example.com")
        assert schema.type is None


class TestIncomeDepartmentResponseExpanded:
    """Validate IncomeDepartment schema with new fields."""

    def test_all_new_fields_accepted_via_alias(self) -> None:
        data = {
            "desiredIncomeYears": 15,
            "withdrawalRate10YearPercentage": 4.2,
            "financialGoals": "Retire at 65",
            "incomeNeedTravel": 25000.00,
            "otherGoalsAndNotes": "Fund education",
            "explanation": "Current allocation supports 12 years",
            "wealthCoachNotes": "Consider rebalancing",
            "comfortSpectrum": {"isOnFile": True},
            "referencedDocuments": [
                {"name": "Report", "type": "pdf", "uri": "https://example.com/r"}
            ],
        }
        schema = IncomeDepartmentResponse.model_validate(data)
        assert schema.income_need_travel == 25000.00
        assert schema.other_goals_and_notes == "Fund education"
        assert schema.explanation == "Current allocation supports 12 years"
        assert schema.wealth_coach_notes == "Consider rebalancing"
        assert schema.comfort_spectrum.is_on_file is True
        assert len(schema.referenced_documents) == 1
        assert schema.referenced_documents[0].name == "Report"

    def test_new_fields_default_none(self) -> None:
        schema = IncomeDepartmentResponse()
        assert schema.income_need_travel is None
        assert schema.other_goals_and_notes is None
        assert schema.explanation is None
        assert schema.wealth_coach_notes is None
        assert schema.comfort_spectrum is None
        assert schema.referenced_documents == []

    def test_empty_documents_list(self) -> None:
        schema = IncomeDepartmentResponse.model_validate(
            {"referencedDocuments": []}
        )
        assert schema.referenced_documents == []
