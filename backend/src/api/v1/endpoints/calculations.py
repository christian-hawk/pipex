"""
Financial calculations API endpoints.

Provides various financial calculation services including:
- RMD calculations
- Tax estimates
- Retirement projections
- Net worth calculations
- Investment growth projections
"""

from typing import Optional, Dict, Any, List
from datetime import datetime, date
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
import math

router = APIRouter(prefix="/calculations", tags=["calculations"])

# IRS Uniform Lifetime Table for RMD
RMD_TABLE = {
    72: 27.4, 73: 26.5, 74: 25.5, 75: 24.6, 76: 23.7,
    77: 22.9, 78: 22.0, 79: 21.1, 80: 20.2, 81: 19.4,
    82: 18.5, 83: 17.7, 84: 16.8, 85: 16.0, 86: 15.2,
    87: 14.4, 88: 13.7, 89: 12.9, 90: 12.2, 91: 11.5,
    92: 10.8, 93: 10.1, 94: 9.5, 95: 8.9
}

# 2024 Federal Tax Brackets (Single)
FEDERAL_TAX_BRACKETS = [
    (11000, 0.10),
    (44725, 0.12),
    (95375, 0.22),
    (182050, 0.24),
    (231250, 0.32),
    (578125, 0.35),
    (float('inf'), 0.37)
]

class RMDRequest(BaseModel):
    client_dob: Optional[str] = Field(None, description="Client date of birth (YYYY-MM-DD)")
    spouse_dob: Optional[str] = Field(None, description="Spouse date of birth (YYYY-MM-DD)")
    qualified_balance: float = Field(..., description="Total qualified account balance")
    current_year: Optional[int] = Field(None, description="Year for calculation (default: current)")

class RMDResponse(BaseModel):
    client_age: Optional[int]
    spouse_age: Optional[int]
    qualified_balance: float
    rmd_required: bool
    rmd_amount: float
    distribution_factor: Optional[float]
    monthly_rmd: float
    quarterly_rmd: float
    tax_estimate_20pct: float
    tax_estimate_25pct: float

class TaxRequest(BaseModel):
    gross_income: float = Field(..., description="Annual gross income")
    filing_status: str = Field("single", description="Filing status: single, married_joint, married_separate, head_of_household")
    state: str = Field("CA", description="State abbreviation")
    deductions: Optional[float] = Field(None, description="Total deductions (uses standard if not provided)")
    withholdings: Optional[float] = Field(0, description="Total tax withholdings")

class TaxResponse(BaseModel):
    gross_income: float
    adjusted_gross_income: float
    standard_deduction: float
    taxable_income: float
    federal_tax: float
    state_tax: float
    fica_tax: float
    total_tax: float
    effective_tax_rate: float
    after_tax_income: float
    estimated_refund: float

class RetirementRequest(BaseModel):
    current_age: int
    retirement_age: int
    current_savings: float
    monthly_contribution: float
    expected_return_rate: float = Field(7.0, description="Expected annual return (%)")
    life_expectancy: int = Field(85, description="Life expectancy age")
    desired_monthly_income: Optional[float] = Field(None, description="Desired monthly retirement income")
    inflation_rate: float = Field(3.0, description="Expected inflation rate (%)")

class RetirementResponse(BaseModel):
    years_to_retirement: int
    projected_value_at_retirement: float
    monthly_retirement_income_4pct_rule: float
    years_of_retirement: int
    required_savings_for_desired_income: Optional[float]
    savings_gap: Optional[float]
    inflation_adjusted_value: float
    suggested_monthly_contribution: Optional[float]

class NetWorthRequest(BaseModel):
    assets: Dict[str, float] = Field(..., description="Asset categories and values")
    liabilities: Dict[str, float] = Field({}, description="Liability categories and values")

class NetWorthResponse(BaseModel):
    total_assets: float
    total_liabilities: float
    net_worth: float
    asset_breakdown: Dict[str, float]
    liability_breakdown: Dict[str, float]
    liquid_assets: float
    investment_assets: float
    retirement_assets: float
    real_estate_assets: float

class InvestmentGrowthRequest(BaseModel):
    initial_investment: float
    monthly_contribution: float
    annual_return: float
    years: int
    compound_frequency: str = Field("monthly", description="Compounding frequency: daily, monthly, quarterly, annually")

class InvestmentGrowthResponse(BaseModel):
    final_value: float
    total_contributions: float
    total_earnings: float
    year_by_year: List[Dict[str, float]]
    effective_annual_return: float

@router.get("/")
async def list_calculations():
    """List all available financial calculations."""
    return {
        "calculations": [
            {
                "name": "rmd",
                "endpoint": "/api/v1/calculations/rmd",
                "method": "POST",
                "description": "Calculate Required Minimum Distribution for retirement accounts",
                "inputs": ["client_dob", "spouse_dob", "qualified_balance"],
                "outputs": ["rmd_amount", "monthly_rmd", "tax_estimates"]
            },
            {
                "name": "tax",
                "endpoint": "/api/v1/calculations/tax",
                "method": "POST",
                "description": "Calculate federal and state tax estimates",
                "inputs": ["gross_income", "filing_status", "state", "deductions"],
                "outputs": ["federal_tax", "state_tax", "effective_rate", "after_tax_income"]
            },
            {
                "name": "retirement",
                "endpoint": "/api/v1/calculations/retirement",
                "method": "POST",
                "description": "Calculate retirement projections and savings requirements",
                "inputs": ["current_age", "retirement_age", "current_savings", "monthly_contribution"],
                "outputs": ["projected_value", "monthly_income", "savings_gap"]
            },
            {
                "name": "networth",
                "endpoint": "/api/v1/calculations/networth",
                "method": "POST",
                "description": "Calculate net worth and asset allocation",
                "inputs": ["assets", "liabilities"],
                "outputs": ["net_worth", "asset_breakdown", "liquid_assets"]
            },
            {
                "name": "investment-growth",
                "endpoint": "/api/v1/calculations/investment-growth",
                "method": "POST",
                "description": "Calculate investment growth projections",
                "inputs": ["initial_investment", "monthly_contribution", "annual_return", "years"],
                "outputs": ["final_value", "total_earnings", "year_by_year"]
            }
        ],
        "version": "1.0",
        "status": "available"
    }

@router.post("/rmd", response_model=RMDResponse)
async def calculate_rmd(request: RMDRequest) -> RMDResponse:
    """Calculate Required Minimum Distribution (RMD) for retirement accounts."""
    
    # Calculate ages
    client_age = calculate_age(request.client_dob) if request.client_dob else None
    spouse_age = calculate_age(request.spouse_dob) if request.spouse_dob else None
    
    # RMD calculations
    rmd_required = client_age >= 73 if client_age else False
    rmd_amount = 0
    distribution_factor = None
    
    if rmd_required and request.qualified_balance > 0:
        distribution_factor = get_distribution_factor(client_age)
        if distribution_factor:
            rmd_amount = request.qualified_balance / distribution_factor
    
    # Calculate distributions and tax estimates
    monthly_rmd = rmd_amount / 12 if rmd_amount > 0 else 0
    quarterly_rmd = rmd_amount / 4 if rmd_amount > 0 else 0
    tax_20pct = rmd_amount * 0.20 if rmd_amount > 0 else 0
    tax_25pct = rmd_amount * 0.25 if rmd_amount > 0 else 0
    
    return RMDResponse(
        client_age=client_age,
        spouse_age=spouse_age,
        qualified_balance=request.qualified_balance,
        rmd_required=rmd_required,
        rmd_amount=round(rmd_amount, 2),
        distribution_factor=distribution_factor,
        monthly_rmd=round(monthly_rmd, 2),
        quarterly_rmd=round(quarterly_rmd, 2),
        tax_estimate_20pct=round(tax_20pct, 2),
        tax_estimate_25pct=round(tax_25pct, 2)
    )

@router.post("/tax", response_model=TaxResponse)
async def calculate_tax(request: TaxRequest) -> TaxResponse:
    """Calculate federal and state tax estimates."""
    
    # Get standard deduction based on filing status
    standard_deductions = {
        "single": 14600,
        "married_joint": 29200,
        "married_separate": 14600,
        "head_of_household": 21900
    }
    
    standard_deduction = standard_deductions.get(request.filing_status, 14600)
    actual_deduction = request.deductions if request.deductions else standard_deduction
    
    # Calculate AGI and taxable income
    adjusted_gross_income = request.gross_income  # Simplified
    taxable_income = max(0, adjusted_gross_income - actual_deduction)
    
    # Calculate federal tax
    federal_tax = calculate_federal_tax(taxable_income, request.filing_status)
    
    # Calculate state tax (simplified)
    state_tax = calculate_state_tax(request.gross_income, request.state)
    
    # Calculate FICA (Social Security + Medicare)
    fica_tax = min(request.gross_income, 168600) * 0.062  # SS on wage base
    fica_tax += request.gross_income * 0.0145  # Medicare on all income
    if request.gross_income > 200000:  # Additional Medicare
        fica_tax += (request.gross_income - 200000) * 0.009
    
    total_tax = federal_tax + state_tax + fica_tax
    effective_rate = (total_tax / request.gross_income * 100) if request.gross_income > 0 else 0
    after_tax = request.gross_income - total_tax
    refund = request.withholdings - total_tax if request.withholdings else 0
    
    return TaxResponse(
        gross_income=request.gross_income,
        adjusted_gross_income=adjusted_gross_income,
        standard_deduction=standard_deduction,
        taxable_income=taxable_income,
        federal_tax=round(federal_tax, 2),
        state_tax=round(state_tax, 2),
        fica_tax=round(fica_tax, 2),
        total_tax=round(total_tax, 2),
        effective_tax_rate=round(effective_rate, 2),
        after_tax_income=round(after_tax, 2),
        estimated_refund=round(refund, 2)
    )

@router.post("/retirement", response_model=RetirementResponse)
async def calculate_retirement(request: RetirementRequest) -> RetirementResponse:
    """Calculate retirement projections and requirements."""
    
    years_to_retirement = request.retirement_age - request.current_age
    months_to_retirement = years_to_retirement * 12
    monthly_return = request.expected_return_rate / 100 / 12
    
    # Calculate future value of current savings
    fv_current = request.current_savings * ((1 + monthly_return) ** months_to_retirement)
    
    # Calculate future value of monthly contributions
    if monthly_return > 0:
        fv_contributions = request.monthly_contribution * (
            ((1 + monthly_return) ** months_to_retirement - 1) / monthly_return
        )
    else:
        fv_contributions = request.monthly_contribution * months_to_retirement
    
    projected_value = fv_current + fv_contributions
    
    # Apply 4% withdrawal rule
    annual_income_4pct = projected_value * 0.04
    monthly_income_4pct = annual_income_4pct / 12
    
    # Calculate inflation adjustment
    inflation_adjusted = projected_value / ((1 + request.inflation_rate / 100) ** years_to_retirement)
    
    years_of_retirement = request.life_expectancy - request.retirement_age
    
    # Calculate requirements for desired income
    required_savings = None
    savings_gap = None
    suggested_contribution = None
    
    if request.desired_monthly_income:
        # Using 4% rule: need 25x annual income
        required_savings = request.desired_monthly_income * 12 * 25
        savings_gap = required_savings - projected_value
        
        if savings_gap > 0 and months_to_retirement > 0:
            # Calculate required monthly contribution to close gap
            if monthly_return > 0:
                suggested_contribution = (savings_gap * monthly_return) / (
                    (1 + monthly_return) ** months_to_retirement - 1
                )
            else:
                suggested_contribution = savings_gap / months_to_retirement
    
    return RetirementResponse(
        years_to_retirement=years_to_retirement,
        projected_value_at_retirement=round(projected_value, 2),
        monthly_retirement_income_4pct_rule=round(monthly_income_4pct, 2),
        years_of_retirement=years_of_retirement,
        required_savings_for_desired_income=round(required_savings, 2) if required_savings else None,
        savings_gap=round(savings_gap, 2) if savings_gap else None,
        inflation_adjusted_value=round(inflation_adjusted, 2),
        suggested_monthly_contribution=round(suggested_contribution, 2) if suggested_contribution else None
    )

@router.post("/networth", response_model=NetWorthResponse)
async def calculate_networth(request: NetWorthRequest) -> NetWorthResponse:
    """Calculate net worth and asset allocation."""
    
    # Categorize assets
    liquid_assets = sum(v for k, v in request.assets.items() 
                       if any(term in k.lower() for term in ['cash', 'checking', 'savings', 'money market']))
    
    investment_assets = sum(v for k, v in request.assets.items()
                           if any(term in k.lower() for term in ['investment', 'stock', 'bond', 'mutual', 'etf', 'brokerage']))
    
    retirement_assets = sum(v for k, v in request.assets.items()
                          if any(term in k.lower() for term in ['401k', 'ira', 'retirement', 'pension', '403b', 'roth']))
    
    real_estate_assets = sum(v for k, v in request.assets.items()
                            if any(term in k.lower() for term in ['home', 'house', 'property', 'real estate', 'condo']))
    
    total_assets = sum(request.assets.values())
    total_liabilities = sum(request.liabilities.values())
    net_worth = total_assets - total_liabilities
    
    return NetWorthResponse(
        total_assets=round(total_assets, 2),
        total_liabilities=round(total_liabilities, 2),
        net_worth=round(net_worth, 2),
        asset_breakdown=request.assets,
        liability_breakdown=request.liabilities,
        liquid_assets=round(liquid_assets, 2),
        investment_assets=round(investment_assets, 2),
        retirement_assets=round(retirement_assets, 2),
        real_estate_assets=round(real_estate_assets, 2)
    )

@router.post("/investment-growth", response_model=InvestmentGrowthResponse)
async def calculate_investment_growth(request: InvestmentGrowthRequest) -> InvestmentGrowthResponse:
    """Calculate investment growth projections."""
    
    # Determine compound frequency
    frequencies = {
        "daily": 365,
        "monthly": 12,
        "quarterly": 4,
        "annually": 1
    }
    
    n = frequencies.get(request.compound_frequency, 12)
    rate = request.annual_return / 100
    
    # Calculate year by year growth
    year_by_year = []
    current_value = request.initial_investment
    total_contributions = request.initial_investment
    
    for year in range(1, request.years + 1):
        # Add contributions and calculate growth for the year
        for period in range(n if request.compound_frequency == "monthly" else 12):
            current_value = current_value * (1 + rate/n)
            if request.compound_frequency == "monthly" or period == 0:
                current_value += request.monthly_contribution
                total_contributions += request.monthly_contribution
        
        year_by_year.append({
            "year": year,
            "value": round(current_value, 2),
            "contributions": round(total_contributions, 2),
            "earnings": round(current_value - total_contributions, 2)
        })
    
    final_value = current_value
    total_earnings = final_value - total_contributions
    
    # Calculate effective annual return
    if total_contributions > 0 and request.years > 0:
        effective_return = ((final_value / total_contributions) ** (1/request.years) - 1) * 100
    else:
        effective_return = 0
    
    return InvestmentGrowthResponse(
        final_value=round(final_value, 2),
        total_contributions=round(total_contributions, 2),
        total_earnings=round(total_earnings, 2),
        year_by_year=year_by_year,
        effective_annual_return=round(effective_return, 2)
    )

# Helper functions
def calculate_age(date_of_birth: str) -> Optional[int]:
    """Calculate age from date of birth string."""
    try:
        if not date_of_birth:
            return None
        
        if 'T' in date_of_birth:
            dob = datetime.fromisoformat(date_of_birth.split('T')[0])
        else:
            dob = datetime.strptime(date_of_birth, '%Y-%m-%d')
        
        today = datetime.today()
        age = today.year - dob.year
        
        if (today.month, today.day) < (dob.month, dob.day):
            age -= 1
        
        return age
    except Exception:
        return None

def get_distribution_factor(age: int) -> Optional[float]:
    """Get RMD distribution factor based on age."""
    if age < 72:
        return None
    elif age > 95:
        return 8.5  # Conservative estimate for ages above 95
    else:
        return RMD_TABLE.get(age)

def calculate_federal_tax(taxable_income: float, filing_status: str) -> float:
    """Calculate federal income tax."""
    if taxable_income <= 0:
        return 0
    
    tax = 0
    prev_bracket = 0
    
    for bracket_limit, rate in FEDERAL_TAX_BRACKETS:
        if taxable_income <= prev_bracket:
            break
        
        taxable_in_bracket = min(taxable_income, bracket_limit) - prev_bracket
        tax += taxable_in_bracket * rate
        prev_bracket = bracket_limit
    
    return tax

def calculate_state_tax(income: float, state: str) -> float:
    """Calculate state income tax (simplified)."""
    state_rates = {
        "CA": 0.093,  # California average
        "NY": 0.0685,  # New York
        "TX": 0,  # No state income tax
        "FL": 0,  # No state income tax
        "WA": 0,  # No state income tax
        "NV": 0,  # No state income tax
        "IL": 0.0495,  # Illinois flat tax
        "MA": 0.05,  # Massachusetts flat tax
        "CO": 0.044,  # Colorado flat tax
        "PA": 0.0307,  # Pennsylvania flat tax
    }
    
    rate = state_rates.get(state, 0.05)  # Default 5% for unknown states
    return income * rate