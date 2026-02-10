"""
Service for exporting Compass documents to Excel format.

This service generates professional Excel documents with:
- Client information
- Portfolio summary
- Income planning
- Tax calculations
- Estate planning details
- Meeting notes
"""
import os
import io
import logging
from typing import Dict, Any, Optional, Tuple
from datetime import datetime, date
from decimal import Decimal
import openpyxl
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.page import PageMargins

logger = logging.getLogger(__name__)


class ExcelExportService:
    """Service for generating Excel exports of Compass documents."""
    
    def __init__(self):
        self.workbook = None
        self.colors = {
            'header': '003366',  # Dark blue
            'subheader': '4472C4',  # Medium blue
            'accent': 'E7E6E6',  # Light gray
            'positive': '70AD47',  # Green
            'warning': 'FFC000',  # Yellow
            'negative': 'FF0000'  # Red
        }

    def _flatten_compass_data(self, compass_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Transform nested compass payload structure into flat structure for Excel export.

        Args:
            compass_data: Nested compass payload from database

        Returns:
            Flattened data dictionary
        """
        flat_data = {}

        # Extract household data
        household = compass_data.get('household', {})
        meeting = compass_data.get('meeting', {})

        # Client information
        clients = household.get('clients', [])
        if clients:
            primary_client = clients[0]
            flat_data['client_name'] = f"{primary_client.get('firstName', '')} {primary_client.get('lastName', '')}".strip()
            flat_data['client_first_name'] = primary_client.get('firstName', 'N/A')
            flat_data['client_last_name'] = primary_client.get('lastName', 'N/A')
            flat_data['client_dob'] = primary_client.get('dateOfBirth', 'N/A')
            flat_data['client_age'] = self._calculate_age(primary_client.get('dateOfBirth'))
            flat_data['client_email'] = primary_client.get('email', 'N/A')
            flat_data['client_phone'] = primary_client.get('phone', 'N/A')
            flat_data['date_of_retirement'] = primary_client.get('dateOfRetirement', 'N/A')
            flat_data['is_vulnerable'] = primary_client.get('isVulnerable', False)
            flat_data['is_tax_sensitive'] = primary_client.get('isTaxSensitive', False)

            # Spouse information if exists
            if len(clients) > 1:
                spouse = clients[1]
                flat_data['spouse_name'] = f"{spouse.get('firstName', '')} {spouse.get('lastName', '')}".strip()
                flat_data['spouse_dob'] = spouse.get('dateOfBirth', 'N/A')
                flat_data['spouse_age'] = self._calculate_age(spouse.get('dateOfBirth'))

        # Contact information
        contact_info = household.get('contactInfo', {})
        flat_data['email'] = contact_info.get('email') or flat_data.get('client_email', 'N/A')
        flat_data['phone'] = contact_info.get('phone') or flat_data.get('client_phone', 'N/A')
        flat_data['address'] = contact_info.get('address', 'N/A')
        flat_data['client_since'] = contact_info.get('clientSince', 'N/A')

        # Portfolio information
        accounts = household.get('accounts', [])
        flat_data['accounts'] = accounts
        flat_data['total_accounts'] = len(accounts)

        total_value = sum(float(acc.get('balance', 0)) for acc in accounts)
        flat_data['total_portfolio_value'] = total_value

        # Separate qualified and non-qualified assets
        qualified_value = sum(
            float(acc.get('balance', 0))
            for acc in accounts
            if acc.get('accountType', '').upper() in ['IRA', 'ROTH IRA', '401K', '403B', 'SEP IRA']
        )
        flat_data['qualified_assets'] = qualified_value
        flat_data['non_qualified_assets'] = total_value - qualified_value

        # Income planning
        income_dept = household.get('incomeDepartment', {})
        flat_data['income_years'] = income_dept.get('desiredIncomeYears', 0)
        flat_data['current_income_years'] = income_dept.get('currentIncomeYears', 0)
        flat_data['withdrawal_rate'] = income_dept.get('withdrawalRate10YearPercentage', 0)
        flat_data['income_need_travel'] = income_dept.get('incomeNeedTravel', 0)
        flat_data['financial_goals'] = income_dept.get('financialGoals', '')
        flat_data['other_goals'] = income_dept.get('otherGoalsAndNotes', '')
        flat_data['income_explanation'] = income_dept.get('explanation', '')
        flat_data['wealth_coach_notes'] = income_dept.get('wealthCoachNotes', '')

        # Comfort spectrum
        comfort_spectrum = income_dept.get('comfortSpectrum', {})
        if comfort_spectrum.get('isInAlignment'):
            flat_data['comfort_spectrum'] = 'green'
        elif comfort_spectrum.get('isOnFile'):
            flat_data['comfort_spectrum'] = 'yellow'
        else:
            flat_data['comfort_spectrum'] = 'unknown'

        # Estate planning
        estate_plan = household.get('estatePlan', {})
        flat_data['has_estate_plan'] = estate_plan.get('hasPlan', False)
        flat_data['estate_managed_by_evexia'] = estate_plan.get('isManagedByEvexia', False)
        flat_data['estate_docs_on_file'] = estate_plan.get('areDocumentsOnFile', False)
        flat_data['estate_docs_location'] = estate_plan.get('estateDocsLocation', 'N/A')

        # Power of Attorney
        poa = estate_plan.get('powerOfAttorney', {})
        flat_data['has_financial_poa'] = poa.get('hasFinancialPOA', False)
        flat_data['financial_poa_name'] = poa.get('financialPOAName', 'N/A')
        flat_data['has_healthcare_poa'] = poa.get('hasHealthcarePOA', False)
        flat_data['healthcare_poa_name'] = poa.get('healthcarePOAName', 'N/A')

        # Net worth and other household data
        net_worth = household.get('netWorth', {})
        flat_data['net_worth'] = net_worth.get('amount', 0) if isinstance(net_worth, dict) else net_worth
        flat_data['net_worth_date'] = net_worth.get('asOfDate', 'N/A') if isinstance(net_worth, dict) else 'N/A'

        flat_data['primary_residence_value'] = household.get('primaryResidenceValue', 0)
        flat_data['risk_profile'] = household.get('riskProfile', 'N/A')

        # Meeting information
        flat_data['meeting_date'] = meeting.get('date', datetime.now().strftime("%Y-%m-%d"))
        flat_data['meeting_id'] = meeting.get('id', 'N/A')
        flat_data['team_notes'] = meeting.get('teamNotes', '')
        flat_data['meeting_attendees'] = meeting.get('attendees', [])
        flat_data['prepared_by'] = meeting.get('preparedBy', [])

        return flat_data

    def _calculate_age(self, dob_str: Optional[str]) -> str:
        """Calculate age from date of birth string."""
        if not dob_str or dob_str == 'N/A':
            return 'N/A'

        try:
            if isinstance(dob_str, str):
                dob = datetime.strptime(dob_str, "%Y-%m-%d").date()
            elif isinstance(dob_str, date):
                dob = dob_str
            else:
                return 'N/A'

            today = date.today()
            age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
            return str(age)
        except (ValueError, AttributeError):
            return 'N/A'

    def generate_compass_excel(self, compass_data: Dict[str, Any]) -> bytes:
        """
        Generate an Excel file from compass data.
        
        Args:
            compass_data: Dictionary containing all compass information
            
        Returns:
            Bytes of the Excel file
        """
        try:
            # Flatten the nested compass data structure
            flat_data = self._flatten_compass_data(compass_data)

            # Create workbook
            self.workbook = Workbook()

            # Remove default sheet
            default_sheet = self.workbook.active
            self.workbook.remove(default_sheet)

            # Create sheets using flattened data
            self._create_summary_sheet(flat_data)
            self._create_portfolio_sheet(flat_data)
            self._create_income_planning_sheet(flat_data)
            self._create_tax_planning_sheet(flat_data)
            self._create_estate_planning_sheet(flat_data)
            self._create_meeting_notes_sheet(flat_data)
            
            # Save to bytes
            output = io.BytesIO()
            self.workbook.save(output)
            output.seek(0)
            
            return output.getvalue()
            
        except Exception as e:
            logger.error(f"Error generating Excel document: {str(e)}")
            raise
    
    def _create_summary_sheet(self, data: Dict[str, Any]):
        """Create executive summary sheet."""
        ws = self.workbook.create_sheet("Executive Summary")
        
        # Title
        ws['A1'] = "COMPASS 2.0 - Executive Summary"
        ws['A1'].font = Font(size=16, bold=True, color=self.colors['header'])
        ws.merge_cells('A1:F1')
        
        # Meeting info
        row = 3
        ws[f'A{row}'] = "Meeting Date:"
        ws[f'B{row}'] = datetime.now().strftime("%B %d, %Y")
        ws[f'D{row}'] = "Prepared By:"
        ws[f'E{row}'] = ', '.join(data.get('prepared_by', ['Advisor']))
        
        row += 1
        ws[f'A{row}'] = "Attendees:"
        ws[f'B{row}'] = ', '.join(data.get('meeting_attendees', ['Client']))
        
        # Client Profile
        row += 2
        ws[f'A{row}'] = "CLIENT PROFILE"
        ws[f'A{row}'].font = Font(size=12, bold=True, color=self.colors['subheader'])
        ws.merge_cells(f'A{row}:F{row}')
        
        row += 1
        ws[f'A{row}'] = "Name:"
        ws[f'B{row}'] = data.get('client_name', 'N/A')
        ws[f'D{row}'] = "Age:"
        ws[f'E{row}'] = data.get('client_age', 'N/A')
        
        row += 1
        ws[f'A{row}'] = "Email:"
        ws[f'B{row}'] = data.get('email', 'N/A')
        ws[f'D{row}'] = "Phone:"
        ws[f'E{row}'] = data.get('phone', 'N/A')
        
        # Portfolio Summary
        row += 2
        ws[f'A{row}'] = "PORTFOLIO SUMMARY"
        ws[f'A{row}'].font = Font(size=12, bold=True, color=self.colors['subheader'])
        ws.merge_cells(f'A{row}:F{row}')
        
        row += 1
        total_value = data.get('total_portfolio_value', 0)
        ws[f'A{row}'] = "Total Portfolio Value:"
        ws[f'B{row}'] = f"${total_value:,.2f}" if isinstance(total_value, (int, float)) else str(total_value)
        ws[f'B{row}'].font = Font(bold=True, color=self.colors['positive'])
        
        row += 1
        ws[f'A{row}'] = "Qualified Assets:"
        ws[f'B{row}'] = f"${data.get('qualified_assets', 0):,.2f}" if data.get('qualified_assets') else 'N/A'
        ws[f'D{row}'] = "Non-Qualified:"
        ws[f'E{row}'] = f"${data.get('non_qualified_assets', 0):,.2f}" if data.get('non_qualified_assets') else 'N/A'
        
        # Income Planning
        row += 2
        ws[f'A{row}'] = "INCOME PLANNING"
        ws[f'A{row}'].font = Font(size=12, bold=True, color=self.colors['subheader'])
        ws.merge_cells(f'A{row}:F{row}')
        
        row += 1
        ws[f'A{row}'] = "Income Years:"
        ws[f'B{row}'] = f"{data.get('income_years', 0):.1f}" if data.get('income_years') else 'N/A'
        ws[f'D{row}'] = "Comfort Spectrum:"
        
        comfort = data.get('comfort_spectrum', 'unknown')
        ws[f'E{row}'] = comfort.upper() if comfort else 'N/A'
        if comfort == 'green':
            ws[f'E{row}'].font = Font(color=self.colors['positive'])
        elif comfort == 'yellow':
            ws[f'E{row}'].font = Font(color=self.colors['warning'])
        elif comfort == 'red':
            ws[f'E{row}'].font = Font(color=self.colors['negative'])
        
        # Format columns
        self._format_sheet(ws)
    
    def _create_portfolio_sheet(self, data: Dict[str, Any]):
        """Create detailed portfolio sheet."""
        ws = self.workbook.create_sheet("Portfolio Details")
        
        # Title
        ws['A1'] = "Portfolio Details"
        ws['A1'].font = Font(size=16, bold=True, color=self.colors['header'])
        ws.merge_cells('A1:E1')
        
        # Account summary table
        row = 3
        headers = ['Account Type', 'Balance', 'Percentage', 'Status', 'Notes']
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=row, column=col, value=header)
            cell.font = Font(bold=True, color='FFFFFF')
            cell.fill = PatternFill(start_color=self.colors['header'], end_color=self.colors['header'], fill_type='solid')
            cell.alignment = Alignment(horizontal='center')
        
        # Add account data
        row += 1
        accounts = [
            ('IRA', data.get('ira_balance', 0)),
            ('Roth IRA', data.get('roth_balance', 0)),
            ('Trust', data.get('trust_balance', 0)),
            ('Joint', data.get('joint_balance', 0))
        ]
        
        total = sum(balance for _, balance in accounts if balance)
        
        for account_type, balance in accounts:
            if balance:
                ws.cell(row=row, column=1, value=account_type)
                ws.cell(row=row, column=2, value=f"${balance:,.2f}")
                if total > 0:
                    ws.cell(row=row, column=3, value=f"{(balance/total)*100:.1f}%")
                ws.cell(row=row, column=4, value="Active")
                row += 1
        
        # Total row
        ws.cell(row=row, column=1, value="TOTAL").font = Font(bold=True)
        ws.cell(row=row, column=2, value=f"${total:,.2f}").font = Font(bold=True)
        
        self._format_sheet(ws)
    
    def _create_income_planning_sheet(self, data: Dict[str, Any]):
        """Create income planning sheet."""
        ws = self.workbook.create_sheet("Income Planning")
        
        ws['A1'] = "Income Planning Analysis"
        ws['A1'].font = Font(size=16, bold=True, color=self.colors['header'])
        ws.merge_cells('A1:E1')
        
        # Income metrics
        row = 3
        metrics = [
            ('Current Income Years', data.get('income_years')),
            ('Desired Income Years', data.get('desiredIncomeYears')),
            ('Monthly Distribution', data.get('monthly_distribution')),
            ('Annual Distribution', data.get('annual_distribution')),
            ('Distribution Rate', data.get('distribution_rate')),
            ('Social Security Income', data.get('social_security_income')),
            ('Other Income', data.get('other_income'))
        ]
        
        for metric_name, value in metrics:
            ws.cell(row=row, column=1, value=metric_name)
            if value is not None:
                if 'distribution' in metric_name.lower() or 'income' in metric_name.lower():
                    ws.cell(row=row, column=2, value=f"${value:,.2f}" if isinstance(value, (int, float)) else str(value))
                elif 'rate' in metric_name.lower():
                    ws.cell(row=row, column=2, value=f"{value:.2f}%" if isinstance(value, (int, float)) else str(value))
                else:
                    ws.cell(row=row, column=2, value=str(value))
            else:
                ws.cell(row=row, column=2, value="N/A")
            row += 1
        
        self._format_sheet(ws)
    
    def _create_tax_planning_sheet(self, data: Dict[str, Any]):
        """Create tax planning sheet."""
        ws = self.workbook.create_sheet("Tax Planning")
        
        ws['A1'] = "Tax Planning Analysis"
        ws['A1'].font = Font(size=16, bold=True, color=self.colors['header'])
        ws.merge_cells('A1:E1')
        
        # Tax information
        row = 3
        tax_items = [
            ('Estimated Tax Bracket', data.get('tax_bracket')),
            ('Effective Tax Rate', data.get('effective_tax_rate')),
            ('Current Year RMD', data.get('current_year_rmd')),
            ('Next Year RMD', data.get('next_year_rmd')),
            ('Monthly RMD', data.get('monthly_rmd')),
            ('SS Taxable Amount', data.get('ss_taxable_amount')),
            ('Medicare IRMAA', data.get('medicare_irmaa_bracket')),
            ('QCD Eligible Amount', data.get('qcd_eligible_amount'))
        ]
        
        for item_name, value in tax_items:
            ws.cell(row=row, column=1, value=item_name)
            if value is not None:
                if 'rmd' in item_name.lower() or 'amount' in item_name.lower():
                    ws.cell(row=row, column=2, value=f"${value:,.2f}" if isinstance(value, (int, float)) else str(value))
                elif 'rate' in item_name.lower():
                    ws.cell(row=row, column=2, value=f"{value:.2f}%" if isinstance(value, (int, float)) else str(value))
                else:
                    ws.cell(row=row, column=2, value=str(value))
            else:
                ws.cell(row=row, column=2, value="N/A")
            row += 1
        
        self._format_sheet(ws)
    
    def _create_estate_planning_sheet(self, data: Dict[str, Any]):
        """Create estate planning sheet."""
        ws = self.workbook.create_sheet("Estate Planning")
        
        ws['A1'] = "Estate Planning Summary"
        ws['A1'].font = Font(size=16, bold=True, color=self.colors['header'])
        ws.merge_cells('A1:E1')
        
        # Estate planning items
        row = 3
        estate_items = [
            ('Estate Plan in Place', 'Yes' if data.get('estate_plan_in_place') else 'No'),
            ('Done Through Evexia', 'Yes' if data.get('estate_done_through_evexia') else 'No'),
            ('Documents on File', 'Yes' if data.get('estate_documents_on_file') else 'No'),
            ('Beneficiary Review Date', data.get('beneficiary_review_date')),
            ('POA Status', data.get('poa_status')),
            ('Trust Status', data.get('trust_documents_status')),
            ('Estate Notes', data.get('estate_notes'))
        ]
        
        for item_name, value in estate_items:
            ws.cell(row=row, column=1, value=item_name)
            ws.cell(row=row, column=2, value=str(value) if value else "N/A")
            row += 1
        
        self._format_sheet(ws)
    
    def _create_meeting_notes_sheet(self, data: Dict[str, Any]):
        """Create meeting notes sheet."""
        ws = self.workbook.create_sheet("Meeting Notes")
        
        ws['A1'] = "Meeting Notes & Action Items"
        ws['A1'].font = Font(size=16, bold=True, color=self.colors['header'])
        ws.merge_cells('A1:E1')
        
        # Meeting summary
        row = 3
        ws[f'A{row}'] = "MEETING SUMMARY"
        ws[f'A{row}'].font = Font(bold=True, color=self.colors['subheader'])
        ws.merge_cells(f'A{row}:E{row}')
        
        row += 1
        summary = data.get('meeting_summary', data.get('notes', 'No summary available'))
        ws[f'A{row}'] = summary
        ws.merge_cells(f'A{row}:E{row+3}')
        ws[f'A{row}'].alignment = Alignment(wrap_text=True, vertical='top')
        
        # We Did
        row += 5
        ws[f'A{row}'] = "WE DID"
        ws[f'A{row}'].font = Font(bold=True, color=self.colors['subheader'])
        we_did = data.get('we_did', [])
        for item in we_did if isinstance(we_did, list) else []:
            row += 1
            if isinstance(item, dict):
                ws[f'A{row}'] = f"• {item.get('description', '')}"
            else:
                ws[f'A{row}'] = f"• {item}"
        
        # They Did
        row += 2
        ws[f'A{row}'] = "THEY DID"
        ws[f'A{row}'].font = Font(bold=True, color=self.colors['subheader'])
        they_did = data.get('they_did', [])
        for item in they_did if isinstance(they_did, list) else []:
            row += 1
            if isinstance(item, dict):
                ws[f'A{row}'] = f"• {item.get('description', '')}"
            else:
                ws[f'A{row}'] = f"• {item}"
        
        # Next Meeting Actions
        row += 2
        ws[f'A{row}'] = "NEXT MEETING ACTIONS"
        ws[f'A{row}'].font = Font(bold=True, color=self.colors['subheader'])
        next_actions = data.get('next_meeting_actions', [])
        for action in next_actions if isinstance(next_actions, list) else []:
            row += 1
            if isinstance(action, dict):
                ws[f'A{row}'] = f"☐ {action.get('action', '')}"
            else:
                ws[f'A{row}'] = f"☐ {action}"
        
        self._format_sheet(ws)
    
    def _format_sheet(self, ws):
        """Apply consistent formatting to a worksheet."""
        # Set column widths
        for col in range(1, 10):
            column_letter = get_column_letter(col)
            if col == 1:
                ws.column_dimensions[column_letter].width = 30
            else:
                ws.column_dimensions[column_letter].width = 20
        
        # Set page margins
        ws.page_margins = PageMargins(left=0.7, right=0.7, top=0.75, bottom=0.75)
        
        # Add borders to all cells with content
        thin_border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )
        
        for row in ws.iter_rows():
            for cell in row:
                if cell.value:
                    if not cell.border or not any([cell.border.left, cell.border.right, cell.border.top, cell.border.bottom]):
                        cell.border = thin_border


# Singleton instance
excel_export_service = ExcelExportService()