"""
Service for exporting Compass documents to Word format.

This service generates professional Word documents with:
- Client information
- Portfolio summary
- Income planning
- Tax calculations
- Estate planning details
- Meeting notes
"""
import io
import logging
from typing import Dict, Any
from datetime import datetime
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

logger = logging.getLogger(__name__)


class WordExportService:
    """Service for generating Word exports of Compass documents."""

    def __init__(self):
        self.doc = None
        self.colors = {
            'header': RGBColor(0, 51, 102),  # Dark blue
            'subheader': RGBColor(68, 114, 196),  # Medium blue
            'text': RGBColor(0, 0, 0),  # Black
        }

    def _get_client(self, data: Dict[str, Any], index: int = 0) -> Dict[str, Any]:
        """Get client by index from household.clients array."""
        try:
            return data.get('household', {}).get('clients', [])[index] or {}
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

    def generate_compass_word(self, compass_data: Dict[str, Any]) -> bytes:
        """
        Generate a Word file from compass data.

        Args:
            compass_data: Dictionary containing all compass information

        Returns:
            Bytes of the Word file
        """
        try:
            # Create document
            self.doc = Document()

            # Set document margins
            sections = self.doc.sections
            for section in sections:
                section.top_margin = Inches(0.75)
                section.bottom_margin = Inches(0.75)
                section.left_margin = Inches(1)
                section.right_margin = Inches(1)

            # Add content sections
            self._add_title_page(compass_data)
            self._add_executive_summary(compass_data)
            self._add_client_profile(compass_data)
            self._add_portfolio_summary(compass_data)
            self._add_income_planning(compass_data)
            self._add_tax_planning(compass_data)
            self._add_estate_planning(compass_data)
            self._add_meeting_notes(compass_data)

            # Save to bytes
            output = io.BytesIO()
            self.doc.save(output)
            output.seek(0)

            return output.getvalue()

        except Exception as e:
            logger.error(f"Error generating Word document: {str(e)}")
            raise

    def _add_title_page(self, data: Dict[str, Any]):
        """Add title page."""
        household = self._get_household(data)
        meeting = self._get_meeting(data)

        # Title
        title = self.doc.add_heading('COMPASS 2.0', level=1)
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        title.runs[0].font.size = Pt(32)
        title.runs[0].font.color.rgb = self.colors['header']

        # Subtitle
        subtitle = self.doc.add_heading('Client Financial Review', level=2)
        subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
        subtitle.runs[0].font.size = Pt(18)
        subtitle.runs[0].font.color.rgb = self.colors['subheader']

        # Client name
        client_name = household.get('name', 'Client')

        self.doc.add_paragraph()  # Spacing
        client_para = self.doc.add_paragraph(client_name)
        client_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        client_para.runs[0].font.size = Pt(24)
        client_para.runs[0].font.bold = True

        # Meeting Date
        self.doc.add_paragraph()  # Spacing
        meeting_date = meeting.get('date', datetime.now().strftime("%Y-%m-%d"))
        if isinstance(meeting_date, str):
            try:
                meeting_date = datetime.fromisoformat(meeting_date.replace('Z', '+00:00'))
                date_str = meeting_date.strftime("%B %d, %Y")
            except:
                date_str = meeting_date
        else:
            date_str = str(meeting_date)

        date_para = self.doc.add_paragraph(date_str)
        date_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        date_para.runs[0].font.size = Pt(14)

        # Page break
        self.doc.add_page_break()

    def _add_executive_summary(self, data: Dict[str, Any]):
        """Add executive summary section."""
        meeting = self._get_meeting(data)
        household = self._get_household(data)
        calculations = self._get_calculations(data)

        self.doc.add_heading('Executive Summary', level=1)

        # Meeting info
        meeting_date = meeting.get('date', datetime.now().strftime("%Y-%m-%d"))
        if isinstance(meeting_date, str):
            try:
                meeting_date = datetime.fromisoformat(meeting_date.replace('Z', '+00:00'))
                date_str = meeting_date.strftime("%B %d, %Y")
            except:
                date_str = meeting_date
        else:
            date_str = str(meeting_date)

        self.doc.add_paragraph(f"Meeting Date: {date_str}")
        self.doc.add_paragraph(f"Meeting Type: {meeting.get('type', 'N/A')}")

        prepared_by = meeting.get('preparedBy', [])
        if prepared_by:
            self.doc.add_paragraph(f"Prepared By: {', '.join(prepared_by) if isinstance(prepared_by, list) else str(prepared_by)}")

        attendees = meeting.get('attendees', [])
        if attendees:
            self.doc.add_paragraph(f"Attendees: {', '.join(attendees) if isinstance(attendees, list) else str(attendees)}")

        self.doc.add_paragraph()  # Spacing

        # Key highlights
        self.doc.add_heading('Key Highlights', level=2)

        # Portfolio summary
        accounts = household.get('accounts', [])
        total_value = sum(float(acc.get('balance', 0)) for acc in accounts)
        self.doc.add_paragraph(f"• Total Portfolio Value: ${total_value:,.2f}")

        # Income years
        income_calcs = calculations.get('incomeYears', {})
        income_years = income_calcs.get('incomeYears', 0)
        if income_years:
            self.doc.add_paragraph(f"• Income Years: {income_years:.1f}")
            self.doc.add_paragraph(f"• Target Range: {income_calcs.get('targetRange', 'N/A')}")
            self.doc.add_paragraph(f"• Status: {income_calcs.get('status', 'N/A')}")

        self.doc.add_page_break()

    def _add_client_profile(self, data: Dict[str, Any]):
        """Add client profile section."""
        household = self._get_household(data)
        client1 = self._get_client(data, 0)
        client2 = self._get_client(data, 1)
        contact_info = household.get('contactInfo', {})

        self.doc.add_heading('Client Profile', level=1)

        # Create table for client details
        table = self.doc.add_table(rows=1, cols=2)
        table.style = 'Light Grid Accent 1'

        # Header row
        hdr_cells = table.rows[0].cells
        hdr_cells[0].text = 'Field'
        hdr_cells[1].text = 'Value'

        # Build client names
        primary_name = f"{client1.get('firstName', '')} {client1.get('lastName', '')}".strip() or 'N/A'
        spouse_name = f"{client2.get('firstName', '')} {client2.get('lastName', '')}".strip() or 'N/A'

        # Add client data
        client_data = [
            ('Household Name', household.get('name', 'N/A')),
            ('Primary Client', f"{primary_name} (Age: {client1.get('age', 'N/A')})"),
            ('Spouse/Partner', f"{spouse_name} (Age: {client2.get('age', 'N/A')})"),
            ('Client Since', contact_info.get('clientSince', 'N/A')),
            ('Phone', contact_info.get('phone', 'N/A')),
            ('Email', client1.get('email') or client2.get('email', 'N/A')),
            ('Address', contact_info.get('address', 'N/A')),
            ('Employment Status', f"{client1.get('employment', 'N/A')} / {client2.get('employment', 'N/A')}")
        ]

        for field, value in client_data:
            row_cells = table.add_row().cells
            row_cells[0].text = field
            row_cells[1].text = str(value)

        self.doc.add_paragraph()  # Spacing

    def _add_portfolio_summary(self, data: Dict[str, Any]):
        """Add portfolio summary section."""
        household = self._get_household(data)
        accounts = household.get('accounts', [])

        self.doc.add_heading('Portfolio Summary', level=1)

        # Calculate totals
        total_value = sum(float(acc.get('balance', 0)) for acc in accounts)
        qualified_total = sum(float(acc.get('balance', 0)) for acc in accounts if acc.get('isQualified'))
        non_qualified_total = total_value - qualified_total

        # Total Portfolio Value
        para = self.doc.add_paragraph()
        para.add_run('Total Portfolio Value: ').bold = True
        para.add_run(f"${total_value:,.2f}")

        # Asset allocation
        self.doc.add_heading('Asset Allocation', level=2)
        para = self.doc.add_paragraph()
        para.add_run(f"Qualified Accounts: ${qualified_total:,.2f}\n")
        para.add_run(f"Non-Qualified Accounts: ${non_qualified_total:,.2f}")

        # Accounts list
        if accounts:
            self.doc.add_heading('Account Details', level=2)

            for account in accounts:
                account_name = account.get('name', 'Account')
                balance = float(account.get('balance', 0))
                account_type = account.get('accountType', 'N/A')
                owner = account.get('owner', 'N/A')
                custodian = account.get('custodian', 'N/A')

                para = self.doc.add_paragraph()
                para.add_run(f"{account_name}\n").bold = True
                para.add_run(f"Type: {account_type}\n")
                para.add_run(f"Owner: {owner}\n")
                para.add_run(f"Balance: ${balance:,.2f}\n")
                para.add_run(f"Custodian: {custodian}")
                para.style = 'List Bullet'

                # Add RMD info if present
                rmd = account.get('rmd', {})
                if rmd:
                    rmd_para = self.doc.add_paragraph()
                    rmd_para.add_run(f"  RMD {rmd.get('year', 'N/A')}: ${rmd.get('required', 0):,.2f}").italic = True
                    satisfied = "✓ Satisfied" if rmd.get('satisfied') else "⚠ Pending"
                    rmd_para.add_run(f" ({satisfied})")

                # Add distribution info if present
                distributions = account.get('distributions', {})
                if distributions and 'monthlyGross' in distributions:
                    dist_para = self.doc.add_paragraph()
                    dist_para.add_run(f"  Monthly Distribution: ${distributions.get('monthlyGross', 0):,.2f}").italic = True

        self.doc.add_page_break()

    def _add_income_planning(self, data: Dict[str, Any]):
        """Add income planning section."""
        calculations = self._get_calculations(data)
        income_calcs = calculations.get('incomeYears', {})
        recommended_sweep = calculations.get('recommendedSweep', {})

        self.doc.add_heading('Income Planning', level=1)

        # Current Status
        self.doc.add_heading('Current Income Department Status', level=2)

        para = self.doc.add_paragraph()
        para.add_run('Total Income Accounts: ').bold = True
        para.add_run(f"${income_calcs.get('totalIncomeAccounts', 0):,.2f}")

        para = self.doc.add_paragraph()
        para.add_run('Monthly Distributions: ').bold = True
        para.add_run(f"${income_calcs.get('monthlyDistributions', 0):,.2f}")

        para = self.doc.add_paragraph()
        para.add_run('Annual Withdrawals: ').bold = True
        para.add_run(f"${income_calcs.get('annualWithdrawals', 0):,.2f}")

        para = self.doc.add_paragraph()
        para.add_run('Income Years: ').bold = True
        income_years = income_calcs.get('incomeYears', 0)
        para.add_run(f"{income_years:.1f} ({income_calcs.get('status', 'N/A')})")

        para = self.doc.add_paragraph()
        para.add_run('Target Range: ').bold = True
        para.add_run(income_calcs.get('targetRange', 'N/A'))

        # Account breakdown
        breakdown = income_calcs.get('breakdown', {})
        if breakdown:
            self.doc.add_heading('Account Breakdown', level=2)
            for account_name, balance in breakdown.items():
                para = self.doc.add_paragraph()
                para.add_run(f"{account_name}: ").bold = True
                para.add_run(f"${balance:,.2f}")
                para.style = 'List Bullet'

        # Recommended sweep
        if recommended_sweep:
            self.doc.add_heading('Recommended Action', level=2)

            para = self.doc.add_paragraph()
            para.add_run('Sweep Amount: ').bold = True
            para.add_run(f"${recommended_sweep.get('amount', 0):,.2f}")

            para = self.doc.add_paragraph()
            para.add_run('From: ').bold = True
            para.add_run(recommended_sweep.get('from', 'N/A'))

            para = self.doc.add_paragraph()
            para.add_run('To: ').bold = True
            para.add_run(recommended_sweep.get('to', 'N/A'))

            para = self.doc.add_paragraph()
            para.add_run('Purpose: ').bold = True
            para.add_run(recommended_sweep.get('purpose', 'N/A'))

            para = self.doc.add_paragraph()
            para.add_run('New Income Years: ').bold = True
            para.add_run(f"{recommended_sweep.get('newIncomeYears', 0):.1f}")

        self.doc.add_page_break()

    def _add_tax_planning(self, data: Dict[str, Any]):
        """Add tax planning section."""
        calculations = self._get_calculations(data)
        household = self._get_household(data)
        tax_planning = calculations.get('taxPlanning', {})
        rmd_calcs = calculations.get('rmd', {})

        self.doc.add_heading('Tax Planning', level=1)

        # Tax Information
        self.doc.add_heading('Tax Information', level=2)

        para = self.doc.add_paragraph()
        para.add_run('Federal Tax Bracket: ').bold = True
        para.add_run(tax_planning.get('federalBracket', 'N/A'))

        para = self.doc.add_paragraph()
        para.add_run('State Tax: ').bold = True
        para.add_run(str(tax_planning.get('stateTax', 'N/A')))

        para = self.doc.add_paragraph()
        para.add_run('Current Withholding: ').bold = True
        para.add_run(tax_planning.get('currentWithholding', 'N/A'))

        # Tax recommendation
        recommendation = tax_planning.get('recommendation', '')
        if recommendation:
            self.doc.add_heading('Tax Recommendation', level=2)
            self.doc.add_paragraph(recommendation)

        # Projected underpayment
        underpayment = tax_planning.get('projectedUnderpayment', '')
        if underpayment:
            para = self.doc.add_paragraph()
            para.add_run('Projected Underpayment: ').bold = True
            para.add_run(str(underpayment))

        # RMD Information
        if rmd_calcs:
            self.doc.add_heading('Required Minimum Distributions (RMDs)', level=2)

            clients = household.get('clients', [])
            for client in clients:
                client_name = f"{client.get('firstName', '')} {client.get('lastName', '')}".strip()
                client_key = client.get('firstName', '').lower()

                client_rmd = rmd_calcs.get(client_key, {})
                if not client_rmd:
                    continue

                self.doc.add_heading(client_name, level=3)

                para = self.doc.add_paragraph()
                para.add_run('Age: ').bold = True
                para.add_run(str(client_rmd.get('age', 'N/A')))

                para = self.doc.add_paragraph()
                para.add_run('Life Expectancy Factor: ').bold = True
                para.add_run(str(client_rmd.get('factor', 'N/A')))

                para = self.doc.add_paragraph()
                para.add_run('Required RMD: ').bold = True
                para.add_run(f"${client_rmd.get('required', 0):,.2f}")

                ytd = client_rmd.get('ytd', client_rmd.get('amount', 0))
                para = self.doc.add_paragraph()
                para.add_run('YTD Distributions: ').bold = True
                para.add_run(f"${ytd:,.2f}")

                satisfied = client_rmd.get('satisfied', False)
                para = self.doc.add_paragraph()
                para.add_run('Status: ').bold = True
                status_text = "✓ Satisfied" if satisfied else "⚠ Pending"
                para.add_run(status_text)

        self.doc.add_page_break()

    def _add_estate_planning(self, data: Dict[str, Any]):
        """Add estate planning section."""
        household = self._get_household(data)
        estate_plan = household.get('estatePlan', {})
        poa = estate_plan.get('powerOfAttorney', {})
        compliance = household.get('compliance', {})

        self.doc.add_heading('Estate Planning', level=1)

        # Power of Attorney
        self.doc.add_heading('Power of Attorney', level=2)

        para = self.doc.add_paragraph()
        para.add_run('Financial POA: ').bold = True
        para.add_run('Yes' if poa.get('hasFinancialPOA') else 'No')

        if poa.get('financialPOAName'):
            para = self.doc.add_paragraph()
            para.add_run('Financial POA Name: ').bold = True
            para.add_run(poa.get('financialPOAName', 'N/A'))

        para = self.doc.add_paragraph()
        para.add_run('Healthcare POA: ').bold = True
        para.add_run('Yes' if poa.get('hasHealthcarePOA') else 'No')

        if poa.get('healthcarePOAName'):
            para = self.doc.add_paragraph()
            para.add_run('Healthcare POA Name: ').bold = True
            para.add_run(poa.get('healthcarePOAName', 'N/A'))

        para = self.doc.add_paragraph()
        para.add_run('POA Status: ').bold = True
        para.add_run(poa.get('status', 'N/A'))

        para = self.doc.add_paragraph()
        para.add_run('POA on File - Evexia: ').bold = True
        para.add_run('Yes' if compliance.get('poaOnFileEvexia') else 'No')

        para = self.doc.add_paragraph()
        para.add_run('POA on File - Custodian: ').bold = True
        para.add_run('Yes' if compliance.get('poaOnFileCustodian') else 'No')

        # Trusted Contacts
        trusted_contacts = estate_plan.get('trustedContacts', [])
        if trusted_contacts:
            self.doc.add_heading('Trusted Contacts', level=2)

            for contact in trusted_contacts:
                name = contact.get('name', 'N/A')
                relationship = contact.get('relationship', '')
                phone = contact.get('phone', '')

                para = self.doc.add_paragraph()
                para.add_run(f"{name}").bold = True
                if relationship:
                    para.add_run(f" ({relationship})")
                if phone:
                    para.add_run(f" - {phone}")
                para.style = 'List Bullet'

        # Beneficiaries
        self.doc.add_heading('Beneficiaries', level=2)

        beneficiaries_text = estate_plan.get('beneficiariesText', 'N/A')
        self.doc.add_paragraph(beneficiaries_text)

        # Estate Documents
        self.doc.add_heading('Estate Documents', level=2)

        para = self.doc.add_paragraph()
        para.add_run('Done Through Evexia: ').bold = True
        para.add_run('Yes' if estate_plan.get('doneThoughEvexia') else 'No')

        para = self.doc.add_paragraph()
        para.add_run('Documents on File: ').bold = True
        para.add_run('Yes' if estate_plan.get('copyOnFile') else 'No')

        para = self.doc.add_paragraph()
        para.add_run('Document Location: ').bold = True
        para.add_run(estate_plan.get('estateDocsLocation', 'N/A'))

        para = self.doc.add_paragraph()
        para.add_run('Last Review Date: ').bold = True
        para.add_run(estate_plan.get('lastReview', 'N/A'))

        # Account-level beneficiaries
        accounts = household.get('accounts', [])
        accounts_with_beneficiaries = [acc for acc in accounts if acc.get('beneficiariesText')]

        if accounts_with_beneficiaries:
            self.doc.add_heading('Account Beneficiaries', level=2)

            for account in accounts_with_beneficiaries:
                para = self.doc.add_paragraph()
                para.add_run(f"{account.get('name', 'N/A')}: ").bold = True
                para.add_run(account.get('beneficiariesText', 'N/A'))
                para.style = 'List Bullet'

        self.doc.add_page_break()

    def _add_meeting_notes(self, data: Dict[str, Any]):
        """Add meeting notes section."""
        meeting = self._get_meeting(data)
        milestones = meeting.get('milestones', {})

        self.doc.add_heading('Meeting Notes', level=1)

        # Meeting Information
        self.doc.add_heading('Meeting Information', level=2)

        meeting_date = meeting.get('date', 'N/A')
        if isinstance(meeting_date, str):
            try:
                meeting_date = datetime.fromisoformat(meeting_date.replace('Z', '+00:00'))
                meeting_date = meeting_date.strftime("%B %d, %Y")
            except:
                pass

        para = self.doc.add_paragraph()
        para.add_run('Meeting Date: ').bold = True
        para.add_run(str(meeting_date))

        para = self.doc.add_paragraph()
        para.add_run('Meeting Type: ').bold = True
        para.add_run(meeting.get('type', 'N/A'))

        para = self.doc.add_paragraph()
        para.add_run('Meeting Series: ').bold = True
        para.add_run(meeting.get('series', 'N/A'))

        para = self.doc.add_paragraph()
        para.add_run('Last Meeting: ').bold = True
        para.add_run(meeting.get('lastMeeting', 'N/A'))

        attendees = meeting.get('attendees', [])
        if attendees:
            para = self.doc.add_paragraph()
            para.add_run('Attendees: ').bold = True
            para.add_run(', '.join(attendees) if isinstance(attendees, list) else str(attendees))

        prepared_by = meeting.get('preparedBy', [])
        if prepared_by:
            para = self.doc.add_paragraph()
            para.add_run('Prepared By: ').bold = True
            para.add_run(', '.join(prepared_by) if isinstance(prepared_by, list) else str(prepared_by))

        # Client Milestones
        if milestones:
            self.doc.add_heading('Client Milestones', level=2)

            if milestones.get('clientAnniversary'):
                para = self.doc.add_paragraph()
                para.add_run('Client Since: ').bold = True
                para.add_run(milestones.get('clientAnniversary', 'N/A'))

            if milestones.get('yearsAsClient'):
                para = self.doc.add_paragraph()
                para.add_run('Years as Client: ').bold = True
                para.add_run(str(milestones.get('yearsAsClient', 'N/A')))

            if milestones.get('comfortSpectrum'):
                para = self.doc.add_paragraph()
                para.add_run('Comfort Spectrum: ').bold = True
                para.add_run(milestones.get('comfortSpectrum', 'N/A'))

            if milestones.get('currentStatus'):
                para = self.doc.add_paragraph()
                para.add_run('Current Status: ').bold = True
                para.add_run(milestones.get('currentStatus', 'N/A'))

        # Meeting Agenda
        agenda = meeting.get('agenda', [])
        if agenda:
            self.doc.add_heading('Meeting Agenda', level=2)

            for item in agenda:
                para = self.doc.add_paragraph(item)
                para.style = 'List Bullet'

        # Discussion Topics
        topics = data.get('topics', [])
        if topics:
            self.doc.add_heading('Discussion Topics', level=2)

            for topic in topics:
                if isinstance(topic, dict):
                    self.doc.add_heading(topic.get('title', 'Topic'), level=3)
                    content = topic.get('content', '')
                    if content:
                        self.doc.add_paragraph(content)
                else:
                    para = self.doc.add_paragraph(str(topic))
                    para.style = 'List Bullet'

        # Action Items
        self.doc.add_heading('Action Items', level=2)

        we_did = data.get('we_did', [])
        if we_did:
            self.doc.add_heading('What We Did', level=3)
            for item in we_did:
                text = item.get('description', item) if isinstance(item, dict) else item
                para = self.doc.add_paragraph(f"✓ {text}")
                para.style = 'List Bullet'

        they_did = data.get('they_did', [])
        if they_did:
            self.doc.add_heading('What They Did', level=3)
            for item in they_did:
                text = item.get('description', item) if isinstance(item, dict) else item
                para = self.doc.add_paragraph(f"✓ {text}")
                para.style = 'List Bullet'

        next_actions = data.get('next_meeting_actions', [])
        if next_actions:
            self.doc.add_heading('Next Meeting Action Items', level=3)
            for action in next_actions:
                text = action.get('action', action) if isinstance(action, dict) else action
                para = self.doc.add_paragraph(f"☐ {text}")
                para.style = 'List Bullet'

        # Additional Notes
        notes = data.get('notes', '')
        if notes:
            self.doc.add_heading('Additional Notes', level=2)
            self.doc.add_paragraph(notes)


# Create singleton instance
word_export_service = WordExportService()
