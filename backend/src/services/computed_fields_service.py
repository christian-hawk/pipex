"""
Service for computing fields locally without external dependencies.
All calculations are done in-house using the ComputedFieldsCalculator.
"""

import logging
from typing import Dict, Any, Optional, List
from uuid import UUID

from src.services.computed_fields_calculator import computed_fields_calculator

logger = logging.getLogger(__name__)


class ComputedFieldsService:
    """Service for calculating computed fields locally."""
    
    def __init__(self):
        self.calculator = computed_fields_calculator
    
    async def initialize_computed_fields(
        self, 
        meeting_id: UUID, 
        household_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Initialize computed fields for a compass document.
        
        Args:
            meeting_id: The meeting ID for the compass
            household_data: Current compass data including household information
            
        Returns:
            Dictionary with all computed field values
        """
        try:
            # Use the local calculator to compute all fields
            computed_values = self.calculator.calculate_all_fields(
                compass_data=household_data,
                household_data=household_data  # Pass same data for now
            )
            
            logger.info(f"Computed {len(computed_values)} fields for meeting {meeting_id}")
            return computed_values
            
        except Exception as e:
            logger.error(f"Error computing fields: {str(e)}")
            return {}
    
    async def recalculate_fields(
        self,
        draft_id: str,
        modified_fields: List[str],
        current_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Recalculate computed fields when manual fields change.
        
        Args:
            draft_id: The draft compass ID
            modified_fields: List of fields that were modified
            current_data: Current compass data
            
        Returns:
            Dictionary with updated computed field values
        """
        try:
            # Recalculate all fields with updated data
            computed_values = self.calculator.calculate_all_fields(
                compass_data=current_data,
                household_data=current_data
            )
            
            logger.info(f"Recalculated {len(computed_values)} fields for draft {draft_id}")
            return computed_values
            
        except Exception as e:
            logger.error(f"Error recalculating fields: {str(e)}")
            return {}
    
    async def get_field_metadata(self) -> Dict[str, Any]:
        """
        Get metadata about all computed fields.
        
        Returns:
            Dictionary with field metadata including categories
        """
        return {
            "demographics": [
                "client_age", "spouse_age", "years_until_rmd",
                "household_members_count", "relationship_duration"
            ],
            "rmd_calculations": [
                "current_year_rmd", "next_year_rmd", "monthly_rmd",
                "rmd_start_year", "rmd_distribution_factor", "ten_year_rmd_projection"
            ],
            "tax_calculations": [
                "tax_bracket", "effective_tax_rate", "marginal_tax_rate",
                "ss_taxable_amount", "ss_taxable_percentage",
                "medicare_irmaa_bracket", "capital_gains_tax"
            ],
            "income_analysis": [
                "total_portfolio_value", "income_years", "distribution_rate",
                "annual_distribution_need", "monthly_distribution",
                "portfolio_sustainability_score"
            ],
            "account_summaries": [
                "qualified_assets", "non_qualified_assets",
                "ira_balance", "roth_balance", "trust_balance"
            ],
            "planning_metrics": [
                "roth_conversion_amount", "qcd_eligible_amount", "estate_tax_exposure"
            ],
            "compliance": [
                "last_review_date", "days_since_review", "beneficiary_review_needed"
            ]
        }


# Singleton instance
computed_fields_service = ComputedFieldsService()