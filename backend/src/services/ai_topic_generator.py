"""
AI-powered Topic Generation Service.

Generates intelligent meeting topics based on client data, financial situation,
and wealth management best practices.
"""

import json
from typing import Dict, Any, List, Optional
from datetime import datetime, date
from enum import Enum
import random

class TopicDepartment(Enum):
    """Topic departments for wealth management."""
    GROWTH = "growth"
    INCOME = "income"
    ESTATE = "estate"
    TAX = "tax"
    RISK = "risk"
    PHILANTHROPY = "philanthropy"
    BUSINESS = "business"
    FAMILY = "family"

class TopicPriority(Enum):
    """Priority levels for topics."""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFORMATIONAL = "informational"

class AITopicGenerator:
    """
    AI-powered topic generator for wealth management meetings.
    
    This service generates intelligent, contextual meeting topics based on:
    - Client demographics and financial data
    - Market conditions and economic factors
    - Regulatory changes and compliance requirements
    - Life events and family dynamics
    - Strategic opportunities and risks
    """
    
    def __init__(self, provider: str = "openai"):
        """
        Initialize the AI topic generator.
        
        Args:
            provider: AI provider to use ("openai", "anthropic", "gemini", or "template")
        """
        self.provider = provider
        self.current_year = datetime.now().year
        self.current_month = datetime.now().month
        
    def generate_topics(
        self,
        client_data: Dict[str, Any],
        calculations: Dict[str, Any],
        meeting_context: Optional[Dict[str, Any]] = None,
        num_topics: int = 5,
        departments: Optional[List[TopicDepartment]] = None
    ) -> List[Dict[str, Any]]:
        """
        Generate meeting topics based on client data and context.
        
        Args:
            client_data: Consolidated client information
            calculations: Financial calculations (RMD, tax, etc.)
            meeting_context: Optional meeting-specific context
            num_topics: Number of topics to generate
            departments: Specific departments to focus on
            
        Returns:
            List of generated topics with details
        """
        
        # Extract key information
        client_info = self._extract_client_info(client_data)
        financial_situation = self._analyze_financial_situation(client_data, calculations)
        opportunities = self._identify_opportunities(client_info, financial_situation)
        risks = self._identify_risks(client_info, financial_situation)
        
        # Determine which departments to cover
        if not departments:
            departments = self._select_relevant_departments(client_info, financial_situation)
        
        # Generate topics based on provider
        if self.provider in ["openai", "anthropic", "gemini"]:
            # This would call the actual AI provider
            # For now, using intelligent templates
            topics = self._generate_ai_topics(
                client_info, 
                financial_situation, 
                opportunities, 
                risks,
                departments,
                num_topics
            )
        else:
            # Use template-based generation
            topics = self._generate_template_topics(
                client_info, 
                financial_situation, 
                opportunities, 
                risks,
                departments,
                num_topics
            )
        
        # Add metadata and prioritize
        topics = self._enrich_topics(topics, client_info, financial_situation)
        topics = self._prioritize_topics(topics)
        
        return topics[:num_topics]
    
    def _extract_client_info(self, client_data: Dict[str, Any]) -> Dict[str, Any]:
        """Extract relevant client information."""
        demographics = client_data.get("demographics", {})
        portfolio = client_data.get("portfolio", {})
        
        # Calculate ages
        client_age = self._calculate_age(demographics.get("client_dob"))
        spouse_age = self._calculate_age(demographics.get("spouse_dob"))
        
        return {
            "client_name": demographics.get("client_name", "Client"),
            "spouse_name": demographics.get("spouse_name"),
            "client_age": client_age,
            "spouse_age": spouse_age,
            "total_aum": portfolio.get("aum_total", 0),
            "qualified_balance": portfolio.get("qualified_balance", 0),
            "non_qualified_balance": portfolio.get("non_qualified_balance", 0),
            "risk_profile": client_data.get("risk_profile", "Moderate"),
            "client_since": demographics.get("client_since"),
            "last_review_date": demographics.get("last_review_date"),
            "has_estate_docs": bool(demographics.get("poa_financial")),
            "has_cpa": bool(demographics.get("cpa_name")),
            "has_attorney": bool(demographics.get("attorney_name"))
        }
    
    def _analyze_financial_situation(
        self, 
        client_data: Dict[str, Any], 
        calculations: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Analyze the client's financial situation."""
        
        rmd_data = calculations.get("rmd", {})
        tax_data = calculations.get("tax_estimates", {})
        retirement_data = calculations.get("retirement", {})
        
        return {
            "rmd_required": rmd_data.get("rmd_required", False),
            "rmd_amount": rmd_data.get("rmd_amount", 0),
            "effective_tax_rate": tax_data.get("effective_rate", 0),
            "marginal_tax_rate": tax_data.get("marginal_rate", 0),
            "years_to_retirement": retirement_data.get("years_to_retirement"),
            "retirement_readiness": retirement_data.get("success_probability", 0),
            "cash_flow_positive": calculations.get("cash_flow", {}).get("net_cash_flow", 0) > 0,
            "estate_tax_exposure": self._estimate_estate_tax_exposure(client_data)
        }
    
    def _identify_opportunities(
        self, 
        client_info: Dict[str, Any], 
        financial_situation: Dict[str, Any]
    ) -> List[str]:
        """Identify strategic opportunities."""
        opportunities = []
        
        # RMD planning
        if client_info["client_age"] and 70 <= client_info["client_age"] < 73:
            opportunities.append("Pre-RMD planning window")
        
        # Roth conversion
        if financial_situation["effective_tax_rate"] < 22:
            opportunities.append("Roth conversion opportunity in lower tax bracket")
        
        # Estate planning
        if client_info["total_aum"] > 5000000 and not client_info["has_estate_docs"]:
            opportunities.append("Estate planning documentation needed")
        
        # Tax loss harvesting
        if self.current_month in [11, 12]:
            opportunities.append("Year-end tax loss harvesting")
        
        # Charitable giving
        if client_info["client_age"] and client_info["client_age"] >= 70.5:
            opportunities.append("Qualified Charitable Distribution (QCD) available")
        
        return opportunities
    
    def _identify_risks(
        self, 
        client_info: Dict[str, Any], 
        financial_situation: Dict[str, Any]
    ) -> List[str]:
        """Identify potential risks."""
        risks = []
        
        # Concentration risk
        if client_info["qualified_balance"] > client_info["non_qualified_balance"] * 3:
            risks.append("Heavy concentration in qualified accounts")
        
        # RMD risk
        if financial_situation["rmd_required"]:
            risks.append("Required Minimum Distribution compliance")
        
        # Estate tax risk
        if financial_situation["estate_tax_exposure"]:
            risks.append("Potential estate tax exposure")
        
        # Retirement readiness
        if financial_situation["retirement_readiness"] < 80:
            risks.append("Retirement readiness below target")
        
        # Cash flow risk
        if not financial_situation["cash_flow_positive"]:
            risks.append("Negative cash flow situation")
        
        return risks
    
    def _select_relevant_departments(
        self,
        client_info: Dict[str, Any],
        financial_situation: Dict[str, Any]
    ) -> List[TopicDepartment]:
        """Select relevant departments based on client situation."""
        departments = []
        
        # Always include growth and income
        departments.extend([TopicDepartment.GROWTH, TopicDepartment.INCOME])
        
        # Add tax if in tax season or RMD required
        if self.current_month in [1, 2, 3, 4, 11, 12] or financial_situation["rmd_required"]:
            departments.append(TopicDepartment.TAX)
        
        # Add estate if high net worth or older age
        if client_info["total_aum"] > 2000000 or (client_info["client_age"] and client_info["client_age"] > 65):
            departments.append(TopicDepartment.ESTATE)
        
        # Add risk management
        if len(self._identify_risks(client_info, financial_situation)) > 2:
            departments.append(TopicDepartment.RISK)
        
        return departments[:5]  # Limit to 5 departments
    
    def _generate_template_topics(
        self,
        client_info: Dict[str, Any],
        financial_situation: Dict[str, Any],
        opportunities: List[str],
        risks: List[str],
        departments: List[TopicDepartment],
        num_topics: int
    ) -> List[Dict[str, Any]]:
        """Generate topics using templates."""
        topics = []
        
        for dept in departments:
            if dept == TopicDepartment.GROWTH:
                topics.append(self._generate_growth_topic(client_info, financial_situation))
            elif dept == TopicDepartment.INCOME:
                topics.append(self._generate_income_topic(client_info, financial_situation))
            elif dept == TopicDepartment.ESTATE:
                topics.append(self._generate_estate_topic(client_info, financial_situation))
            elif dept == TopicDepartment.TAX:
                topics.append(self._generate_tax_topic(client_info, financial_situation))
            elif dept == TopicDepartment.RISK:
                topics.append(self._generate_risk_topic(client_info, risks))
        
        # Add opportunity-based topics
        for opp in opportunities[:2]:
            topics.append(self._generate_opportunity_topic(opp, client_info))
        
        return topics[:num_topics]
    
    def _generate_growth_topic(
        self, 
        client_info: Dict[str, Any], 
        financial_situation: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate growth department topic."""
        
        talking_points = [
            "Review current asset allocation and performance",
            "Discuss rebalancing opportunities",
            "Evaluate risk tolerance in current market environment"
        ]
        
        if client_info["total_aum"] > 1000000:
            talking_points.append("Consider alternative investment strategies")
        
        if financial_situation["years_to_retirement"] and financial_situation["years_to_retirement"] < 5:
            talking_points.append("Transition to more conservative allocation approaching retirement")
        
        compliance_checks = [
            "Confirm investment objectives remain appropriate",
            "Review and update risk tolerance questionnaire",
            "Document any changes to investment strategy"
        ]
        
        return {
            "department": TopicDepartment.GROWTH.value,
            "title": "Growth Department: Portfolio Review & Strategy",
            "description": f"Comprehensive review of {client_info['client_name']}'s investment portfolio and growth strategy",
            "talking_points": talking_points,
            "compliance_checks": compliance_checks,
            "priority": TopicPriority.HIGH.value,
            "estimated_duration": 20,
            "data_points": {
                "total_aum": client_info["total_aum"],
                "risk_profile": client_info["risk_profile"]
            }
        }
    
    def _generate_income_topic(
        self, 
        client_info: Dict[str, Any], 
        financial_situation: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate income department topic."""
        
        talking_points = [
            "Review current income sources and sustainability",
            "Analyze cash flow requirements"
        ]
        
        if financial_situation["rmd_required"]:
            talking_points.append(f"Discuss RMD strategy - ${financial_situation['rmd_amount']:,.2f} required")
            talking_points.append("Optimize withdrawal sequence for tax efficiency")
        
        if client_info["client_age"] and 62 <= client_info["client_age"] < 70:
            talking_points.append("Social Security claiming strategy review")
        
        compliance_checks = [
            "Verify income distribution instructions",
            "Confirm tax withholding preferences",
            "Update beneficiary designations if needed"
        ]
        
        return {
            "department": TopicDepartment.INCOME.value,
            "title": "Income Department: Distribution Planning",
            "description": "Review income needs and distribution strategies",
            "talking_points": talking_points,
            "compliance_checks": compliance_checks,
            "priority": TopicPriority.HIGH.value if financial_situation["rmd_required"] else TopicPriority.MEDIUM.value,
            "estimated_duration": 15,
            "data_points": {
                "rmd_required": financial_situation["rmd_required"],
                "rmd_amount": financial_situation["rmd_amount"]
            }
        }
    
    def _generate_estate_topic(
        self, 
        client_info: Dict[str, Any], 
        financial_situation: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate estate planning topic."""
        
        talking_points = [
            "Review current estate planning documents",
            "Confirm beneficiary designations are current"
        ]
        
        if not client_info["has_estate_docs"]:
            talking_points.append("Discuss need for essential estate documents")
        
        if financial_situation["estate_tax_exposure"]:
            talking_points.append("Estate tax mitigation strategies")
            talking_points.append("Consider advanced planning techniques")
        
        if client_info["total_aum"] > 5000000:
            talking_points.append("Charitable giving and legacy planning")
        
        compliance_checks = [
            "Document review of estate planning status",
            "Confirm power of attorney designations",
            "Verify healthcare directives"
        ]
        
        return {
            "department": TopicDepartment.ESTATE.value,
            "title": "Estate Department: Legacy Planning Review",
            "description": "Estate planning and wealth transfer strategies",
            "talking_points": talking_points,
            "compliance_checks": compliance_checks,
            "priority": TopicPriority.HIGH.value if not client_info["has_estate_docs"] else TopicPriority.MEDIUM.value,
            "estimated_duration": 15,
            "data_points": {
                "has_estate_docs": client_info["has_estate_docs"],
                "total_aum": client_info["total_aum"]
            }
        }
    
    def _generate_tax_topic(
        self, 
        client_info: Dict[str, Any], 
        financial_situation: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate tax planning topic."""
        
        talking_points = [
            "Review current year tax situation",
            f"Current effective rate: {financial_situation['effective_tax_rate']}%"
        ]
        
        # Seasonal tax topics
        if self.current_month in [1, 2, 3]:
            talking_points.append("Tax document gathering and preparation")
        elif self.current_month in [11, 12]:
            talking_points.append("Year-end tax planning strategies")
            talking_points.append("Tax loss harvesting opportunities")
        
        if financial_situation["effective_tax_rate"] < 22:
            talking_points.append("Roth conversion opportunity analysis")
        
        if client_info["client_age"] and client_info["client_age"] >= 70.5:
            talking_points.append("Qualified Charitable Distribution (QCD) strategies")
        
        compliance_checks = [
            "Confirm estimated tax payments are current",
            "Review tax withholding elections",
            "Document tax planning strategies discussed"
        ]
        
        return {
            "department": TopicDepartment.TAX.value,
            "title": "Tax Department: Strategic Tax Planning",
            "description": "Tax optimization and planning strategies",
            "talking_points": talking_points,
            "compliance_checks": compliance_checks,
            "priority": TopicPriority.HIGH.value if self.current_month in [1, 2, 3, 11, 12] else TopicPriority.MEDIUM.value,
            "estimated_duration": 20,
            "data_points": {
                "effective_tax_rate": financial_situation["effective_tax_rate"],
                "marginal_tax_rate": financial_situation["marginal_tax_rate"]
            }
        }
    
    def _generate_risk_topic(
        self, 
        client_info: Dict[str, Any], 
        risks: List[str]
    ) -> Dict[str, Any]:
        """Generate risk management topic."""
        
        talking_points = ["Review identified risk factors"]
        talking_points.extend([f"Address: {risk}" for risk in risks[:3]])
        talking_points.append("Discuss mitigation strategies")
        
        compliance_checks = [
            "Document risk discussions",
            "Update risk tolerance if needed",
            "Confirm insurance coverage adequacy"
        ]
        
        return {
            "department": TopicDepartment.RISK.value,
            "title": "Risk Management: Vulnerability Assessment",
            "description": "Review and address identified risk factors",
            "talking_points": talking_points,
            "compliance_checks": compliance_checks,
            "priority": TopicPriority.HIGH.value if len(risks) > 3 else TopicPriority.MEDIUM.value,
            "estimated_duration": 15,
            "data_points": {
                "identified_risks": risks
            }
        }
    
    def _generate_opportunity_topic(
        self, 
        opportunity: str,
        client_info: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate topic based on identified opportunity."""
        
        topic_map = {
            "Pre-RMD planning window": {
                "title": "Strategic Pre-RMD Planning",
                "department": TopicDepartment.TAX.value,
                "description": "Optimize account structure before RMDs begin at age 73"
            },
            "Roth conversion opportunity in lower tax bracket": {
                "title": "Roth Conversion Opportunity",
                "department": TopicDepartment.TAX.value,
                "description": "Take advantage of lower tax bracket for Roth conversions"
            },
            "Estate planning documentation needed": {
                "title": "Essential Estate Documentation",
                "department": TopicDepartment.ESTATE.value,
                "description": "Establish comprehensive estate planning documents"
            },
            "Year-end tax loss harvesting": {
                "title": "Tax Loss Harvesting Strategy",
                "department": TopicDepartment.TAX.value,
                "description": "Realize losses to offset gains for tax efficiency"
            },
            "Qualified Charitable Distribution (QCD) available": {
                "title": "QCD Strategy for Tax-Efficient Giving",
                "department": TopicDepartment.TAX.value,
                "description": "Use QCDs to satisfy RMDs while supporting charities"
            }
        }
        
        topic_info = topic_map.get(opportunity, {
            "title": opportunity,
            "department": TopicDepartment.GROWTH.value,
            "description": f"Discuss {opportunity}"
        })
        
        return {
            "department": topic_info["department"],
            "title": topic_info["title"],
            "description": topic_info["description"],
            "talking_points": [
                f"Opportunity identified: {opportunity}",
                "Review implementation strategy",
                "Discuss timeline and next steps",
                "Evaluate potential benefits and risks"
            ],
            "compliance_checks": [
                "Document opportunity discussion",
                "Client acknowledgment of strategy",
                "Set follow-up actions"
            ],
            "priority": TopicPriority.HIGH.value,
            "estimated_duration": 15,
            "data_points": {
                "opportunity": opportunity
            }
        }
    
    def _generate_ai_topics(
        self,
        client_info: Dict[str, Any],
        financial_situation: Dict[str, Any],
        opportunities: List[str],
        risks: List[str],
        departments: List[TopicDepartment],
        num_topics: int
    ) -> List[Dict[str, Any]]:
        """
        Generate topics using AI (OpenAI/Anthropic/Gemini).
        
        This would call the actual AI provider API.
        For now, returns enhanced template topics.
        """
        
        # This is where you would construct the AI prompt and call the API
        prompt = self._construct_ai_prompt(
            client_info, 
            financial_situation, 
            opportunities, 
            risks,
            departments
        )
        
        # Placeholder for AI API call
        # response = self._call_ai_provider(prompt)
        # topics = self._parse_ai_response(response)
        
        # For now, use enhanced templates
        return self._generate_template_topics(
            client_info,
            financial_situation,
            opportunities,
            risks,
            departments,
            num_topics
        )
    
    def _construct_ai_prompt(
        self,
        client_info: Dict[str, Any],
        financial_situation: Dict[str, Any],
        opportunities: List[str],
        risks: List[str],
        departments: List[TopicDepartment]
    ) -> str:
        """Construct prompt for AI provider."""
        
        prompt = f"""
        Generate {len(departments)} comprehensive meeting topics for a wealth management client meeting.
        
        Client Profile:
        - Name: {client_info['client_name']}
        - Age: {client_info['client_age']}
        - Total AUM: ${client_info['total_aum']:,.2f}
        - Risk Profile: {client_info['risk_profile']}
        
        Financial Situation:
        - RMD Required: {financial_situation['rmd_required']}
        - Effective Tax Rate: {financial_situation['effective_tax_rate']}%
        - Years to Retirement: {financial_situation['years_to_retirement']}
        
        Opportunities Identified:
        {json.dumps(opportunities, indent=2)}
        
        Risks Identified:
        {json.dumps(risks, indent=2)}
        
        Generate topics for these departments: {[d.value for d in departments]}
        
        For each topic, provide:
        1. Title (clear and professional)
        2. Description (1-2 sentences)
        3. Talking points (3-5 specific items)
        4. Compliance checks (2-3 items)
        5. Priority level (critical/high/medium/low)
        6. Estimated duration in minutes
        
        Format as JSON array with the structure shown.
        Focus on actionable, client-specific recommendations.
        """
        
        return prompt
    
    def _enrich_topics(
        self,
        topics: List[Dict[str, Any]],
        client_info: Dict[str, Any],
        financial_situation: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Enrich topics with additional metadata."""
        
        for i, topic in enumerate(topics):
            # Add metadata
            topic["order_index"] = i + 1
            topic["generated_at"] = datetime.utcnow().isoformat()
            topic["client_name"] = client_info["client_name"]
            
            # Add contextual notes
            if "notes" not in topic:
                topic["notes"] = self._generate_topic_notes(topic, client_info)
            
            # Add action items
            if "action_items" not in topic:
                topic["action_items"] = self._generate_action_items(topic)
            
            # Add relevant documents
            topic["relevant_documents"] = self._identify_relevant_documents(topic)
            
        return topics
    
    def _prioritize_topics(self, topics: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Sort topics by priority."""
        
        priority_order = {
            TopicPriority.CRITICAL.value: 1,
            TopicPriority.HIGH.value: 2,
            TopicPriority.MEDIUM.value: 3,
            TopicPriority.LOW.value: 4,
            TopicPriority.INFORMATIONAL.value: 5
        }
        
        return sorted(
            topics,
            key=lambda x: priority_order.get(x.get("priority", TopicPriority.MEDIUM.value), 3)
        )
    
    def _generate_topic_notes(
        self,
        topic: Dict[str, Any],
        client_info: Dict[str, Any]
    ) -> str:
        """Generate contextual notes for a topic."""
        
        notes = f"Topic generated for {client_info['client_name']}. "
        
        if topic["priority"] == TopicPriority.CRITICAL.value:
            notes += "This topic requires immediate attention. "
        elif topic["priority"] == TopicPriority.HIGH.value:
            notes += "This topic is a high priority for this meeting. "
        
        if "rmd" in topic.get("department", "").lower():
            notes += "RMD compliance is required by IRS regulations. "
        
        if "estate" in topic.get("department", "").lower():
            notes += "Estate planning should be reviewed with legal counsel. "
        
        return notes
    
    def _generate_action_items(self, topic: Dict[str, Any]) -> List[str]:
        """Generate action items for a topic."""
        
        action_items = []
        
        # Department-specific action items
        if topic.get("department") == TopicDepartment.GROWTH.value:
            action_items.extend([
                "Review current allocation",
                "Evaluate rebalancing needs",
                "Document investment decisions"
            ])
        elif topic.get("department") == TopicDepartment.INCOME.value:
            action_items.extend([
                "Calculate distribution needs",
                "Review withdrawal strategy",
                "Update distribution instructions"
            ])
        elif topic.get("department") == TopicDepartment.ESTATE.value:
            action_items.extend([
                "Review estate documents",
                "Update beneficiaries",
                "Schedule attorney consultation if needed"
            ])
        elif topic.get("department") == TopicDepartment.TAX.value:
            action_items.extend([
                "Gather tax documents",
                "Review tax projections",
                "Implement tax strategies"
            ])
        
        return action_items[:3]  # Limit to 3 action items
    
    def _identify_relevant_documents(self, topic: Dict[str, Any]) -> List[str]:
        """Identify documents relevant to the topic."""
        
        documents = []
        
        department = topic.get("department", "")
        
        if department == TopicDepartment.GROWTH.value:
            documents = ["Investment Policy Statement", "Performance Reports", "Asset Allocation"]
        elif department == TopicDepartment.INCOME.value:
            documents = ["Distribution Forms", "RMD Calculations", "Income Projections"]
        elif department == TopicDepartment.ESTATE.value:
            documents = ["Will", "Trust Documents", "Power of Attorney", "Beneficiary Forms"]
        elif department == TopicDepartment.TAX.value:
            documents = ["Tax Returns", "1099 Forms", "Tax Projections", "W-2/K-1"]
        elif department == TopicDepartment.RISK.value:
            documents = ["Insurance Policies", "Risk Assessment", "Liability Coverage"]
        
        return documents
    
    def _calculate_age(self, dob: Optional[str]) -> Optional[int]:
        """Calculate age from date of birth."""
        if not dob:
            return None
        try:
            if 'T' in dob:
                birth_date = datetime.fromisoformat(dob.split('T')[0])
            else:
                birth_date = datetime.strptime(dob, '%Y-%m-%d')
            today = datetime.today()
            age = today.year - birth_date.year
            if (today.month, today.day) < (birth_date.month, birth_date.day):
                age -= 1
            return age
        except:
            return None
    
    def _estimate_estate_tax_exposure(self, client_data: Dict[str, Any]) -> bool:
        """Estimate if client has estate tax exposure."""
        
        # 2024 federal estate tax exemption
        federal_exemption = 13610000
        
        total_aum = client_data.get("portfolio", {}).get("aum_total", 0)
        
        # Rough estimate - would need more detailed analysis
        return total_aum > (federal_exemption / 2)  # Conservative threshold
    
    def generate_compliance_checklist(self, topics: List[Dict[str, Any]]) -> List[str]:
        """Generate a comprehensive compliance checklist from all topics."""
        
        checklist = set()
        
        for topic in topics:
            checks = topic.get("compliance_checks", [])
            checklist.update(checks)
        
        # Add standard compliance items
        checklist.add("Client identity verification completed")
        checklist.add("Meeting notes documented")
        checklist.add("Risk tolerance review conducted")
        checklist.add("Investment objectives confirmed")
        
        return sorted(list(checklist))
    
    def estimate_meeting_duration(self, topics: List[Dict[str, Any]]) -> int:
        """Estimate total meeting duration based on topics."""
        
        total_duration = sum(topic.get("estimated_duration", 15) for topic in topics)
        
        # Add buffer time for introductions and wrap-up
        total_duration += 10  # Opening
        total_duration += 10  # Closing
        
        return total_duration