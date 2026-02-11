#!/usr/bin/env python3
"""
Comprehensive test script for Compass generation pipeline using Peters family data.

This script validates the entire end-to-end flow:
1. Search for Peters in Redtail using the API
2. Fetch their activity data
3. Try to get account data from Orion
4. Simulate manual field entry for missing data
5. Run the calculation engine
6. Generate a Compass document
7. Compare results with sample Compass documents

Author: Claude Code
Purpose: Identify which fields are successfully pulled from APIs vs require manual entry
"""

import json
import logging
import traceback
import asyncio
from datetime import datetime, date
from decimal import Decimal
from typing import Dict, Any, List, Optional
from dataclasses import dataclass
import requests
import os
import sys
from pathlib import Path

# Add the src directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

# Import our services
from services.redtail_service import get_redtail_service
from services.orion_service import get_orion_service
from services.computed_fields_calculator import computed_fields_calculator

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

@dataclass
class TestResult:
    """Container for test result data"""
    field_name: str
    source: str  # 'redtail_api', 'orion_api', 'manual_entry', 'calculated', 'missing'
    value: Any
    success: bool
    error_message: str = None

class PetersCompassTester:
    """
    Comprehensive tester for the Compass generation pipeline using Peters family data.
    """
    
    def __init__(self):
        self.redtail_service = None
        self.orion_service = None
        self.peters_sample_data = {}
        self.test_results = []
        self.errors = []
        
    def load_peters_sample_data(self) -> Dict[str, Any]:
        """Load and parse Peters family data from sample file"""
        logger.info("Loading Peters family sample data...")
        
        sample_file_path = "/Users/christophercampbell/Downloads/evexia-samples/detailed_client_extraction.json"
        
        try:
            with open(sample_file_path, 'r') as f:
                data = json.load(f)
            
            # Extract Peters-specific data
            peters_data = self._extract_peters_data(data)
            self.peters_sample_data = peters_data
            
            logger.info(f"Successfully loaded Peters family data: {list(peters_data.keys())}")
            return peters_data
            
        except Exception as e:
            self.errors.append(f"Failed to load Peters sample data: {str(e)}")
            logger.error(f"Error loading Peters sample data: {e}")
            return {}
    
    def _extract_peters_data(self, full_data: Dict[str, Any]) -> Dict[str, Any]:
        """Extract Peters-specific data from the full sample data"""
        peters_data = {
            "client_name": "Peters",
            "family_info": {},
            "financial_accounts": [],
            "expected_fields": {},
            "sample_compass_data": {}
        }
        
        try:
            # Look for Peters entries in the excel_data
            excel_data = full_data.get("excel_data", {})
            
            for file_path, file_data in excel_data.items():
                if "Peters" in file_path:
                    logger.info(f"Found Peters file: {file_path}")
                    
                    # Extract client identification
                    client_id = file_data.get("client_identification", {})
                    for key, value in client_id.items():
                        if isinstance(value, dict) and value.get("value") == "Peters":
                            peters_data["family_info"]["found_in"] = file_path
                    
                    # Extract account details
                    accounts = file_data.get("account_details", [])
                    for account in accounts:
                        if isinstance(account, dict) and account.get("name"):
                            peters_data["financial_accounts"].append({
                                "name": account["name"],
                                "data": account.get("row_data", [])
                            })
                    
                    # Extract financial metrics
                    if "calculations" in file_data:
                        peters_data["sample_compass_data"] = file_data["calculations"]
                    
                    # Extract expected field mappings
                    if "field_mappings" in file_data:
                        peters_data["expected_fields"] = file_data["field_mappings"]
            
            # Set up expected data based on what we know about Peters family
            peters_data["expected_api_data"] = {
                "primary_contact": {
                    "first_name": "Garry",
                    "last_name": "Peters",
                    "email": None,  # Will search for this
                    "spouse_name": "Kathleen Peters"
                },
                "accounts": [
                    "Member Advantage Credit Union Checking",
                    "Evexia Income Alpha Trad IRA (Garry)",
                    "Evexia Income Alpha NQ (Joint)",
                    "Evexia Dividend Growth NQ Trust",
                    "Core Cash Account"
                ],
                "expected_balances": {
                    "ira_balance": 173886,  # From sample data
                    "non_qualified_assets": 0,  # To be determined
                    "qualified_assets": 173886
                }
            }
            
        except Exception as e:
            logger.error(f"Error extracting Peters data: {e}")
            self.errors.append(f"Failed to extract Peters data: {str(e)}")
        
        return peters_data
    
    def test_redtail_search(self) -> List[TestResult]:
        """Test searching for Peters family in Redtail"""
        logger.info("Testing Redtail search for Peters family...")
        results = []
        
        try:
            self.redtail_service = get_redtail_service()
            
            # Search by name
            search_results = self.redtail_service.search_contacts(name="Peters")
            
            if search_results:
                results.append(TestResult(
                    field_name="redtail_contact_search",
                    source="redtail_api",
                    value=f"Found {len(search_results)} contacts",
                    success=True
                ))
                
                # Get detailed info for first contact
                first_contact = search_results[0]
                contact_id = first_contact.get("id")
                
                if contact_id:
                    detailed_contact = self.redtail_service.get_contact(str(contact_id))
                    
                    # Test specific fields
                    fields_to_test = ["first_name", "last_name", "full_name", "company_name"]
                    for field in fields_to_test:
                        value = detailed_contact.get(field)
                        results.append(TestResult(
                            field_name=f"redtail_{field}",
                            source="redtail_api",
                            value=value,
                            success=bool(value)
                        ))
                    
                    # Store contact ID for later use
                    self.peters_contact_id = contact_id
                    
            else:
                results.append(TestResult(
                    field_name="redtail_contact_search",
                    source="redtail_api",
                    value="No contacts found",
                    success=False,
                    error_message="No Peters contacts found in Redtail"
                ))
                
        except Exception as e:
            logger.error(f"Redtail search failed: {e}")
            results.append(TestResult(
                field_name="redtail_contact_search",
                source="redtail_api",
                value=None,
                success=False,
                error_message=str(e)
            ))
            self.errors.append(f"Redtail search error: {str(e)}")
        
        return results
    
    def test_redtail_activities(self) -> List[TestResult]:
        """Test fetching activity data for Peters from Redtail"""
        logger.info("Testing Redtail activities for Peters...")
        results = []
        
        try:
            if not hasattr(self, 'peters_contact_id'):
                results.append(TestResult(
                    field_name="redtail_activities",
                    source="redtail_api",
                    value=None,
                    success=False,
                    error_message="No contact ID available from previous search"
                ))
                return results
            
            activities = self.redtail_service.get_activities_from_redtail(str(self.peters_contact_id))
            
            if activities:
                results.append(TestResult(
                    field_name="redtail_activities_count",
                    source="redtail_api",
                    value=len(activities),
                    success=True
                ))
                
                # Test activity fields
                for i, activity in enumerate(activities[:3]):  # Test first 3 activities
                    activity_fields = ["meeting_type", "meeting_date", "client_names", "description"]
                    for field in activity_fields:
                        value = activity.get(field)
                        results.append(TestResult(
                            field_name=f"activity_{i}_{field}",
                            source="redtail_api",
                            value=value,
                            success=bool(value)
                        ))
                
                # Store activities for later use
                self.peters_activities = activities
                
            else:
                results.append(TestResult(
                    field_name="redtail_activities",
                    source="redtail_api",
                    value="No activities found",
                    success=False,
                    error_message="No activities found for Peters contact"
                ))
                
        except Exception as e:
            logger.error(f"Redtail activities test failed: {e}")
            results.append(TestResult(
                field_name="redtail_activities",
                source="redtail_api",
                value=None,
                success=False,
                error_message=str(e)
            ))
            self.errors.append(f"Redtail activities error: {str(e)}")
        
        return results
    
    def test_orion_integration(self) -> List[TestResult]:
        """Test Orion integration for Peters account data"""
        logger.info("Testing Orion integration for Peters...")
        results = []
        
        try:
            self.orion_service = get_orion_service()
            
            # Test Orion configuration
            if not self.orion_service.session_token:
                results.append(TestResult(
                    field_name="orion_configuration",
                    source="orion_api",
                    value=None,
                    success=False,
                    error_message="Orion session token not configured"
                ))
                return results
            
            results.append(TestResult(
                field_name="orion_configuration",
                source="orion_api",
                value="Configured",
                success=True
            ))
            
            # Search for Peters in Orion
            # Since we don't have their email, try common patterns
            test_emails = [
                "garry.peters@example.com",
                "gpeters@example.com",
                "peters@example.com"
            ]
            
            for email in test_emails:
                try:
                    clients = self.orion_service.search_clients(email=email)
                    results.append(TestResult(
                        field_name=f"orion_search_{email}",
                        source="orion_api",
                        value=f"Found {len(clients)} clients" if clients else "No clients found",
                        success=bool(clients)
                    ))
                    
                    if clients:
                        # Test account data
                        client = clients[0]
                        client_id = client.get("id")
                        if client_id:
                            accounts = self.orion_service.get_client_accounts(str(client_id))
                            results.append(TestResult(
                                field_name="orion_accounts",
                                source="orion_api",
                                value=f"Found {len(accounts)} accounts" if accounts else "No accounts",
                                success=bool(accounts)
                            ))
                            
                            # Test AUM calculation
                            aum = self.orion_service.get_client_aum(email)
                            results.append(TestResult(
                                field_name="orion_aum",
                                source="orion_api",
                                value=float(aum),
                                success=aum > 0
                            ))
                            break
                            
                except Exception as e:
                    results.append(TestResult(
                        field_name=f"orion_search_{email}",
                        source="orion_api",
                        value=None,
                        success=False,
                        error_message=str(e)
                    ))
            
        except Exception as e:
            logger.error(f"Orion integration test failed: {e}")
            results.append(TestResult(
                field_name="orion_integration",
                source="orion_api",
                value=None,
                success=False,
                error_message=str(e)
            ))
            self.errors.append(f"Orion integration error: {str(e)}")
        
        return results
    
    def simulate_manual_data_entry(self) -> Dict[str, Any]:
        """Simulate manual field entry for missing data based on Peters sample"""
        logger.info("Simulating manual data entry for Peters...")
        
        # Based on the Peters sample data, create a realistic compass document
        manual_data = {
            # Basic client info
            "client_name": "Garry Peters",
            "spouse_name": "Kathleen Peters",
            "date_of_birth": "1960-01-01",  # Estimated
            "spouse_date_of_birth": "1962-01-01",  # Estimated
            
            # Financial data from sample
            "qualified_assets": 173886,  # From IRA balance in sample
            "non_qualified_assets": 50000,  # Estimated
            "ira_balance": 173886,
            "roth_balance": 0,
            "annual_income": 80000,  # Estimated
            "annual_expenses": 60000,  # Estimated
            "social_security_benefit": 2500,  # Estimated monthly
            
            # Demographics
            "filing_status": "married",
            "meeting_attendees": ["Garry Peters", "Kathleen Peters"],
            
            # Dates
            "last_meeting": datetime.now().date().isoformat(),
            "last_review_date": "2024-01-01",
            
            # Estate planning
            "estate_value": 400000,  # Estimated
            
            # Meeting info
            "prepared_by": "TeammateAI",
            "meeting_type": "wealth_coaching"
        }
        
        logger.info(f"Generated manual data for {len(manual_data)} fields")
        return manual_data
    
    def test_calculation_engine(self, compass_data: Dict[str, Any]) -> List[TestResult]:
        """Test the calculation engine with Peters data"""
        logger.info("Testing calculation engine with Peters data...")
        results = []
        
        try:
            # Run calculations
            computed_fields = computed_fields_calculator.calculate_all_fields(compass_data)
            
            results.append(TestResult(
                field_name="calculated_fields_count",
                source="calculated",
                value=len(computed_fields),
                success=len(computed_fields) > 0
            ))
            
            # Test specific calculated fields
            expected_calculations = [
                "client_age",
                "total_portfolio_value",
                "distribution_rate",
                "tax_bracket",
                "marginal_tax_rate",
                "effective_tax_rate"
            ]
            
            for field in expected_calculations:
                value = computed_fields.get(field)
                results.append(TestResult(
                    field_name=field,
                    source="calculated",
                    value=value,
                    success=value is not None
                ))
            
            # Test RMD calculations if applicable
            client_age = computed_fields.get("client_age", 0)
            if client_age >= 73:
                rmd_fields = ["current_year_rmd", "monthly_rmd", "rmd_distribution_factor"]
                for field in rmd_fields:
                    value = computed_fields.get(field)
                    results.append(TestResult(
                        field_name=field,
                        source="calculated",
                        value=value,
                        success=value is not None
                    ))
            
            # Store computed fields
            self.computed_fields = computed_fields
            
        except Exception as e:
            logger.error(f"Calculation engine test failed: {e}")
            results.append(TestResult(
                field_name="calculation_engine",
                source="calculated",
                value=None,
                success=False,
                error_message=str(e)
            ))
            self.errors.append(f"Calculation engine error: {str(e)}")
        
        return results
    
    def test_compass_generation(self, compass_data: Dict[str, Any]) -> List[TestResult]:
        """Test generating a complete Compass document"""
        logger.info("Testing Compass document generation...")
        results = []
        
        try:
            # Merge manual data with computed fields
            if hasattr(self, 'computed_fields'):
                compass_data.update(self.computed_fields)
            
            # Validate required fields for Compass document
            required_fields = [
                "client_name", "date_of_birth", "qualified_assets",
                "non_qualified_assets", "annual_income", "annual_expenses"
            ]
            
            for field in required_fields:
                value = compass_data.get(field)
                results.append(TestResult(
                    field_name=f"required_{field}",
                    source="manual_entry" if field not in getattr(self, 'computed_fields', {}) else "calculated",
                    value=value,
                    success=value is not None
                ))
            
            # Test document structure
            document_sections = [
                "client_information", "financial_snapshot", "income_analysis",
                "tax_planning", "retirement_planning", "recommendations"
            ]
            
            for section in document_sections:
                # Simulate section generation
                has_data = self._validate_section_data(section, compass_data)
                results.append(TestResult(
                    field_name=f"section_{section}",
                    source="calculated",
                    value="Generated" if has_data else "Missing data",
                    success=has_data
                ))
            
            # Store final compass data
            self.final_compass_data = compass_data
            
        except Exception as e:
            logger.error(f"Compass generation test failed: {e}")
            results.append(TestResult(
                field_name="compass_generation",
                source="calculated",
                value=None,
                success=False,
                error_message=str(e)
            ))
            self.errors.append(f"Compass generation error: {str(e)}")
        
        return results
    
    def _validate_section_data(self, section: str, data: Dict[str, Any]) -> bool:
        """Validate that we have enough data for a compass section"""
        section_requirements = {
            "client_information": ["client_name", "date_of_birth"],
            "financial_snapshot": ["qualified_assets", "non_qualified_assets"],
            "income_analysis": ["annual_income", "annual_expenses"],
            "tax_planning": ["annual_income", "filing_status"],
            "retirement_planning": ["ira_balance", "client_age"],
            "recommendations": ["total_portfolio_value", "distribution_rate"]
        }
        
        required_fields = section_requirements.get(section, [])
        return all(data.get(field) is not None for field in required_fields)
    
    def compare_with_sample_data(self) -> List[TestResult]:
        """Compare generated results with sample Compass documents"""
        logger.info("Comparing results with Peters sample data...")
        results = []
        
        try:
            sample_data = self.peters_sample_data.get("sample_compass_data", {})
            generated_data = getattr(self, 'final_compass_data', {})
            
            if not sample_data:
                results.append(TestResult(
                    field_name="sample_comparison",
                    source="comparison",
                    value="No sample data available",
                    success=False,
                    error_message="No sample Compass data found for comparison"
                ))
                return results
            
            # Compare financial values
            financial_comparisons = [
                ("ira_balance", "qualified_assets"),
                ("total_portfolio_value", "total_portfolio_value"),
                ("annual_income", "annual_income")
            ]
            
            for sample_field, generated_field in financial_comparisons:
                sample_value = sample_data.get(sample_field)
                generated_value = generated_data.get(generated_field)
                
                if sample_value and generated_value:
                    # Calculate percentage difference
                    diff_pct = abs(float(sample_value) - float(generated_value)) / float(sample_value) * 100
                    success = diff_pct < 10  # Allow 10% variance
                    
                    results.append(TestResult(
                        field_name=f"comparison_{generated_field}",
                        source="comparison",
                        value=f"Sample: {sample_value}, Generated: {generated_value}, Diff: {diff_pct:.1f}%",
                        success=success
                    ))
                else:
                    results.append(TestResult(
                        field_name=f"comparison_{generated_field}",
                        source="comparison",
                        value="Missing data for comparison",
                        success=False
                    ))
            
        except Exception as e:
            logger.error(f"Sample comparison failed: {e}")
            results.append(TestResult(
                field_name="sample_comparison",
                source="comparison",
                value=None,
                success=False,
                error_message=str(e)
            ))
            self.errors.append(f"Sample comparison error: {str(e)}")
        
        return results
    
    def generate_test_report(self) -> str:
        """Generate a comprehensive test report"""
        logger.info("Generating comprehensive test report...")
        
        report = []
        report.append("=" * 80)
        report.append("PETERS FAMILY COMPASS GENERATION PIPELINE TEST REPORT")
        report.append("=" * 80)
        report.append(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("")
        
        # Summary statistics
        total_tests = len(self.test_results)
        passed_tests = len([r for r in self.test_results if r.success])
        failed_tests = total_tests - passed_tests
        
        report.append("SUMMARY")
        report.append("-" * 40)
        report.append(f"Total Tests: {total_tests}")
        report.append(f"Passed: {passed_tests}")
        report.append(f"Failed: {failed_tests}")
        report.append(f"Success Rate: {(passed_tests/total_tests*100):.1f}%" if total_tests > 0 else "N/A")
        report.append("")
        
        # Group results by source
        sources = {}
        for result in self.test_results:
            if result.source not in sources:
                sources[result.source] = {"passed": 0, "failed": 0, "results": []}
            
            if result.success:
                sources[result.source]["passed"] += 1
            else:
                sources[result.source]["failed"] += 1
            
            sources[result.source]["results"].append(result)
        
        # Report by source
        for source, data in sources.items():
            total = data["passed"] + data["failed"]
            success_rate = (data["passed"] / total * 100) if total > 0 else 0
            
            report.append(f"{source.upper()} RESULTS ({success_rate:.1f}% success)")
            report.append("-" * 40)
            
            for result in data["results"]:
                status = "✓" if result.success else "✗"
                value_str = str(result.value) if result.value is not None else "None"
                if len(value_str) > 50:
                    value_str = value_str[:47] + "..."
                
                report.append(f"{status} {result.field_name}: {value_str}")
                if result.error_message:
                    report.append(f"    Error: {result.error_message}")
            
            report.append("")
        
        # Field source analysis
        report.append("FIELD SOURCE ANALYSIS")
        report.append("-" * 40)
        api_fields = [r for r in self.test_results if r.source in ["redtail_api", "orion_api"] and r.success]
        manual_fields = [r for r in self.test_results if r.source == "manual_entry"]
        calculated_fields = [r for r in self.test_results if r.source == "calculated" and r.success]
        
        report.append(f"Successfully pulled from APIs: {len(api_fields)} fields")
        if api_fields:
            report.append("  " + ", ".join([r.field_name for r in api_fields[:10]]))
            if len(api_fields) > 10:
                report.append(f"  ... and {len(api_fields)-10} more")
        
        report.append(f"Requiring manual entry: {len(manual_fields)} fields")
        if manual_fields:
            report.append("  " + ", ".join([r.field_name for r in manual_fields[:10]]))
            if len(manual_fields) > 10:
                report.append(f"  ... and {len(manual_fields)-10} more")
        
        report.append(f"Successfully calculated: {len(calculated_fields)} fields")
        if calculated_fields:
            report.append("  " + ", ".join([r.field_name for r in calculated_fields[:10]]))
            if len(calculated_fields) > 10:
                report.append(f"  ... and {len(calculated_fields)-10} more")
        
        report.append("")
        
        # Errors summary
        if self.errors:
            report.append("ERRORS ENCOUNTERED")
            report.append("-" * 40)
            for i, error in enumerate(self.errors, 1):
                report.append(f"{i}. {error}")
            report.append("")
        
        # Recommendations
        report.append("RECOMMENDATIONS")
        report.append("-" * 40)
        
        # API connectivity recommendations
        redtail_working = any(r.success for r in self.test_results if r.source == "redtail_api")
        orion_working = any(r.success for r in self.test_results if r.source == "orion_api")
        
        if not redtail_working:
            report.append("• Fix Redtail API connectivity - no successful API calls detected")
        else:
            report.append("• Redtail API is working - consider expanding data extraction")
        
        if not orion_working:
            report.append("• Fix Orion API connectivity or configuration")
        else:
            report.append("• Orion API is working - enhance account data mapping")
        
        # Data quality recommendations
        calculation_success = any(r.success for r in self.test_results if r.source == "calculated")
        if calculation_success:
            report.append("• Calculation engine is working well")
        else:
            report.append("• Review calculation engine - no successful calculations detected")
        
        # Next steps
        report.append("")
        report.append("NEXT STEPS")
        report.append("-" * 40)
        report.append("1. Address API connectivity issues identified above")
        report.append("2. Implement automated field mapping for successful API fields")
        report.append("3. Create UI forms for required manual entry fields")
        report.append("4. Enhance calculation engine based on successful test results")
        report.append("5. Develop validation rules for Compass document generation")
        
        report.append("")
        report.append("=" * 80)
        
        return "\n".join(report)
    
    def run_full_pipeline_test(self) -> str:
        """Run the complete pipeline test and return comprehensive report"""
        logger.info("Starting Peters Compass pipeline test...")
        
        try:
            # Step 1: Load sample data
            self.load_peters_sample_data()
            
            # Step 2: Test Redtail search
            redtail_search_results = self.test_redtail_search()
            self.test_results.extend(redtail_search_results)
            
            # Step 3: Test Redtail activities
            redtail_activity_results = self.test_redtail_activities()
            self.test_results.extend(redtail_activity_results)
            
            # Step 4: Test Orion integration
            orion_results = self.test_orion_integration()
            self.test_results.extend(orion_results)
            
            # Step 5: Simulate manual data entry
            manual_data = self.simulate_manual_data_entry()
            for field, value in manual_data.items():
                self.test_results.append(TestResult(
                    field_name=field,
                    source="manual_entry",
                    value=value,
                    success=True
                ))
            
            # Step 6: Test calculation engine
            calculation_results = self.test_calculation_engine(manual_data)
            self.test_results.extend(calculation_results)
            
            # Step 7: Test compass generation
            compass_results = self.test_compass_generation(manual_data)
            self.test_results.extend(compass_results)
            
            # Step 8: Compare with sample data
            comparison_results = self.compare_with_sample_data()
            self.test_results.extend(comparison_results)
            
            # Generate final report
            return self.generate_test_report()
            
        except Exception as e:
            logger.error(f"Pipeline test failed: {e}")
            traceback.print_exc()
            self.errors.append(f"Pipeline test error: {str(e)}")
            return self.generate_test_report()

def main():
    """Main function to run the Peters Compass pipeline test"""
    print("Peters Family Compass Generation Pipeline Test")
    print("=" * 60)
    
    tester = PetersCompassTester()
    report = tester.run_full_pipeline_test()
    
    # Print report to console
    print(report)
    
    # Save report to file
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_filename = f"peters_compass_test_report_{timestamp}.txt"
    
    with open(report_filename, 'w') as f:
        f.write(report)
    
    print(f"\nDetailed report saved to: {report_filename}")
    
    # Return summary for automation
    total_tests = len(tester.test_results)
    passed_tests = len([r for r in tester.test_results if r.success])
    success_rate = (passed_tests / total_tests * 100) if total_tests > 0 else 0
    
    print(f"\nTest Summary: {passed_tests}/{total_tests} tests passed ({success_rate:.1f}% success rate)")
    
    return success_rate >= 70  # Consider test successful if 70%+ pass rate

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)