"""
Service for integrating with evexia-dagster computed fields API.

This service calls the evexia-dagster API to calculate fields like:
- Demographics (age, years until RMD, etc.)
- Financial calculations (RMD amounts, tax rates, etc.)
- Account summaries (qualified/non-qualified assets, etc.)
- Compliance metrics (days since review, etc.)
"""
import os
import httpx
import logging
from typing import Dict, Any, Optional, List
from datetime import datetime

logger = logging.getLogger(__name__)


class ComputedFieldsService:
    """Service for calculating computed fields via evexia-dagster API."""
    
    def __init__(self):
        # Default to localhost:8080 for evexia-dagster API
        self.base_url = os.getenv("EVEXIA_DAGSTER_API_URL", "http://localhost:8080")
        self.api_key = os.getenv("EVEXIA_API_KEY", "")
        self.headers = {
            "Content-Type": "application/json",
        }
        if self.api_key:
            self.headers["Authorization"] = f"Bearer {self.api_key}"
    
    async def initialize_computed_fields(self, meeting_id: str, household_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Initialize computed fields for a compass document.
        
        Args:
            meeting_id: The meeting ID for the compass
            household_data: Data from Redtail/Orion about the household
            
        Returns:
            Dictionary with all computed field values
        """
        try:
            async with httpx.AsyncClient() as client:
                # Call the evexia-dagster API to initialize computed fields
                response = await client.post(
                    f"{self.base_url}/api/compass/computed/initialize/{meeting_id}",
                    headers=self.headers,
                    json={
                        "trigger_calculations": True,
                        "household_data": household_data
                    },
                    timeout=30.0
                )
                
                if response.status_code == 200:
                    data = response.json()
                    logger.info(f"Computed fields initialized for meeting {meeting_id}")
                    return self._extract_computed_values(data)
                else:
                    logger.error(f"Failed to initialize computed fields: {response.status_code}")
                    return {}
                    
        except Exception as e:
            logger.error(f"Error initializing computed fields: {str(e)}")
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
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.base_url}/api/compass/computed/recalculate",
                    headers=self.headers,
                    json={
                        "draft_id": draft_id,
                        "modified_fields": modified_fields,
                        "cascade_dependencies": True,
                        "respect_overrides": True,
                        "current_data": current_data
                    },
                    timeout=30.0
                )
                
                if response.status_code == 200:
                    data = response.json()
                    logger.info(f"Fields recalculated for draft {draft_id}")
                    return data.get("updated_fields", {})
                else:
                    logger.error(f"Failed to recalculate fields: {response.status_code}")
                    return {}
                    
        except Exception as e:
            logger.error(f"Error recalculating fields: {str(e)}")
            return {}
    
    def _extract_computed_values(self, api_response: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract just the computed field values from the API response.
        
        Args:
            api_response: Full API response with metadata
            
        Returns:
            Dictionary with field names and values
        """
        # List of computed fields to extract
        computed_fields = [
            # Demographics
            'client_age', 'spouse_age', 'years_until_rmd', 
            'household_members_count', 'relationship_duration',
            
            # RMD Calculations
            'current_year_rmd', 'next_year_rmd', 'monthly_rmd',
            'rmd_start_year', 'rmd_distribution_factor', 'ten_year_rmd_projection',
            
            # Tax Calculations
            'tax_bracket', 'effective_tax_rate', 'marginal_tax_rate',
            'ss_taxable_amount', 'ss_taxable_percentage',
            'medicare_irmaa_bracket', 'capital_gains_tax',
            
            # Income Analysis
            'total_portfolio_value', 'income_years', 'distribution_rate',
            'annual_distribution_need', 'monthly_distribution',
            'portfolio_sustainability_score',
            
            # Account Summaries
            'qualified_assets', 'non_qualified_assets',
            'ira_balance', 'roth_balance', 'trust_balance',
            
            # Planning Metrics
            'roth_conversion_amount', 'qcd_eligible_amount', 'estate_tax_exposure',
            
            # Compliance
            'last_review_date', 'days_since_review', 'beneficiary_review_needed'
        ]
        
        result = {}
        for field in computed_fields:
            if field in api_response:
                result[field] = api_response[field]
        
        return result
    
    async def get_field_metadata(self) -> Dict[str, Any]:
        """
        Get metadata about all computed fields.
        
        Returns:
            Dictionary with field metadata including categories and dependencies
        """
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.base_url}/api/compass/computed/fields",
                    headers=self.headers,
                    timeout=10.0
                )
                
                if response.status_code == 200:
                    return response.json()
                else:
                    logger.error(f"Failed to get field metadata: {response.status_code}")
                    return {}
                    
        except Exception as e:
            logger.error(f"Error getting field metadata: {str(e)}")
            return {}


# Singleton instance
computed_fields_service = ComputedFieldsService()