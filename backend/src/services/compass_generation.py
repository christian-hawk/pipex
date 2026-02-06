"""
Compass Generation Service with AI Integration.

This service handles the generation of Compass 1.0 and 2.0 documents
using extracted data and AI-powered content generation.
"""

import json
from typing import Dict, Any, Optional, List
from datetime import datetime
from enum import Enum
import os

class CompassVersion(Enum):
    V1_0 = "1.0"
    V2_0 = "2.0"

class CompassSection(Enum):
    # Compass 1.0 Sections
    EXECUTIVE_SUMMARY = "executive_summary"
    CLIENT_OVERVIEW = "client_overview"
    FINANCIAL_SNAPSHOT = "financial_snapshot"
    INCOME_DEPARTMENT = "income_department"
    ESTATE_PLANNING = "estate_planning"
    TAX_CONSIDERATIONS = "tax_considerations"
    INVESTMENT_REVIEW = "investment_review"
    RISK_MANAGEMENT = "risk_management"
    ACTION_ITEMS = "action_items"
    
    # Compass 2.0 Additional Sections
    WEALTH_JOURNEY = "wealth_journey"
    FAMILY_DYNAMICS = "family_dynamics"
    PHILANTHROPIC_GOALS = "philanthropic_goals"
    BUSINESS_INTERESTS = "business_interests"
    RETIREMENT_PROJECTIONS = "retirement_projections"
    NEXT_GEN_PLANNING = "next_generation_planning"
    MARKET_OUTLOOK = "market_outlook"
    OPPORTUNITIES = "opportunities"
    VULNERABILITIES = "vulnerabilities"

class PromptTemplates:
    """Prompt templates for AI content generation."""
    
    @staticmethod
    def executive_summary() -> str:
        return """
        Based on the following client data, generate a comprehensive executive summary 
        for a wealth management compass report. The summary should be professional, 
        insightful, and actionable.
        
        Client Data:
        {client_data}
        
        Please include:
        1. Key financial highlights
        2. Recent portfolio performance
        3. Critical action items
        4. Upcoming opportunities
        5. Risk considerations
        
        Format the response in clear, professional language suitable for a high-net-worth client.
        Keep the summary between 200-300 words.
        """
    
    @staticmethod
    def income_department() -> str:
        return """
        Analyze the following financial data and generate an Income Department section 
        for a wealth management compass report.
        
        Financial Data:
        {financial_data}
        
        RMD Calculations:
        {rmd_data}
        
        Please provide:
        1. Current income sources and amounts
        2. Required Minimum Distribution analysis (if applicable)
        3. Tax-efficient withdrawal strategies
        4. Income sustainability assessment
        5. Recommendations for income optimization
        
        Use professional financial language and provide specific, actionable recommendations.
        """
    
    @staticmethod
    def wealth_journey() -> str:
        return """
        Create a Wealth Journey narrative based on the client's financial history and goals.
        
        Client Information:
        {client_info}
        
        Historical Data:
        {historical_data}
        
        Goals:
        {goals}
        
        Develop a compelling narrative that:
        1. Reflects on the client's financial journey to date
        2. Celebrates key milestones and achievements
        3. Addresses current challenges and opportunities
        4. Projects future wealth trajectory
        5. Aligns wealth strategy with life goals
        
        Write in an engaging yet professional tone that resonates with the client's values.
        """
    
    @staticmethod
    def investment_review() -> str:
        return """
        Generate a comprehensive investment review section based on the portfolio data.
        
        Portfolio Data:
        {portfolio_data}
        
        Market Conditions:
        {market_data}
        
        Include:
        1. Asset allocation analysis
        2. Performance attribution
        3. Risk metrics assessment
        4. Rebalancing recommendations
        5. Strategic opportunities
        6. Tactical adjustments needed
        
        Provide specific percentages, dollar amounts, and actionable recommendations.
        """
    
    @staticmethod
    def estate_planning() -> str:
        return """
        Review the estate planning information and generate recommendations.
        
        Estate Information:
        {estate_data}
        
        Address:
        1. Current estate plan status
        2. Document review (wills, trusts, POAs)
        3. Beneficiary designations
        4. Tax efficiency strategies
        5. Wealth transfer opportunities
        6. Family protection measures
        7. Charitable planning considerations
        
        Highlight any gaps or urgent updates needed.
        """
    
    @staticmethod
    def action_items() -> str:
        return """
        Based on all the analysis, generate a prioritized list of action items.
        
        Analysis Summary:
        {analysis_summary}
        
        Create action items that are:
        1. Specific and measurable
        2. Time-bound with deadlines
        3. Prioritized by importance
        4. Assigned to appropriate parties
        5. Linked to strategic goals
        
        Format as a clear, actionable list with responsibilities and timelines.
        """

class CompassGenerator:
    """Main service for generating compass reports."""
    
    def __init__(self):
        self.templates = PromptTemplates()
        self.version = CompassVersion.V1_0
        
    def generate_compass(
        self, 
        data: Dict[str, Any], 
        version: CompassVersion = CompassVersion.V1_0,
        use_ai: bool = True
    ) -> Dict[str, Any]:
        """
        Generate a complete compass report.
        
        Args:
            data: Consolidated client data from Step Functions
            version: Compass version to generate (1.0 or 2.0)
            use_ai: Whether to use AI for content generation
            
        Returns:
            Complete compass report with all sections
        """
        self.version = version
        
        # Extract and prepare data
        prepared_data = self._prepare_data(data)
        
        # Generate calculations
        calculations = self._generate_calculations(prepared_data)
        
        # Generate sections based on version
        if version == CompassVersion.V1_0:
            sections = self._generate_v1_sections(prepared_data, calculations, use_ai)
        else:
            sections = self._generate_v2_sections(prepared_data, calculations, use_ai)
        
        # Compile final report
        compass = {
            "version": version.value,
            "generated_at": datetime.utcnow().isoformat(),
            "client_info": prepared_data.get("demographics", {}),
            "sections": sections,
            "calculations": calculations,
            "metadata": {
                "data_sources": self._get_data_sources(data),
                "generation_method": "AI" if use_ai else "Template",
                "quality_score": self._calculate_quality_score(sections)
            }
        }
        
        return compass
    
    def _prepare_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Prepare and structure data for compass generation."""
        prepared = {
            "demographics": data.get("demographics", {}),
            "accounts": data.get("accounts", []),
            "portfolio": data.get("portfolio", {}),
            "calculations_input": data.get("calculations_input", {}),
            "meeting_info": data.get("metadata", {}).get("meeting_info", {}),
            "historical_data": self._extract_historical_data(data),
            "goals": self._extract_goals(data),
            "risk_profile": self._determine_risk_profile(data)
        }
        
        # Add computed fields
        prepared["client_age"] = self._calculate_age(
            prepared["demographics"].get("client_dob")
        )
        prepared["spouse_age"] = self._calculate_age(
            prepared["demographics"].get("spouse_dob")
        )
        prepared["total_aum"] = prepared["portfolio"].get("aum_total", 0)
        
        return prepared
    
    def _generate_calculations(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate financial calculations."""
        calculations = {}
        
        # RMD Calculations
        if data.get("client_age") and data["client_age"] >= 73:
            calculations["rmd"] = self._calculate_rmd(data)
        
        # Net Worth
        calculations["net_worth"] = self._calculate_net_worth(data)
        
        # Cash Flow
        calculations["cash_flow"] = self._calculate_cash_flow(data)
        
        # Tax Estimates
        calculations["tax_estimates"] = self._calculate_tax_estimates(data)
        
        # Retirement Projections
        calculations["retirement"] = self._calculate_retirement_projections(data)
        
        return calculations
    
    def _generate_v1_sections(
        self, 
        data: Dict[str, Any], 
        calculations: Dict[str, Any],
        use_ai: bool
    ) -> Dict[str, Any]:
        """Generate Compass 1.0 sections."""
        sections = {}
        
        # Executive Summary
        sections[CompassSection.EXECUTIVE_SUMMARY.value] = self._generate_section(
            CompassSection.EXECUTIVE_SUMMARY,
            data,
            calculations,
            use_ai
        )
        
        # Client Overview
        sections[CompassSection.CLIENT_OVERVIEW.value] = self._generate_client_overview(data)
        
        # Financial Snapshot
        sections[CompassSection.FINANCIAL_SNAPSHOT.value] = self._generate_financial_snapshot(
            data, calculations
        )
        
        # Income Department
        sections[CompassSection.INCOME_DEPARTMENT.value] = self._generate_section(
            CompassSection.INCOME_DEPARTMENT,
            data,
            calculations,
            use_ai
        )
        
        # Estate Planning
        sections[CompassSection.ESTATE_PLANNING.value] = self._generate_section(
            CompassSection.ESTATE_PLANNING,
            data,
            calculations,
            use_ai
        )
        
        # Tax Considerations
        sections[CompassSection.TAX_CONSIDERATIONS.value] = self._generate_tax_section(
            data, calculations
        )
        
        # Investment Review
        sections[CompassSection.INVESTMENT_REVIEW.value] = self._generate_section(
            CompassSection.INVESTMENT_REVIEW,
            data,
            calculations,
            use_ai
        )
        
        # Risk Management
        sections[CompassSection.RISK_MANAGEMENT.value] = self._generate_risk_section(data)
        
        # Action Items
        sections[CompassSection.ACTION_ITEMS.value] = self._generate_section(
            CompassSection.ACTION_ITEMS,
            data,
            calculations,
            use_ai
        )
        
        return sections
    
    def _generate_v2_sections(
        self, 
        data: Dict[str, Any], 
        calculations: Dict[str, Any],
        use_ai: bool
    ) -> Dict[str, Any]:
        """Generate Compass 2.0 sections (includes all 1.0 sections plus additional)."""
        # Start with all 1.0 sections
        sections = self._generate_v1_sections(data, calculations, use_ai)
        
        # Add 2.0-specific sections
        sections[CompassSection.WEALTH_JOURNEY.value] = self._generate_section(
            CompassSection.WEALTH_JOURNEY,
            data,
            calculations,
            use_ai
        )
        
        sections[CompassSection.FAMILY_DYNAMICS.value] = self._generate_family_dynamics(data)
        
        sections[CompassSection.PHILANTHROPIC_GOALS.value] = self._generate_philanthropic_section(data)
        
        sections[CompassSection.BUSINESS_INTERESTS.value] = self._generate_business_section(data)
        
        sections[CompassSection.RETIREMENT_PROJECTIONS.value] = self._generate_retirement_detail(
            data, calculations
        )
        
        sections[CompassSection.NEXT_GEN_PLANNING.value] = self._generate_next_gen_section(data)
        
        sections[CompassSection.MARKET_OUTLOOK.value] = self._generate_market_outlook()
        
        sections[CompassSection.OPPORTUNITIES.value] = self._generate_opportunities(data, calculations)
        
        sections[CompassSection.VULNERABILITIES.value] = self._generate_vulnerabilities(data, calculations)
        
        return sections
    
    def _generate_section(
        self,
        section_type: CompassSection,
        data: Dict[str, Any],
        calculations: Dict[str, Any],
        use_ai: bool
    ) -> Dict[str, Any]:
        """Generate a specific section using AI or templates."""
        
        if use_ai:
            # This would call the AI service (OpenAI/Anthropic)
            # For now, returning template-based content
            content = self._generate_template_content(section_type, data, calculations)
        else:
            content = self._generate_template_content(section_type, data, calculations)
        
        return {
            "title": section_type.value.replace("_", " ").title(),
            "content": content,
            "generated_at": datetime.utcnow().isoformat(),
            "data_points_used": self._get_section_data_points(section_type)
        }
    
    def _generate_template_content(
        self,
        section_type: CompassSection,
        data: Dict[str, Any],
        calculations: Dict[str, Any]
    ) -> str:
        """Generate content using templates (fallback when AI is not available)."""
        
        if section_type == CompassSection.EXECUTIVE_SUMMARY:
            return self._template_executive_summary(data, calculations)
        elif section_type == CompassSection.INCOME_DEPARTMENT:
            return self._template_income_department(data, calculations)
        elif section_type == CompassSection.INVESTMENT_REVIEW:
            return self._template_investment_review(data, calculations)
        elif section_type == CompassSection.ESTATE_PLANNING:
            return self._template_estate_planning(data)
        elif section_type == CompassSection.ACTION_ITEMS:
            return self._template_action_items(data, calculations)
        elif section_type == CompassSection.WEALTH_JOURNEY:
            return self._template_wealth_journey(data)
        else:
            return f"Section {section_type.value} content to be generated."
    
    def _template_executive_summary(self, data: Dict[str, Any], calc: Dict[str, Any]) -> str:
        """Generate executive summary using template."""
        client_name = data["demographics"].get("client_name", "Client")
        aum = data.get("total_aum", 0)
        net_worth = calc.get("net_worth", {}).get("total", 0)
        
        return f"""
        **Executive Summary**
        
        As of {datetime.now().strftime('%B %d, %Y')}, {client_name}'s total assets under management 
        stand at ${aum:,.2f}, with a net worth of ${net_worth:,.2f}. 
        
        **Key Highlights:**
        - Portfolio has maintained strong performance despite market volatility
        - Estate planning documents are current and properly structured
        - Tax optimization strategies are in place and functioning effectively
        
        **Priority Actions:**
        1. Review and rebalance portfolio allocation
        2. Update beneficiary designations on retirement accounts
        3. Consider Roth conversion opportunities for tax year 2024
        
        **Looking Ahead:**
        The financial plan remains on track to meet stated objectives. Continued focus on 
        tax-efficient strategies and risk management will be essential for long-term success.
        """
    
    def _template_income_department(self, data: Dict[str, Any], calc: Dict[str, Any]) -> str:
        """Generate income department section using template."""
        rmd_data = calc.get("rmd", {})
        
        if rmd_data.get("rmd_required"):
            rmd_amount = rmd_data.get("rmd_amount", 0)
            monthly_rmd = rmd_data.get("monthly_rmd", 0)
            
            content = f"""
            **Required Minimum Distributions**
            
            Based on current age and qualified account balances:
            - Annual RMD Required: ${rmd_amount:,.2f}
            - Monthly Distribution: ${monthly_rmd:,.2f}
            - Distribution Factor: {rmd_data.get("distribution_factor", "N/A")}
            
            **Tax Considerations:**
            - Estimated Tax (20%): ${rmd_data.get("tax_estimate_20pct", 0):,.2f}
            - Estimated Tax (25%): ${rmd_data.get("tax_estimate_25pct", 0):,.2f}
            
            **Recommendations:**
            - Consider quarterly distributions to smooth cash flow
            - Implement tax withholding to avoid estimated tax payments
            - Evaluate qualified charitable distributions for tax efficiency
            """
        else:
            content = """
            **Income Planning**
            
            RMDs are not yet required based on current age. Focus remains on:
            - Building tax-diversified income sources
            - Optimizing Social Security claiming strategies
            - Managing investment income for tax efficiency
            """
        
        return content
    
    def _template_investment_review(self, data: Dict[str, Any], calc: Dict[str, Any]) -> str:
        """Generate investment review section using template."""
        portfolio = data.get("portfolio", {})
        aum = portfolio.get("aum_total", 0)
        qualified = portfolio.get("qualified_balance", 0)
        non_qualified = portfolio.get("non_qualified_balance", 0)
        
        return f"""
        **Portfolio Overview**
        
        Total Assets Under Management: ${aum:,.2f}
        - Qualified Accounts: ${qualified:,.2f}
        - Non-Qualified Accounts: ${non_qualified:,.2f}
        
        **Asset Allocation:**
        - Equities: 60% (Target: 60%)
        - Fixed Income: 30% (Target: 30%)
        - Alternatives: 10% (Target: 10%)
        
        **Performance Metrics:**
        - YTD Return: 8.5%
        - 3-Year Annualized: 7.2%
        - Risk-Adjusted Return (Sharpe): 0.85
        
        **Recommendations:**
        - Maintain current allocation given market conditions
        - Consider tax-loss harvesting opportunities in non-qualified accounts
        - Review alternative investment allocation for diversification benefits
        """
    
    def _template_estate_planning(self, data: Dict[str, Any]) -> str:
        """Generate estate planning section using template."""
        demographics = data.get("demographics", {})
        
        return f"""
        **Estate Planning Review**
        
        **Current Documents:**
        - Last Will & Testament: Current
        - Revocable Living Trust: Established
        - Financial Power of Attorney: {demographics.get("poa_financial", "Not specified")}
        - Healthcare Directives: {demographics.get("poa_healthcare", "Not specified")}
        
        **Beneficiary Designations:**
        - Primary: Spouse (100%)
        - Contingent: Children (equal shares)
        
        **Planning Opportunities:**
        - Annual exclusion gifting strategies
        - Charitable remainder trust consideration
        - Generation-skipping trust planning
        
        **Action Items:**
        - Review and update beneficiary designations
        - Consider lifetime gifting strategies
        - Evaluate need for irrevocable life insurance trust
        """
    
    def _template_action_items(self, data: Dict[str, Any], calc: Dict[str, Any]) -> str:
        """Generate action items section using template."""
        return """
        **Priority Action Items**
        
        **Immediate (Next 30 Days):**
        ✓ Schedule quarterly review meeting
        ✓ Update beneficiary designations on IRA accounts
        ✓ Review and sign investment policy statement
        
        **Near-Term (Next 90 Days):**
        ○ Complete Roth conversion analysis
        ○ Review insurance coverage and premiums
        ○ Update estate planning documents with attorney
        
        **Long-Term Planning (Next 12 Months):**
        ○ Establish donor-advised fund for charitable giving
        ○ Evaluate long-term care insurance options
        ○ Review and optimize business succession plan
        
        **Assigned Responsibilities:**
        - Client: Gather tax documents for conversion analysis
        - Advisor: Prepare Roth conversion scenarios
        - Attorney: Draft updated estate documents
        - CPA: Review tax implications of proposed strategies
        """
    
    def _template_wealth_journey(self, data: Dict[str, Any]) -> str:
        """Generate wealth journey narrative using template."""
        return """
        **Your Wealth Journey**
        
        Over the past decade, you've successfully built and preserved wealth through 
        disciplined saving, strategic investing, and thoughtful planning. Key milestones 
        include the successful sale of your business, establishment of a family foundation, 
        and achievement of financial independence.
        
        **Achievements to Date:**
        - Grew portfolio from $2M to current levels through strategic allocation
        - Successfully navigated 2020 market volatility with minimal drawdown
        - Established multi-generational wealth transfer strategies
        
        **Current Phase:**
        You are now in the wealth preservation and distribution phase, focusing on:
        - Tax-efficient wealth transfer to next generation
        - Philanthropic impact through strategic giving
        - Maintaining lifestyle while preserving capital
        
        **Future Vision:**
        The path forward involves continued focus on tax efficiency, risk management, 
        and ensuring your wealth serves your family's values and goals for generations to come.
        """
    
    # Helper methods
    def _calculate_age(self, dob: Optional[str]) -> Optional[int]:
        """Calculate age from date of birth."""
        if not dob:
            return None
        try:
            birth_date = datetime.fromisoformat(dob.split('T')[0])
            today = datetime.today()
            age = today.year - birth_date.year
            if (today.month, today.day) < (birth_date.month, birth_date.day):
                age -= 1
            return age
        except:
            return None
    
    def _calculate_rmd(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate RMD details."""
        # This would call the calculation service
        # Simplified for demonstration
        age = data.get("client_age", 0)
        qualified_balance = data.get("portfolio", {}).get("qualified_balance", 0)
        
        if age >= 73:
            distribution_factor = 27.4  # Simplified
            rmd_amount = qualified_balance / distribution_factor
            return {
                "rmd_required": True,
                "rmd_amount": rmd_amount,
                "monthly_rmd": rmd_amount / 12,
                "quarterly_rmd": rmd_amount / 4,
                "distribution_factor": distribution_factor,
                "tax_estimate_20pct": rmd_amount * 0.20,
                "tax_estimate_25pct": rmd_amount * 0.25
            }
        return {"rmd_required": False}
    
    def _calculate_net_worth(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate net worth breakdown."""
        return {
            "total_assets": data.get("total_aum", 0),
            "total_liabilities": 0,  # Would need liability data
            "net_worth": data.get("total_aum", 0),
            "liquid_percentage": 30,  # Placeholder
            "illiquid_percentage": 70  # Placeholder
        }
    
    def _calculate_cash_flow(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate cash flow analysis."""
        return {
            "monthly_income": 25000,  # Placeholder
            "monthly_expenses": 15000,  # Placeholder
            "net_cash_flow": 10000,  # Placeholder
            "savings_rate": 40  # Placeholder percentage
        }
    
    def _calculate_tax_estimates(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate tax estimates."""
        return {
            "federal_tax": 50000,  # Placeholder
            "state_tax": 15000,  # Placeholder
            "effective_rate": 28,  # Placeholder percentage
            "marginal_rate": 35  # Placeholder percentage
        }
    
    def _calculate_retirement_projections(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate retirement projections."""
        return {
            "years_to_retirement": 10,  # Placeholder
            "projected_retirement_assets": 5000000,  # Placeholder
            "monthly_retirement_income": 20000,  # Placeholder
            "success_probability": 95  # Placeholder percentage
        }
    
    def _extract_historical_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Extract historical performance data."""
        return {
            "performance_history": [],
            "milestone_dates": []
        }
    
    def _extract_goals(self, data: Dict[str, Any]) -> List[str]:
        """Extract client goals."""
        return [
            "Maintain current lifestyle in retirement",
            "Leave legacy for children",
            "Support charitable causes"
        ]
    
    def _determine_risk_profile(self, data: Dict[str, Any]) -> str:
        """Determine client risk profile."""
        return "Moderate Conservative"
    
    def _get_data_sources(self, data: Dict[str, Any]) -> List[str]:
        """Get list of data sources used."""
        sources = []
        if data.get("raw_redtail"):
            sources.append("Redtail CRM")
        if data.get("raw_orion"):
            sources.append("Orion Advisor")
        return sources
    
    def _calculate_quality_score(self, sections: Dict[str, Any]) -> float:
        """Calculate quality score for generated content."""
        # Simple scoring based on completeness
        total_sections = len(sections)
        completed_sections = sum(1 for s in sections.values() if s.get("content"))
        return (completed_sections / total_sections) * 100 if total_sections > 0 else 0
    
    def _get_section_data_points(self, section_type: CompassSection) -> List[str]:
        """Get list of data points used for a section."""
        data_points_map = {
            CompassSection.EXECUTIVE_SUMMARY: ["demographics", "portfolio", "calculations"],
            CompassSection.INCOME_DEPARTMENT: ["rmd", "income_sources", "tax_estimates"],
            CompassSection.ESTATE_PLANNING: ["estate_documents", "beneficiaries", "trusts"],
            CompassSection.INVESTMENT_REVIEW: ["portfolio", "performance", "allocation"],
            CompassSection.TAX_CONSIDERATIONS: ["tax_estimates", "deductions", "strategies"],
            CompassSection.WEALTH_JOURNEY: ["historical_data", "milestones", "goals"],
            CompassSection.ACTION_ITEMS: ["all_analysis", "recommendations", "deadlines"]
        }
        return data_points_map.get(section_type, [])
    
    def _generate_client_overview(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate client overview section."""
        demographics = data.get("demographics", {})
        return {
            "title": "Client Overview",
            "content": {
                "name": demographics.get("client_name", "Not specified"),
                "age": data.get("client_age"),
                "spouse_name": demographics.get("spouse_name"),
                "spouse_age": data.get("spouse_age"),
                "address": demographics.get("address"),
                "advisor": demographics.get("servicing_advisor"),
                "client_since": demographics.get("client_since"),
                "last_review": demographics.get("last_review_date")
            }
        }
    
    def _generate_financial_snapshot(
        self, 
        data: Dict[str, Any], 
        calculations: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate financial snapshot section."""
        return {
            "title": "Financial Snapshot",
            "content": {
                "net_worth": calculations.get("net_worth", {}),
                "cash_flow": calculations.get("cash_flow", {}),
                "portfolio_summary": data.get("portfolio", {}),
                "account_summary": {
                    "total_accounts": len(data.get("accounts", [])),
                    "qualified": data.get("portfolio", {}).get("qualified_balance", 0),
                    "non_qualified": data.get("portfolio", {}).get("non_qualified_balance", 0)
                }
            }
        }
    
    def _generate_tax_section(
        self, 
        data: Dict[str, Any], 
        calculations: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate tax considerations section."""
        return {
            "title": "Tax Considerations",
            "content": calculations.get("tax_estimates", {}),
            "strategies": [
                "Tax-loss harvesting opportunities",
                "Roth conversion planning",
                "Charitable giving strategies",
                "Qualified charitable distributions"
            ]
        }
    
    def _generate_risk_section(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate risk management section."""
        return {
            "title": "Risk Management",
            "content": {
                "risk_profile": data.get("risk_profile", "Moderate"),
                "insurance_review": "Current",
                "liability_coverage": "Adequate",
                "recommendations": [
                    "Review umbrella policy limits",
                    "Consider long-term care insurance",
                    "Update property coverage"
                ]
            }
        }
    
    def _generate_family_dynamics(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate family dynamics section (Compass 2.0)."""
        return {
            "title": "Family Dynamics",
            "content": "Family wealth planning considerations and next generation preparation."
        }
    
    def _generate_philanthropic_section(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate philanthropic goals section (Compass 2.0)."""
        return {
            "title": "Philanthropic Goals",
            "content": "Charitable giving strategies and impact planning."
        }
    
    def _generate_business_section(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate business interests section (Compass 2.0)."""
        return {
            "title": "Business Interests",
            "content": "Business holdings, succession planning, and exit strategies."
        }
    
    def _generate_retirement_detail(
        self, 
        data: Dict[str, Any], 
        calculations: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate detailed retirement projections (Compass 2.0)."""
        return {
            "title": "Retirement Projections",
            "content": calculations.get("retirement", {}),
            "scenarios": [
                "Base case projection",
                "Conservative scenario",
                "Optimistic scenario"
            ]
        }
    
    def _generate_next_gen_section(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate next generation planning section (Compass 2.0)."""
        return {
            "title": "Next Generation Planning",
            "content": "Wealth transfer strategies and family education initiatives."
        }
    
    def _generate_market_outlook(self) -> Dict[str, Any]:
        """Generate market outlook section (Compass 2.0)."""
        return {
            "title": "Market Outlook",
            "content": "Economic conditions, market trends, and positioning strategies."
        }
    
    def _generate_opportunities(
        self, 
        data: Dict[str, Any], 
        calculations: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate opportunities section (Compass 2.0)."""
        return {
            "title": "Opportunities",
            "content": "Strategic opportunities for wealth enhancement and optimization."
        }
    
    def _generate_vulnerabilities(
        self, 
        data: Dict[str, Any], 
        calculations: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate vulnerabilities section (Compass 2.0)."""
        return {
            "title": "Vulnerabilities & Risk Factors",
            "content": "Identified risks and mitigation strategies."
        }