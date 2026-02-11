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

    def _get_client(self, data: Dict[str, Any], index: int = 0) -> Dict[str, Any]:
        """Get client by index from household.clients array."""
        try:
            return data.get('household', {}).get('clients', [])[index] or {}
        except (IndexError, KeyError):
            return {}

    def _get_account(self, data: Dict[str, Any], index: int = 0) -> Dict[str, Any]:
        """Get account by index from household.accounts array."""
        try:
            return data.get('household', {}).get('accounts', [])[index] or {}
        except (IndexError, KeyError):
            return {}

    def _get_household(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Get household data."""
        return data.get('household', {})

    def _get_meeting(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Get meeting data."""
        return data.get('meeting', {})

    def _get_calculations(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Get calculations data."""
        return data.get('calculations', {})
    
    def generate_compass_excel(self, compass_data: Dict[str, Any]) -> bytes:
        """
        Generate an Excel file from compass data.
        
        Args:
            compass_data: Dictionary containing all compass information
            
        Returns:
            Bytes of the Excel file
        """
        try:
            # Create workbook
            self.workbook = Workbook()
            
            # Remove default sheet
            default_sheet = self.workbook.active
            self.workbook.remove(default_sheet)
            
            # Create sheets
            self._create_summary_sheet(compass_data)
            self._create_portfolio_sheet(compass_data)
            self._create_income_planning_sheet(compass_data)
            self._create_tax_planning_sheet(compass_data)
            self._create_estate_planning_sheet(compass_data)
            self._create_meeting_notes_sheet(compass_data)
            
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

        # Get data sections
        household = self._get_household(data)
        meeting = self._get_meeting(data)
        client1 = self._get_client(data, 0)
        client2 = self._get_client(data, 1)
        calculations = self._get_calculations(data)

        # Title
        ws['A1'] = "COMPASS 2.0 - Executive Summary"
        ws['A1'].font = Font(size=16, bold=True, color=self.colors['header'])
        ws.merge_cells('A1:F1')

        # Meeting info
        row = 3
        ws[f'A{row}'] = "Meeting Date:"
        meeting_date = meeting.get('date', datetime.now().strftime("%Y-%m-%d"))
        if isinstance(meeting_date, str):
            try:
                meeting_date = datetime.fromisoformat(meeting_date.replace('Z', '+00:00'))
                ws[f'B{row}'] = meeting_date.strftime("%B %d, %Y")
            except:
                ws[f'B{row}'] = meeting_date
        else:
            ws[f'B{row}'] = str(meeting_date)

        ws[f'D{row}'] = "Prepared By:"
        prepared_by = meeting.get('preparedBy', ['Advisor'])
        ws[f'E{row}'] = ', '.join(prepared_by) if isinstance(prepared_by, list) else str(prepared_by)

        row += 1
        ws[f'A{row}'] = "Attendees:"
        attendees = meeting.get('attendees', ['Client'])
        ws[f'B{row}'] = ', '.join(attendees) if isinstance(attendees, list) else str(attendees)

        # Client Profile
        row += 2
        ws[f'A{row}'] = "CLIENT PROFILE"
        ws[f'A{row}'].font = Font(size=12, bold=True, color=self.colors['subheader'])
        ws.merge_cells(f'A{row}:F{row}')

        row += 1
        ws[f'A{row}'] = "Primary Client:"
        client_name = f"{client1.get('firstName', '')} {client1.get('lastName', '')}".strip() or 'N/A'
        ws[f'B{row}'] = client_name
        ws[f'D{row}'] = "Age:"
        ws[f'E{row}'] = client1.get('age', 'N/A')

        row += 1
        ws[f'A{row}'] = "Spouse:"
        spouse_name = f"{client2.get('firstName', '')} {client2.get('lastName', '')}".strip() or 'N/A'
        ws[f'B{row}'] = spouse_name
        ws[f'D{row}'] = "Age:"
        ws[f'E{row}'] = client2.get('age', 'N/A')

        row += 1
        ws[f'A{row}'] = "Email:"
        ws[f'B{row}'] = client1.get('email') or client2.get('email', 'N/A')
        contact_info = household.get('contactInfo', {})
        ws[f'D{row}'] = "Phone:"
        ws[f'E{row}'] = contact_info.get('phone', 'N/A')

        # Portfolio Summary
        row += 2
        ws[f'A{row}'] = "PORTFOLIO SUMMARY"
        ws[f'A{row}'].font = Font(size=12, bold=True, color=self.colors['subheader'])
        ws.merge_cells(f'A{row}:F{row}')

        row += 1
        # Calculate total from accounts
        accounts = household.get('accounts', [])
        total_value = sum(float(acc.get('balance', 0)) for acc in accounts)
        qualified_total = sum(float(acc.get('balance', 0)) for acc in accounts if acc.get('isQualified'))
        non_qualified_total = total_value - qualified_total

        ws[f'A{row}'] = "Total Portfolio Value:"
        ws[f'B{row}'] = f"${total_value:,.2f}"
        ws[f'B{row}'].font = Font(bold=True, color=self.colors['positive'])

        row += 1
        ws[f'A{row}'] = "Qualified Assets:"
        ws[f'B{row}'] = f"${qualified_total:,.2f}"
        ws[f'D{row}'] = "Non-Qualified:"
        ws[f'E{row}'] = f"${non_qualified_total:,.2f}"

        # Income Planning
        row += 2
        ws[f'A{row}'] = "INCOME PLANNING"
        ws[f'A{row}'].font = Font(size=12, bold=True, color=self.colors['subheader'])
        ws.merge_cells(f'A{row}:F{row}')

        row += 1
        income_calcs = calculations.get('incomeYears', {})
        ws[f'A{row}'] = "Income Years:"
        income_years = income_calcs.get('incomeYears', 0)
        ws[f'B{row}'] = f"{income_years:.1f}" if income_years else 'N/A'
        ws[f'D{row}'] = "Target Range:"
        ws[f'E{row}'] = income_calcs.get('targetRange', 'N/A')

        # Color code status
        status = income_calcs.get('status', '').lower()
        if 'target' in status or 'within' in status:
            ws[f'B{row}'].font = Font(color=self.colors['positive'])
        elif 'below' in status or 'low' in status:
            ws[f'B{row}'].font = Font(color=self.colors['warning'])

        row += 1
        ws[f'A{row}'] = "Monthly Distributions:"
        monthly = income_calcs.get('monthlyDistributions', 0)
        ws[f'B{row}'] = f"${monthly:,.2f}" if monthly else 'N/A'

        # Format columns
        self._format_sheet(ws)
    
    def _create_portfolio_sheet(self, data: Dict[str, Any]):
        """Create detailed portfolio sheet."""
        ws = self.workbook.create_sheet("Portfolio Details")

        # Get household data
        household = self._get_household(data)
        accounts = household.get('accounts', [])

        # Title
        ws['A1'] = "Portfolio Details"
        ws['A1'].font = Font(size=16, bold=True, color=self.colors['header'])
        ws.merge_cells('A1:G1')

        # Account summary table
        row = 3
        headers = ['Account Name', 'Account Type', 'Owner', 'Balance', 'Percentage', 'Qualified', 'Custodian']
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=row, column=col, value=header)
            cell.font = Font(bold=True, color='FFFFFF')
            cell.fill = PatternFill(start_color=self.colors['header'], end_color=self.colors['header'], fill_type='solid')
            cell.alignment = Alignment(horizontal='center')

        # Calculate total
        total = sum(float(acc.get('balance', 0)) for acc in accounts)

        # Add account data
        row += 1
        for account in accounts:
            balance = float(account.get('balance', 0))
            ws.cell(row=row, column=1, value=account.get('name', 'N/A'))
            ws.cell(row=row, column=2, value=account.get('accountType', 'N/A'))
            ws.cell(row=row, column=3, value=account.get('owner', 'N/A'))
            ws.cell(row=row, column=4, value=f"${balance:,.2f}")
            if total > 0:
                ws.cell(row=row, column=5, value=f"{(balance/total)*100:.1f}%")
            else:
                ws.cell(row=row, column=5, value="0.0%")
            ws.cell(row=row, column=6, value="Yes" if account.get('isQualified') else "No")
            ws.cell(row=row, column=7, value=account.get('custodian', 'N/A'))
            row += 1

        # Total row
        ws.cell(row=row, column=1, value="TOTAL").font = Font(bold=True)
        ws.cell(row=row, column=4, value=f"${total:,.2f}").font = Font(bold=True, color=self.colors['positive'])

        # Add account details section
        row += 3
        ws[f'A{row}'] = "ACCOUNT DETAILS"
        ws[f'A{row}'].font = Font(size=12, bold=True, color=self.colors['subheader'])
        ws.merge_cells(f'A{row}:G{row}')

        for account in accounts:
            row += 2
            ws[f'A{row}'] = account.get('name', 'N/A')
            ws[f'A{row}'].font = Font(bold=True)
            ws.merge_cells(f'A{row}:G{row}')

            row += 1
            # Distribution info
            distributions = account.get('distributions', {})
            if distributions:
                if 'monthlyGross' in distributions:
                    ws[f'A{row}'] = "Monthly Gross Distribution:"
                    ws[f'B{row}'] = f"${distributions.get('monthlyGross', 0):,.2f}"
                    ws[f'D{row}'] = "Federal Withholding:"
                    ws[f'E{row}'] = f"{distributions.get('federalWithholding', 0)}%"
                    row += 1
                    ws[f'A{row}'] = "Monthly Net:"
                    ws[f'B{row}'] = f"${distributions.get('monthlyNet', 0):,.2f}"
                    ws[f'D{row}'] = "Purpose:"
                    ws[f'E{row}'] = distributions.get('purpose', 'N/A')
                    row += 1

            # RMD info
            rmd = account.get('rmd', {})
            if rmd:
                ws[f'A{row}'] = f"RMD {rmd.get('year', 'N/A')}:"
                ws[f'B{row}'] = f"${rmd.get('required', 0):,.2f}"
                ws[f'D{row}'] = "Satisfied:"
                ws[f'E{row}'] = "Yes" if rmd.get('satisfied') else "No"
                ws[f'E{row}'].font = Font(color=self.colors['positive'] if rmd.get('satisfied') else self.colors['warning'])
                row += 1

            # Beneficiaries
            beneficiaries = account.get('beneficiariesText', '')
            if beneficiaries:
                ws[f'A{row}'] = "Beneficiaries:"
                ws[f'B{row}'] = beneficiaries
                ws.merge_cells(f'B{row}:G{row}')
                row += 1

            # Notes
            notes = account.get('notes', '')
            if notes:
                ws[f'A{row}'] = "Notes:"
                ws[f'B{row}'] = notes
                ws.merge_cells(f'B{row}:G{row}')
                row += 1

        self._format_sheet(ws)
    
    def _create_income_planning_sheet(self, data: Dict[str, Any]):
        """Create income planning sheet."""
        ws = self.workbook.create_sheet("Income Planning")

        # Get calculations data
        calculations = self._get_calculations(data)
        income_calcs = calculations.get('incomeYears', {})

        ws['A1'] = "Income Planning Analysis"
        ws['A1'].font = Font(size=16, bold=True, color=self.colors['header'])
        ws.merge_cells('A1:E1')

        # Current Status
        row = 3
        ws[f'A{row}'] = "CURRENT STATUS"
        ws[f'A{row}'].font = Font(size=12, bold=True, color=self.colors['subheader'])
        ws.merge_cells(f'A{row}:E{row}')

        row += 1
        metrics = [
            ('Total Income Accounts', income_calcs.get('totalIncomeAccounts', 0), 'currency'),
            ('Monthly Distributions', income_calcs.get('monthlyDistributions', 0), 'currency'),
            ('Annual Withdrawals', income_calcs.get('annualWithdrawals', 0), 'currency'),
            ('Income Years', income_calcs.get('incomeYears', 0), 'decimal'),
            ('Target Range', income_calcs.get('targetRange', 'N/A'), 'text'),
            ('Status', income_calcs.get('status', 'N/A'), 'text')
        ]

        for metric_name, value, format_type in metrics:
            ws.cell(row=row, column=1, value=metric_name)
            if format_type == 'currency':
                ws.cell(row=row, column=2, value=f"${value:,.2f}" if value else '$0.00')
            elif format_type == 'decimal':
                ws.cell(row=row, column=2, value=f"{value:.1f}" if value else 'N/A')
            else:
                ws.cell(row=row, column=2, value=str(value) if value else 'N/A')

            # Color code status
            if metric_name == 'Status':
                status_lower = str(value).lower()
                if 'target' in status_lower or 'within' in status_lower:
                    ws.cell(row=row, column=2).font = Font(color=self.colors['positive'])
                elif 'below' in status_lower or 'low' in status_lower:
                    ws.cell(row=row, column=2).font = Font(color=self.colors['warning'])
            row += 1

        # Account Breakdown
        row += 1
        ws[f'A{row}'] = "ACCOUNT BREAKDOWN"
        ws[f'A{row}'].font = Font(size=12, bold=True, color=self.colors['subheader'])
        ws.merge_cells(f'A{row}:E{row}')

        row += 1
        breakdown = income_calcs.get('breakdown', {})
        for account_name, balance in breakdown.items():
            ws.cell(row=row, column=1, value=account_name)
            ws.cell(row=row, column=2, value=f"${balance:,.2f}")
            row += 1

        # Recommended Actions
        recommended_sweep = calculations.get('recommendedSweep', {})
        if recommended_sweep:
            row += 1
            ws[f'A{row}'] = "RECOMMENDED SWEEP"
            ws[f'A{row}'].font = Font(size=12, bold=True, color=self.colors['subheader'])
            ws.merge_cells(f'A{row}:E{row}')

            row += 1
            sweep_items = [
                ('Amount', recommended_sweep.get('amount', 0), 'currency'),
                ('From Account', recommended_sweep.get('from', 'N/A'), 'text'),
                ('To Account', recommended_sweep.get('to', 'N/A'), 'text'),
                ('Purpose', recommended_sweep.get('purpose', 'N/A'), 'text'),
                ('New Balance', recommended_sweep.get('newBalance', 0), 'currency'),
                ('New Income Years', recommended_sweep.get('newIncomeYears', 0), 'decimal')
            ]

            for item_name, value, format_type in sweep_items:
                ws.cell(row=row, column=1, value=item_name)
                if format_type == 'currency':
                    ws.cell(row=row, column=2, value=f"${value:,.2f}" if value else '$0.00')
                elif format_type == 'decimal':
                    ws.cell(row=row, column=2, value=f"{value:.1f}" if value else 'N/A')
                else:
                    ws.cell(row=row, column=2, value=str(value) if value else 'N/A')
                row += 1

        self._format_sheet(ws)
    
    def _create_tax_planning_sheet(self, data: Dict[str, Any]):
        """Create tax planning sheet."""
        ws = self.workbook.create_sheet("Tax Planning")

        # Get calculations and household data
        calculations = self._get_calculations(data)
        household = self._get_household(data)
        tax_planning = calculations.get('taxPlanning', {})
        rmd_calcs = calculations.get('rmd', {})

        ws['A1'] = "Tax Planning Analysis"
        ws['A1'].font = Font(size=16, bold=True, color=self.colors['header'])
        ws.merge_cells('A1:E1')

        # Tax Information
        row = 3
        ws[f'A{row}'] = "TAX INFORMATION"
        ws[f'A{row}'].font = Font(size=12, bold=True, color=self.colors['subheader'])
        ws.merge_cells(f'A{row}:E{row}')

        row += 1
        tax_items = [
            ('Federal Tax Bracket', tax_planning.get('federalBracket', 'N/A')),
            ('State Tax', tax_planning.get('stateTax', 'N/A')),
            ('Current Withholding', tax_planning.get('currentWithholding', 'N/A')),
            ('Projected Underpayment', tax_planning.get('projectedUnderpayment', 'N/A')),
            ('Recommendation', tax_planning.get('recommendation', 'N/A'))
        ]

        for item_name, value in tax_items:
            ws.cell(row=row, column=1, value=item_name)
            ws.cell(row=row, column=2, value=str(value) if value else "N/A")
            row += 1

        # RMD Information
        row += 2
        ws[f'A{row}'] = "REQUIRED MINIMUM DISTRIBUTIONS (RMD)"
        ws[f'A{row}'].font = Font(size=12, bold=True, color=self.colors['subheader'])
        ws.merge_cells(f'A{row}:E{row}')

        # Process each client's RMD
        clients = household.get('clients', [])
        for idx, client in enumerate(clients):
            client_name = f"{client.get('firstName', '')} {client.get('lastName', '')}".strip()
            client_key = client.get('firstName', '').lower()

            # Get RMD data for this client
            client_rmd = rmd_calcs.get(client_key, {})
            if not client_rmd:
                continue

            row += 2
            ws[f'A{row}'] = f"{client_name}"
            ws[f'A{row}'].font = Font(bold=True)
            ws.merge_cells(f'A{row}:E{row}')

            row += 1
            rmd_items = [
                ('Age', client_rmd.get('age', 'N/A'), 'text'),
                ('Life Expectancy Factor', client_rmd.get('factor', 'N/A'), 'decimal'),
                ('Required RMD', client_rmd.get('required', 0), 'currency'),
                ('YTD Distributions', client_rmd.get('ytd', client_rmd.get('amount', 0)), 'currency'),
                ('Satisfied', 'Yes' if client_rmd.get('satisfied') else 'No', 'status')
            ]

            for item_name, value, format_type in rmd_items:
                ws.cell(row=row, column=1, value=item_name)
                if format_type == 'currency':
                    ws.cell(row=row, column=2, value=f"${value:,.2f}" if value else '$0.00')
                elif format_type == 'decimal':
                    ws.cell(row=row, column=2, value=f"{value:.2f}" if value else 'N/A')
                elif format_type == 'status':
                    ws.cell(row=row, column=2, value=str(value))
                    if value == 'Yes':
                        ws.cell(row=row, column=2).font = Font(color=self.colors['positive'])
                    else:
                        ws.cell(row=row, column=2).font = Font(color=self.colors['warning'])
                else:
                    ws.cell(row=row, column=2, value=str(value) if value else 'N/A')
                row += 1

        # Account-specific RMD details
        row += 2
        ws[f'A{row}'] = "ACCOUNT RMD DETAILS"
        ws[f'A{row}'].font = Font(size=12, bold=True, color=self.colors['subheader'])
        ws.merge_cells(f'A{row}:E{row}')

        row += 1
        accounts = household.get('accounts', [])
        for account in accounts:
            rmd = account.get('rmd', {})
            if not rmd:
                continue

            ws.cell(row=row, column=1, value=account.get('name', 'N/A'))
            ws.cell(row=row, column=2, value=f"${rmd.get('required', 0):,.2f}")
            ws.cell(row=row, column=3, value='Satisfied' if rmd.get('satisfied') else 'Pending')
            if rmd.get('satisfied'):
                ws.cell(row=row, column=3).font = Font(color=self.colors['positive'])
            else:
                ws.cell(row=row, column=3).font = Font(color=self.colors['warning'])
            row += 1

        self._format_sheet(ws)
    
    def _create_estate_planning_sheet(self, data: Dict[str, Any]):
        """Create estate planning sheet."""
        ws = self.workbook.create_sheet("Estate Planning")

        # Get household and estate data
        household = self._get_household(data)
        estate_plan = household.get('estatePlan', {})
        poa = estate_plan.get('powerOfAttorney', {})
        compliance = household.get('compliance', {})

        ws['A1'] = "Estate Planning Summary"
        ws['A1'].font = Font(size=16, bold=True, color=self.colors['header'])
        ws.merge_cells('A1:E1')

        # Power of Attorney
        row = 3
        ws[f'A{row}'] = "POWER OF ATTORNEY"
        ws[f'A{row}'].font = Font(size=12, bold=True, color=self.colors['subheader'])
        ws.merge_cells(f'A{row}:E{row}')

        row += 1
        poa_items = [
            ('Financial POA', 'Yes' if poa.get('hasFinancialPOA') else 'No'),
            ('Financial POA Name', poa.get('financialPOAName', 'N/A')),
            ('Healthcare POA', 'Yes' if poa.get('hasHealthcarePOA') else 'No'),
            ('Healthcare POA Name', poa.get('healthcarePOAName', 'N/A')),
            ('Status', poa.get('status', 'N/A')),
            ('POA on File - Evexia', 'Yes' if compliance.get('poaOnFileEvexia') else 'No'),
            ('POA on File - Custodian', 'Yes' if compliance.get('poaOnFileCustodian') else 'No')
        ]

        for item_name, value in poa_items:
            ws.cell(row=row, column=1, value=item_name)
            ws.cell(row=row, column=2, value=str(value) if value else 'N/A')
            # Color code Yes/No values
            if value in ['Yes', 'active', 'Active']:
                ws.cell(row=row, column=2).font = Font(color=self.colors['positive'])
            elif value == 'No':
                ws.cell(row=row, column=2).font = Font(color=self.colors['warning'])
            row += 1

        # Trusted Contacts
        row += 1
        ws[f'A{row}'] = "TRUSTED CONTACTS"
        ws[f'A{row}'].font = Font(size=12, bold=True, color=self.colors['subheader'])
        ws.merge_cells(f'A{row}:E{row}')

        row += 1
        trusted_contacts = estate_plan.get('trustedContacts', [])
        if trusted_contacts:
            for contact in trusted_contacts:
                name = contact.get('name', 'N/A')
                relationship = contact.get('relationship', '')
                phone = contact.get('phone', '')
                ws.cell(row=row, column=1, value=name)
                ws.cell(row=row, column=2, value=relationship)
                ws.cell(row=row, column=3, value=phone)
                row += 1
        else:
            ws.cell(row=row, column=1, value="No trusted contacts on file")
            ws.cell(row=row, column=1).font = Font(color=self.colors['warning'])
            row += 1

        # Beneficiaries
        row += 1
        ws[f'A{row}'] = "BENEFICIARIES"
        ws[f'A{row}'].font = Font(size=12, bold=True, color=self.colors['subheader'])
        ws.merge_cells(f'A{row}:E{row}')

        row += 1
        beneficiaries_text = estate_plan.get('beneficiariesText', 'N/A')
        ws.cell(row=row, column=1, value="Primary Beneficiaries:")
        ws.cell(row=row, column=2, value=beneficiaries_text)
        ws.merge_cells(f'B{row}:E{row}')

        # Estate Documents
        row += 2
        ws[f'A{row}'] = "ESTATE DOCUMENTS"
        ws[f'A{row}'].font = Font(size=12, bold=True, color=self.colors['subheader'])
        ws.merge_cells(f'A{row}:E{row}')

        row += 1
        doc_items = [
            ('Done Through Evexia', 'Yes' if estate_plan.get('doneThoughEvexia') else 'No'),
            ('Documents on File', 'Yes' if estate_plan.get('copyOnFile') else 'No'),
            ('Document Location', estate_plan.get('estateDocsLocation', 'N/A')),
            ('Last Review Date', estate_plan.get('lastReview', 'N/A'))
        ]

        for item_name, value in doc_items:
            ws.cell(row=row, column=1, value=item_name)
            ws.cell(row=row, column=2, value=str(value) if value else 'N/A')
            if value == 'Yes':
                ws.cell(row=row, column=2).font = Font(color=self.colors['positive'])
            elif value == 'No':
                ws.cell(row=row, column=2).font = Font(color=self.colors['warning'])
            row += 1

        # Emergency Contact
        row += 1
        ws[f'A{row}'] = "EMERGENCY CONTACT"
        ws[f'A{row}'].font = Font(size=12, bold=True, color=self.colors['subheader'])
        ws.merge_cells(f'A{row}:E{row}')

        row += 1
        emergency_contact = household.get('emergencyContact', '')
        ws.cell(row=row, column=1, value="Emergency Contact:")
        ws.cell(row=row, column=2, value=emergency_contact if emergency_contact else 'Not specified')
        ws.merge_cells(f'B{row}:E{row}')

        # Account-level beneficiaries
        row += 2
        ws[f'A{row}'] = "ACCOUNT BENEFICIARIES"
        ws[f'A{row}'].font = Font(size=12, bold=True, color=self.colors['subheader'])
        ws.merge_cells(f'A{row}:E{row}')

        row += 1
        accounts = household.get('accounts', [])
        for account in accounts:
            beneficiaries = account.get('beneficiariesText', '')
            if beneficiaries:
                ws.cell(row=row, column=1, value=account.get('name', 'N/A'))
                ws.cell(row=row, column=2, value=beneficiaries)
                ws.merge_cells(f'B{row}:E{row}')
                row += 1

        self._format_sheet(ws)
    
    def _create_meeting_notes_sheet(self, data: Dict[str, Any]):
        """Create meeting notes sheet."""
        ws = self.workbook.create_sheet("Meeting Notes")

        # Get meeting and household data
        meeting = self._get_meeting(data)
        household = self._get_household(data)
        milestones = meeting.get('milestones', {})

        ws['A1'] = "Meeting Notes & Action Items"
        ws['A1'].font = Font(size=16, bold=True, color=self.colors['header'])
        ws.merge_cells('A1:E1')

        # Meeting Information
        row = 3
        ws[f'A{row}'] = "MEETING INFORMATION"
        ws[f'A{row}'].font = Font(size=12, bold=True, color=self.colors['subheader'])
        ws.merge_cells(f'A{row}:E{row}')

        row += 1
        meeting_info = [
            ('Meeting Date', meeting.get('date', 'N/A')),
            ('Meeting Type', meeting.get('type', 'N/A')),
            ('Meeting Series', meeting.get('series', 'N/A')),
            ('Last Meeting', meeting.get('lastMeeting', 'N/A')),
            ('Attendees', ', '.join(meeting.get('attendees', [])) if isinstance(meeting.get('attendees'), list) else meeting.get('attendees', 'N/A')),
            ('Prepared By', ', '.join(meeting.get('preparedBy', [])) if isinstance(meeting.get('preparedBy'), list) else meeting.get('preparedBy', 'N/A'))
        ]

        for item_name, value in meeting_info:
            ws.cell(row=row, column=1, value=item_name)
            ws.cell(row=row, column=2, value=str(value) if value else 'N/A')
            ws.merge_cells(f'B{row}:E{row}')
            row += 1

        # Client Milestones
        if milestones:
            row += 1
            ws[f'A{row}'] = "CLIENT MILESTONES"
            ws[f'A{row}'].font = Font(size=12, bold=True, color=self.colors['subheader'])
            ws.merge_cells(f'A{row}:E{row}')

            row += 1
            milestone_items = [
                ('Client Since', milestones.get('clientAnniversary', 'N/A')),
                ('Years as Client', milestones.get('yearsAsClient', 'N/A')),
                ('Founder Pro Bono', 'Yes' if milestones.get('founderProBono') else 'No'),
                ('Comfort Spectrum', milestones.get('comfortSpectrum', 'N/A')),
                ('Current Status', milestones.get('currentStatus', 'N/A'))
            ]

            for item_name, value in milestone_items:
                ws.cell(row=row, column=1, value=item_name)
                ws.cell(row=row, column=2, value=str(value) if value else 'N/A')
                ws.merge_cells(f'B{row}:E{row}')
                row += 1

        # Meeting Agenda
        row += 1
        ws[f'A{row}'] = "MEETING AGENDA"
        ws[f'A{row}'].font = Font(size=12, bold=True, color=self.colors['subheader'])
        ws.merge_cells(f'A{row}:E{row}')

        row += 1
        agenda = meeting.get('agenda', [])
        if agenda:
            for item in agenda:
                ws[f'A{row}'] = f"• {item}"
                ws.merge_cells(f'A{row}:E{row}')
                ws[f'A{row}'].alignment = Alignment(wrap_text=True)
                row += 1
        else:
            ws[f'A{row}'] = "No agenda items"
            row += 1

        # Discussion Topics (from compass topics if available)
        topics = data.get('topics', [])
        if topics:
            row += 1
            ws[f'A{row}'] = "DISCUSSION TOPICS"
            ws[f'A{row}'].font = Font(size=12, bold=True, color=self.colors['subheader'])
            ws.merge_cells(f'A{row}:E{row}')

            for topic in topics:
                row += 1
                if isinstance(topic, dict):
                    ws[f'A{row}'] = topic.get('title', 'N/A')
                    ws[f'A{row}'].font = Font(bold=True)
                    ws.merge_cells(f'A{row}:E{row}')
                    row += 1
                    ws[f'A{row}'] = topic.get('content', '')
                    ws.merge_cells(f'A{row}:E{row+2}')
                    ws[f'A{row}'].alignment = Alignment(wrap_text=True, vertical='top')
                    row += 3
                else:
                    ws[f'A{row}'] = str(topic)
                    ws.merge_cells(f'A{row}:E{row}')
                    row += 1

        # Action Items
        row += 1
        ws[f'A{row}'] = "ACTION ITEMS"
        ws[f'A{row}'].font = Font(size=12, bold=True, color=self.colors['subheader'])
        ws.merge_cells(f'A{row}:E{row}')

        row += 1
        # We Did
        ws[f'A{row}'] = "What We Did:"
        ws[f'A{row}'].font = Font(bold=True)
        we_did = data.get('we_did', [])
        if we_did:
            for item in we_did if isinstance(we_did, list) else []:
                row += 1
                if isinstance(item, dict):
                    ws[f'A{row}'] = f"✓ {item.get('description', '')}"
                else:
                    ws[f'A{row}'] = f"✓ {item}"
                ws.merge_cells(f'A{row}:E{row}')
        else:
            row += 1
            ws[f'A{row}'] = "No items recorded"

        # They Did
        row += 2
        ws[f'A{row}'] = "What They Did:"
        ws[f'A{row}'].font = Font(bold=True)
        they_did = data.get('they_did', [])
        if they_did:
            for item in they_did if isinstance(they_did, list) else []:
                row += 1
                if isinstance(item, dict):
                    ws[f'A{row}'] = f"✓ {item.get('description', '')}"
                else:
                    ws[f'A{row}'] = f"✓ {item}"
                ws.merge_cells(f'A{row}:E{row}')
        else:
            row += 1
            ws[f'A{row}'] = "No items recorded"

        # Next Meeting Actions
        row += 2
        ws[f'A{row}'] = "Next Meeting Action Items:"
        ws[f'A{row}'].font = Font(bold=True)
        next_actions = data.get('next_meeting_actions', [])
        if next_actions:
            for action in next_actions if isinstance(next_actions, list) else []:
                row += 1
                if isinstance(action, dict):
                    ws[f'A{row}'] = f"☐ {action.get('action', '')}"
                else:
                    ws[f'A{row}'] = f"☐ {action}"
                ws.merge_cells(f'A{row}:E{row}')
        else:
            row += 1
            ws[f'A{row}'] = "No pending actions"

        # Notes section
        notes = data.get('notes', '')
        if notes:
            row += 2
            ws[f'A{row}'] = "ADDITIONAL NOTES"
            ws[f'A{row}'].font = Font(size=12, bold=True, color=self.colors['subheader'])
            ws.merge_cells(f'A{row}:E{row}')

            row += 1
            ws[f'A{row}'] = notes
            ws.merge_cells(f'A{row}:E{row+3}')
            ws[f'A{row}'].alignment = Alignment(wrap_text=True, vertical='top')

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