#!/usr/bin/env python3
"""
Test script for Excel export functionality.
Run this to test the Excel export with sample data.
"""

import json
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Sample compass data based on reference documents
SAMPLE_COMPASS_DATA = {
    "id": "test-compass-123",
    "status": "finalized", 
    "createdAt": "2024-01-15T10:00:00Z",
    "updatedAt": "2024-01-15T14:30:00Z",
    
    # Client Information
    "client_name": "John & Jane Smith",
    "client_age": "65 & 63",
    "email": "smiths@example.com",
    "phone": "(555) 123-4567",
    "date_of_birth": "1959-03-15",
    
    # Meeting Information
    "meeting_date": "2024-01-15",
    "meeting_attendees": ["John Smith", "Jane Smith", "Ben (Advisor)", "Jessica (Assistant)"],
    "prepared_by": ["Ben", "Jessica"],
    "last_meeting": "2023-10-15",
    
    # Portfolio Information
    "total_portfolio_value": 2500000,
    "qualified_assets": 1800000,
    "non_qualified_assets": 700000,
    "ira_balance": 1200000,
    "roth_balance": 150000,
    "trust_balance": 450000,
    "joint_balance": 700000,
    
    # Income Planning
    "income_years": 42.5,
    "desiredIncomeYears": 40,
    "monthly_distribution": 8500,
    "annual_distribution": 102000,
    "distribution_rate": 4.08,
    "social_security_income": 48000,
    "other_income": 12000,
    "comfort_spectrum": "green",
    
    # Tax Planning
    "tax_bracket": "24%",
    "effective_tax_rate": 18.5,
    "current_year_rmd": 68493,
    "next_year_rmd": 71234,
    "monthly_rmd": 5708,
    "ss_taxable_amount": 40800,
    "medicare_irmaa_bracket": "Standard",
    "qcd_eligible_amount": 100000,
    
    # Estate Planning
    "estate_plan_in_place": True,
    "estate_done_through_evexia": True,
    "estate_documents_on_file": True,
    "beneficiary_review_date": "2023-06-15",
    "poa_status": "Current - On File",
    "trust_documents_status": "Revocable Trust - Updated 2023",
    "estate_notes": "All documents reviewed and updated in June 2023",
    
    # Meeting Notes
    "meeting_summary": "Quarterly review meeting. Discussed portfolio performance, income strategy adjustments, and upcoming RMDs. Clients are comfortable with current allocation and income plan.",
    
    "we_did": [
        {"description": "Reviewed Q4 portfolio performance (+8.2%)"},
        {"description": "Calculated 2024 RMD requirements"},
        {"description": "Updated beneficiary designations on IRA accounts"},
        {"description": "Discussed QCD strategy for charitable giving"}
    ],
    
    "they_did": [
        {"description": "Completed estate plan updates with attorney"},
        {"description": "Set up automated monthly distributions"},
        {"description": "Met with CPA regarding tax planning"}
    ],
    
    "next_meeting_actions": [
        {"action": "Schedule Roth conversion analysis"},
        {"action": "Review Medicare IRMAA thresholds"},
        {"action": "Update financial plan with new spending goals"},
        {"action": "Prepare year-end tax projection"}
    ],
    
    # Additional fields
    "notes": "Clients are in excellent financial position. Consider increasing equity allocation slightly given extended time horizon.",
    "vulnerableStatus": "None identified",
    "hasVulnerableStatus": False
}

def test_excel_export():
    """Test the Excel export service with sample data."""
    try:
        from src.services.excel_export_service import excel_export_service
        
        print("Testing Excel export with sample compass data...")
        
        # Generate Excel file
        excel_bytes = excel_export_service.generate_compass_excel(SAMPLE_COMPASS_DATA)
        
        # Save to file
        output_file = "test_compass_export.xlsx"
        with open(output_file, 'wb') as f:
            f.write(excel_bytes)
        
        print(f"✓ Excel file generated successfully: {output_file}")
        print(f"  File size: {len(excel_bytes):,} bytes")
        
        # Try to open and verify the file
        try:
            import openpyxl
            wb = openpyxl.load_workbook(output_file)
            sheets = wb.sheetnames
            print(f"✓ Excel file is valid")
            print(f"  Sheets created: {', '.join(sheets)}")
            
            # Verify expected sheets exist
            expected_sheets = [
                "Executive Summary",
                "Portfolio Details", 
                "Income Planning",
                "Tax Planning",
                "Estate Planning",
                "Meeting Notes"
            ]
            
            for sheet in expected_sheets:
                if sheet in sheets:
                    print(f"  ✓ {sheet} sheet exists")
                else:
                    print(f"  ✗ {sheet} sheet missing!")
            
            wb.close()
            
        except Exception as e:
            print(f"✗ Error validating Excel file: {str(e)}")
        
        return True
        
    except ImportError as e:
        print(f"✗ Import error: {str(e)}")
        print("\nMake sure to install openpyxl:")
        print("  pip install openpyxl")
        return False
        
    except Exception as e:
        print(f"✗ Error during test: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_excel_export()
    sys.exit(0 if success else 1)