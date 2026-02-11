"""
Self-contained computed fields calculator for Compass documents.
No external dependencies - all calculations done locally.
"""

import logging
from datetime import datetime, date
from typing import Dict, Any, Optional, List
from decimal import Decimal, ROUND_HALF_UP

logger = logging.getLogger(__name__)


class ComputedFieldsCalculator:
    """Handles all computed field calculations internally."""
    
    # RMD Distribution factors by age (IRS Uniform Lifetime Table)
    RMD_FACTORS = {
        72: 27.4, 73: 26.5, 74: 25.5, 75: 24.6, 76: 23.7, 77: 22.9,
        78: 22.0, 79: 21.1, 80: 20.2, 81: 19.4, 82: 18.5, 83: 17.7,
        84: 16.8, 85: 16.0, 86: 15.2, 87: 14.4, 88: 13.7, 89: 12.9,
        90: 12.2, 91: 11.5, 92: 10.8, 93: 10.1, 94: 9.5, 95: 8.9,
        96: 8.4, 97: 7.8, 98: 7.3, 99: 6.8, 100: 6.4
    }
    
    # 2024 Tax brackets (Married Filing Jointly)
    TAX_BRACKETS = [
        (22000, 0.10),
        (89075, 0.12),
        (190750, 0.22),
        (364200, 0.24),
        (462500, 0.32),
        (693750, 0.35),
        (float('inf'), 0.37)
    ]
    
    # 2024 Standard Deduction
    STANDARD_DEDUCTION = {
        'single': 14600,
        'married': 29200,
        'married_separate': 14600,
        'head_of_household': 21900
    }
    
    # Medicare IRMAA brackets 2024 (Married Filing Jointly)
    IRMAA_BRACKETS = [
        (206000, 0),
        (258000, 1),
        (322000, 2),
        (400000, 3),
        (750000, 4),
        (float('inf'), 5)
    ]
    
    def __init__(self):
        self.current_year = datetime.now().year
    
    def calculate_all_fields(
        self,
        compass_data: Dict[str, Any],
        household_data: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Calculate all computed fields for a compass document.
        
        Args:
            compass_data: Current compass document data
            household_data: Household information from external systems
            
        Returns:
            Dictionary with all computed field values
        """
        result = {}
        
        try:
            # Extract base data
            client_dob = self._parse_date(compass_data.get('date_of_birth'))
            spouse_dob = self._parse_date(compass_data.get('spouse_date_of_birth'))
            
            # Demographics calculations
            if client_dob:
                result['client_age'] = self._calculate_age(client_dob)
                result['years_until_rmd'] = max(0, 73 - result['client_age'])
            
            if spouse_dob:
                result['spouse_age'] = self._calculate_age(spouse_dob)
            
            # Financial data - these are input values, not computed
            qualified_assets = self._to_decimal(compass_data.get('qualified_assets', 0))
            non_qualified_assets = self._to_decimal(compass_data.get('non_qualified_assets', 0))
            ira_balance = self._to_decimal(compass_data.get('ira_balance', 0))
            roth_balance = self._to_decimal(compass_data.get('roth_balance', 0))
            
            # Only add computed values, not the input values themselves
            # Total portfolio is computed from the inputs
            result['total_portfolio_value'] = float(qualified_assets + non_qualified_assets)
            
            # RMD Calculations
            if result.get('client_age', 0) >= 73 and ira_balance > 0:
                rmd_calc = self._calculate_rmd(result['client_age'], float(ira_balance))
                result.update(rmd_calc)
            
            # Tax calculations
            annual_income = self._to_decimal(compass_data.get('annual_income', 0))
            filing_status = compass_data.get('filing_status', 'married')
            
            if annual_income > 0:
                tax_calc = self._calculate_taxes(float(annual_income), filing_status)
                result.update(tax_calc)
            
            # Social Security calculations
            ss_benefit = self._to_decimal(compass_data.get('social_security_benefit', 0))
            if ss_benefit > 0:
                ss_calc = self._calculate_ss_taxation(
                    float(ss_benefit),
                    float(annual_income),
                    filing_status
                )
                result.update(ss_calc)
            
            # Income analysis
            annual_expenses = self._to_decimal(compass_data.get('annual_expenses', 0))
            if annual_expenses > 0 and result.get('total_portfolio_value', 0) > 0:
                income_calc = self._calculate_income_analysis(
                    result['total_portfolio_value'],
                    float(annual_expenses),
                    result.get('client_age', 65)
                )
                result.update(income_calc)
            
            # IRMAA calculation
            if annual_income > 0:
                result['medicare_irmaa_bracket'] = self._calculate_irmaa_bracket(
                    float(annual_income),
                    filing_status
                )
            
            # Estate planning metrics
            estate_value = self._to_decimal(compass_data.get('estate_value', 0))
            if estate_value > 0:
                result['estate_tax_exposure'] = self._calculate_estate_tax(float(estate_value))
            
            # QCD eligibility
            if result.get('client_age', 0) >= 70.5:
                result['qcd_eligible_amount'] = min(100000, float(ira_balance))
            
            # Compliance dates
            last_review = self._parse_date(compass_data.get('last_review_date'))
            if last_review:
                result['last_review_date'] = last_review.isoformat()
                result['days_since_review'] = (datetime.now().date() - last_review).days
                result['beneficiary_review_needed'] = result['days_since_review'] > 365
            
            # Household metrics
            attendees = compass_data.get('meeting_attendees', [])
            if attendees:
                result['household_members_count'] = len(attendees)
            
            # Round all numeric values to 2 decimal places
            for key, value in result.items():
                if isinstance(value, float):
                    result[key] = round(value, 2)
            
            logger.info(f"Calculated {len(result)} computed fields")
            
        except Exception as e:
            logger.error(f"Error calculating computed fields: {str(e)}")
        
        return result
    
    def _calculate_age(self, birth_date: date) -> int:
        """Calculate age from birth date."""
        today = date.today()
        age = today.year - birth_date.year
        if (today.month, today.day) < (birth_date.month, birth_date.day):
            age -= 1
        return age
    
    def _calculate_rmd(self, age: int, ira_balance: float) -> Dict[str, Any]:
        """Calculate Required Minimum Distribution."""
        result = {}
        
        # Get distribution factor
        factor = self.RMD_FACTORS.get(age)
        if not factor:
            # For ages over 100, use the factor for 100
            factor = self.RMD_FACTORS.get(100, 6.4)
        
        # Current year RMD
        current_rmd = ira_balance / factor
        result['current_year_rmd'] = round(current_rmd, 2)
        result['monthly_rmd'] = round(current_rmd / 12, 2)
        result['rmd_distribution_factor'] = factor
        result['rmd_start_year'] = self.current_year if age >= 73 else self.current_year + (73 - age)
        
        # Next year RMD (assuming same balance for simplicity)
        next_age = age + 1
        next_factor = self.RMD_FACTORS.get(next_age, self.RMD_FACTORS.get(100, 6.4))
        result['next_year_rmd'] = round(ira_balance / next_factor, 2)
        
        # 10-year projection
        projection = []
        balance = ira_balance
        for i in range(10):
            proj_age = age + i
            proj_factor = self.RMD_FACTORS.get(proj_age, self.RMD_FACTORS.get(100, 6.4))
            proj_rmd = balance / proj_factor
            projection.append({
                'year': self.current_year + i,
                'age': proj_age,
                'rmd': round(proj_rmd, 2)
            })
            # Reduce balance by RMD for next year's calculation
            balance -= proj_rmd
            # Add assumed growth (3% for simplicity)
            balance *= 1.03
        
        result['ten_year_rmd_projection'] = projection
        
        return result
    
    def _calculate_taxes(self, income: float, filing_status: str = 'married') -> Dict[str, Any]:
        """Calculate tax rates and amounts."""
        result = {}
        
        # Get standard deduction
        deduction = self.STANDARD_DEDUCTION.get(filing_status, self.STANDARD_DEDUCTION['married'])
        taxable_income = max(0, income - deduction)
        
        # Calculate tax
        tax_owed = 0
        prev_bracket = 0
        marginal_rate = 0.10
        
        for bracket_limit, rate in self.TAX_BRACKETS:
            if taxable_income <= bracket_limit:
                tax_owed += (taxable_income - prev_bracket) * rate
                marginal_rate = rate
                break
            else:
                tax_owed += (bracket_limit - prev_bracket) * rate
                prev_bracket = bracket_limit
        
        # Calculate effective rate
        effective_rate = (tax_owed / income * 100) if income > 0 else 0
        
        result['tax_bracket'] = f"{int(marginal_rate * 100)}%"
        result['marginal_tax_rate'] = round(marginal_rate * 100, 2)
        result['effective_tax_rate'] = round(effective_rate, 2)
        
        return result
    
    def _calculate_ss_taxation(
        self,
        ss_benefit: float,
        other_income: float,
        filing_status: str = 'married'
    ) -> Dict[str, Any]:
        """Calculate Social Security taxation."""
        result = {}
        
        # Combined income = AGI + nontaxable interest + 50% of SS benefits
        combined_income = other_income + (ss_benefit * 0.5)
        
        # Thresholds for married filing jointly
        if filing_status == 'married':
            if combined_income <= 32000:
                taxable_pct = 0
            elif combined_income <= 44000:
                taxable_pct = 0.50
            else:
                taxable_pct = 0.85
        else:  # Single
            if combined_income <= 25000:
                taxable_pct = 0
            elif combined_income <= 34000:
                taxable_pct = 0.50
            else:
                taxable_pct = 0.85
        
        result['ss_taxable_percentage'] = round(taxable_pct * 100, 2)
        result['ss_taxable_amount'] = round(ss_benefit * taxable_pct, 2)
        
        return result
    
    def _calculate_income_analysis(
        self,
        portfolio_value: float,
        annual_expenses: float,
        current_age: int
    ) -> Dict[str, Any]:
        """Calculate income and portfolio sustainability metrics."""
        result = {}
        
        # Distribution rate
        distribution_rate = (annual_expenses / portfolio_value * 100) if portfolio_value > 0 else 0
        result['distribution_rate'] = round(distribution_rate, 2)
        result['annual_distribution_need'] = round(annual_expenses, 2)
        result['monthly_distribution'] = round(annual_expenses / 12, 2)
        
        # Income years (simplified calculation)
        if annual_expenses > 0:
            # Assuming 3% growth and 3% inflation cancel out
            income_years = portfolio_value / annual_expenses
            result['income_years'] = round(income_years, 1)
        
        # Portfolio sustainability score (0-100)
        # Based on distribution rate: <3% = 100, 3-4% = 90, 4-5% = 75, 5-6% = 50, >6% = 25
        if distribution_rate <= 3:
            score = 100
        elif distribution_rate <= 4:
            score = 90
        elif distribution_rate <= 5:
            score = 75
        elif distribution_rate <= 6:
            score = 50
        else:
            score = max(25, 100 - (distribution_rate * 10))
        
        result['portfolio_sustainability_score'] = round(score, 0)
        
        return result
    
    def _calculate_irmaa_bracket(self, income: float, filing_status: str = 'married') -> int:
        """Calculate Medicare IRMAA bracket."""
        # Use income from 2 years ago (IRMAA lookback)
        # For simplicity, using current income
        
        for threshold, bracket in self.IRMAA_BRACKETS:
            if income <= threshold:
                return bracket
        
        return 5  # Highest bracket
    
    def _calculate_estate_tax(self, estate_value: float) -> float:
        """Calculate potential estate tax exposure."""
        # 2024 estate tax exemption: $13.61M per person
        exemption = 13610000 * 2  # Assuming married couple
        
        if estate_value <= exemption:
            return 0.0
        
        # 40% tax on amount over exemption
        taxable_amount = estate_value - exemption
        return round(taxable_amount * 0.40, 2)
    
    def _parse_date(self, date_string: Any) -> Optional[date]:
        """Parse date from various formats."""
        if not date_string:
            return None
        
        if isinstance(date_string, date):
            return date_string
        
        if isinstance(date_string, datetime):
            return date_string.date()
        
        try:
            # Try common date formats
            for fmt in ['%Y-%m-%d', '%m/%d/%Y', '%Y/%m/%d', '%d-%m-%Y']:
                try:
                    return datetime.strptime(str(date_string), fmt).date()
                except ValueError:
                    continue
        except Exception as e:
            logger.warning(f"Could not parse date: {date_string}")
        
        return None
    
    def _to_decimal(self, value: Any) -> Decimal:
        """Convert value to Decimal for accurate financial calculations."""
        if not value:
            return Decimal('0')
        
        try:
            if isinstance(value, str):
                # Remove currency symbols and commas
                value = value.replace('$', '').replace(',', '')
            return Decimal(str(value))
        except:
            return Decimal('0')


# Singleton instance
computed_fields_calculator = ComputedFieldsCalculator()