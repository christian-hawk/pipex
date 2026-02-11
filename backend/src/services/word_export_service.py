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
        household = self._get_household(data)
        client1 = self._get_client(data, 0)
        client_name = f"{client1.get('firstName', '')} {client1.get('lastName', '')}".strip() or 'Client'

        self.doc.add_paragraph()  # Spacing
        client_para = self.doc.add_paragraph(client_name)
        client_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        client_para.runs[0].font.size = Pt(24)
        client_para.runs[0].font.bold = True

        # Date
        self.doc.add_paragraph()  # Spacing
        date_para = self.doc.add_paragraph(datetime.now().strftime("%B %d, %Y"))
        date_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        date_para.runs[0].font.size = Pt(14)

        # Page break
        self.doc.add_page_break()

    def _add_executive_summary(self, data: Dict[str, Any]):
        """Add executive summary section."""
        self.doc.add_heading('Executive Summary', level=1)

        # Meeting info
        meeting = self._get_meeting(data)
        meeting_date = meeting.get('date', datetime.now().strftime('%Y-%m-%d'))
        if isinstance(meeting_date, str):
            try:
                meeting_date_obj = datetime.fromisoformat(meeting_date.replace('Z', '+00:00'))
                self.doc.add_paragraph(f"Meeting Date: {meeting_date_obj.strftime('%B %d, %Y')}")
            except:
                self.doc.add_paragraph(f"Meeting Date: {meeting_date}")
        else:
            self.doc.add_paragraph(f"Meeting Date: {meeting_date}")

        prepared_by = meeting.get('preparedBy', [])
        if prepared_by:
            prepared_by_str = ', '.join(prepared_by) if isinstance(prepared_by, list) else str(prepared_by)
            self.doc.add_paragraph(f"Prepared By: {prepared_by_str}")

        attendees = meeting.get('attendees', [])
        if attendees:
            attendees_str = ', '.join(attendees) if isinstance(attendees, list) else str(attendees)
            self.doc.add_paragraph(f"Attendees: {attendees_str}")

        self.doc.add_paragraph()  # Spacing

        # Key highlights
        self.doc.add_heading('Key Highlights', level=2)

        # Portfolio summary
        household = self._get_household(data)
        calculations = self._get_calculations(data)

        # Calculate total from accounts or use net worth
        accounts = household.get('accounts', [])
        total_portfolio = sum(float(acc.get('balance', 0)) for acc in accounts)
        if total_portfolio == 0:
            # Fallback to net worth amount if accounts are empty
            net_worth = household.get('netWorth', {})
            if isinstance(net_worth, dict):
                total_portfolio = float(net_worth.get('amount', 0))
            else:
                total_portfolio = 0

        self.doc.add_paragraph(f"• Total Assets Under Management: ${total_portfolio:,.2f}")

        # Next meeting
        next_meeting = data.get('nextMeeting', {})
        next_date = next_meeting.get('scheduledDate')
        if next_date:
            self.doc.add_paragraph(f"• Next Meeting: {next_date}")

        self.doc.add_page_break()

    def _add_client_profile(self, data: Dict[str, Any]):
        """Add client profile section."""
        self.doc.add_heading('Client Profile', level=1)

        # Household info
        household = self._get_household(data)
        client1 = self._get_client(data, 0)
        client2 = self._get_client(data, 1)
        contact_info = household.get('contactInfo', {})

        # Create table for client details
        table = self.doc.add_table(rows=1, cols=2)
        table.style = 'Light Grid Accent 1'

        # Header row
        hdr_cells = table.rows[0].cells
        hdr_cells[0].text = 'Field'
        hdr_cells[1].text = 'Value'

        # Build client names
        primary_client = f"{client1.get('firstName', '')} {client1.get('lastName', '')}".strip() or 'N/A'
        spouse_name = f"{client2.get('firstName', '')} {client2.get('lastName', '')}".strip() or 'N/A'
        if spouse_name == ' ':
            spouse_name = 'N/A'

        household_name = household.get('name', primary_client)

        # Add client data
        client_data = [
            ('Household Name', household_name),
            ('Primary Client', primary_client),
            ('Spouse/Partner', spouse_name),
            ('Client Since', contact_info.get('clientSince', 'N/A')),
            ('Phone', contact_info.get('phone', client1.get('phone', 'N/A'))),
            ('Email', contact_info.get('email', client1.get('email', 'N/A'))),
            ('Address', contact_info.get('address', 'N/A')),
        ]

        for field, value in client_data:
            row_cells = table.add_row().cells
            row_cells[0].text = field
            row_cells[1].text = str(value)

        self.doc.add_paragraph()  # Spacing

    def _add_portfolio_summary(self, data: Dict[str, Any]):
        """Add portfolio summary section."""
        self.doc.add_heading('Portfolio Summary', level=1)

        household = self._get_household(data)
        calculations = self._get_calculations(data)

        # Calculate total from accounts
        accounts = household.get('accounts', [])
        total_portfolio = sum(float(acc.get('balance', 0)) for acc in accounts)
        if total_portfolio == 0:
            net_worth = household.get('netWorth', {})
            if isinstance(net_worth, dict):
                total_portfolio = float(net_worth.get('amount', 0))

        # Total AUM
        para = self.doc.add_paragraph()
        para.add_run('Total Assets Under Management: ').bold = True
        para.add_run(f"${total_portfolio:,.2f}")

        # Asset allocation
        # Calculate qualified vs non-qualified from accounts
        accounts = household.get('accounts', [])
        qualified = sum(float(acc.get('balance', 0)) for acc in accounts if acc.get('isQualified', False))
        non_qualified = sum(float(acc.get('balance', 0)) for acc in accounts if not acc.get('isQualified', False))

        self.doc.add_heading('Asset Allocation', level=2)
        para = self.doc.add_paragraph()
        para.add_run(f"Qualified Accounts: ${qualified:,.2f}\n")
        para.add_run(f"Non-Qualified Accounts: ${non_qualified:,.2f}")

        # Accounts list
        if accounts:
            self.doc.add_heading('Account Details', level=2)

            for account in accounts:
                account_name = account.get('name', account.get('accountName', 'Account'))
                balance = account.get('balance', 0)
                account_type = account.get('accountType', 'N/A')
                is_qualified = account.get('isQualified', False)
                beneficiaries_text = account.get('beneficiariesText', '')

                para = self.doc.add_paragraph()
                para.add_run(f"{account_name}\n").bold = True
                para.add_run(f"Type: {account_type}\n")
                para.add_run(f"Balance: ${balance:,.2f}\n")
                para.add_run(f"Qualified: {'Yes' if is_qualified else 'No'}")
                if beneficiaries_text:
                    para.add_run(f"\nBeneficiaries: {beneficiaries_text}")
                para.style = 'List Bullet'

        self.doc.add_page_break()

    def _add_income_planning(self, data: Dict[str, Any]):
        """Add income planning section."""
        self.doc.add_heading('Income Planning', level=1)

        household = self._get_household(data)
        income_dept = household.get('incomeDepartment', {})

        if not income_dept:
            self.doc.add_paragraph('No income planning data available.')
            self.doc.add_page_break()
            return

        # Desired income years
        desired_years = income_dept.get('desiredIncomeYears')
        if desired_years:
            para = self.doc.add_paragraph()
            para.add_run('Desired Income Years: ').bold = True
            para.add_run(str(desired_years))

        # Withdrawal rate
        withdrawal_rate = income_dept.get('withdrawalRate10YearPercentage')
        if withdrawal_rate:
            para = self.doc.add_paragraph()
            para.add_run('10-Year Withdrawal Rate: ').bold = True
            para.add_run(f"{withdrawal_rate}%")

        # Financial goals
        financial_goals = income_dept.get('financialGoals')
        if financial_goals:
            self.doc.add_heading('Financial Goals', level=2)
            self.doc.add_paragraph(financial_goals)

        # Income need for travel
        income_travel = income_dept.get('incomeNeedTravel')
        if income_travel:
            para = self.doc.add_paragraph()
            para.add_run('Annual Travel Budget: ').bold = True
            para.add_run(f"${income_travel:,.2f}")

        # Other goals and notes
        other_goals = income_dept.get('otherGoalsAndNotes')
        if other_goals:
            self.doc.add_heading('Other Goals & Notes', level=2)
            self.doc.add_paragraph(other_goals)

        # Explanation
        explanation = income_dept.get('explanation')
        if explanation:
            self.doc.add_heading('Explanation', level=2)
            self.doc.add_paragraph(explanation)

        # Wealth coach notes
        coach_notes = income_dept.get('wealthCoachNotes')
        if coach_notes:
            self.doc.add_heading('Wealth Coach Notes', level=2)
            self.doc.add_paragraph(coach_notes)

        # Comfort spectrum
        comfort_spectrum = income_dept.get('comfortSpectrum', {})
        if comfort_spectrum:
            is_on_file = comfort_spectrum.get('isOnFile', False)
            is_in_alignment = comfort_spectrum.get('isInAlignment', False)

            self.doc.add_heading('Comfort Spectrum', level=2)
            para = self.doc.add_paragraph()
            para.add_run('On File: ').bold = True
            para.add_run('Yes' if is_on_file else 'No')
            para.add_run('\nIn Alignment: ').bold = True
            para.add_run('Yes' if is_in_alignment else 'No')

        self.doc.add_page_break()

    def _add_tax_planning(self, data: Dict[str, Any]):
        """Add tax planning section."""
        self.doc.add_heading('Tax Planning', level=1)

        household = self._get_household(data)
        calculations = self._get_calculations(data)
        client1 = self._get_client(data, 0)

        # Client age and retirement info
        dob = client1.get('dateOfBirth')
        retirement_date = client1.get('dateOfRetirement')

        if dob or retirement_date:
            self.doc.add_heading('Client Information', level=2)

            if dob:
                try:
                    from datetime import datetime
                    dob_obj = datetime.fromisoformat(dob.replace('Z', '+00:00'))
                    age = (datetime.now() - dob_obj).days // 365
                    para = self.doc.add_paragraph()
                    para.add_run('Current Age: ').bold = True
                    para.add_run(f"{age}")
                except:
                    pass

            if retirement_date:
                para = self.doc.add_paragraph()
                para.add_run('Planned Retirement Date: ').bold = True
                para.add_run(str(retirement_date))

        # Tax sensitivity
        is_tax_sensitive = client1.get('isTaxSensitive', False)
        if is_tax_sensitive:
            para = self.doc.add_paragraph()
            para.add_run('Tax Sensitivity: ').bold = True
            para.add_run('Client is tax-sensitive')

        # Tax bracket from calculations
        tax_bracket = calculations.get('currentTaxBracket')
        if tax_bracket:
            para = self.doc.add_paragraph()
            para.add_run('Current Tax Bracket: ').bold = True
            para.add_run(tax_bracket)

        # RMD info from calculations
        rmd_age = calculations.get('rmdAge')
        rmd_amount = calculations.get('projectedRMD')

        if rmd_age or rmd_amount:
            self.doc.add_heading('Required Minimum Distributions (RMDs)', level=2)

            if rmd_age:
                para = self.doc.add_paragraph()
                para.add_run('RMD Age: ').bold = True
                para.add_run(str(rmd_age))

            if rmd_amount:
                para = self.doc.add_paragraph()
                para.add_run('Projected RMD: ').bold = True
                para.add_run(f"${rmd_amount:,.2f}")

        # Professional team - CPA
        professional_team = household.get('professionalTeam', {})
        cpa_name = professional_team.get('cpaName')
        if cpa_name:
            self.doc.add_heading('Professional Team', level=2)
            para = self.doc.add_paragraph()
            para.add_run('CPA: ').bold = True
            para.add_run(cpa_name)

        self.doc.add_page_break()

    def _add_estate_planning(self, data: Dict[str, Any]):
        """Add estate planning section."""
        self.doc.add_heading('Estate Planning', level=1)

        household = self._get_household(data)
        estate_plan = household.get('estatePlan', {})

        if not estate_plan:
            self.doc.add_paragraph('No estate planning data available.')
            self.doc.add_page_break()
            return

        # Estate plan overview
        self.doc.add_heading('Estate Plan Overview', level=2)

        has_plan = estate_plan.get('hasPlan', False)
        para = self.doc.add_paragraph()
        para.add_run('Has Estate Plan: ').bold = True
        para.add_run('Yes' if has_plan else 'No')

        is_managed = estate_plan.get('isManagedByEvexia', False)
        para = self.doc.add_paragraph()
        para.add_run('Managed by Evexia: ').bold = True
        para.add_run('Yes' if is_managed else 'No')

        docs_on_file = estate_plan.get('areDocumentsOnFile', False)
        para = self.doc.add_paragraph()
        para.add_run('Documents on File: ').bold = True
        para.add_run('Yes' if docs_on_file else 'No')

        last_review = estate_plan.get('lastBeneficiaryReviewDate')
        if last_review:
            para = self.doc.add_paragraph()
            para.add_run('Last Beneficiary Review: ').bold = True
            para.add_run(str(last_review))

        # Document location
        docs_location = estate_plan.get('estateDocsLocation')
        if docs_location:
            para = self.doc.add_paragraph()
            para.add_run('Documents Location: ').bold = True
            para.add_run(docs_location)

        # Power of Attorney
        poa = estate_plan.get('powerOfAttorney', {})
        if poa:
            self.doc.add_heading('Power of Attorney', level=2)

            has_financial = poa.get('hasFinancialPOA', False)
            financial_name = poa.get('financialPOAName', 'N/A')

            para = self.doc.add_paragraph()
            para.add_run('Financial POA: ').bold = True
            para.add_run(f"{financial_name}" if has_financial else 'Not designated')

            has_healthcare = poa.get('hasHealthcarePOA', False)
            healthcare_name = poa.get('healthcarePOAName', 'N/A')

            para = self.doc.add_paragraph()
            para.add_run('Healthcare POA: ').bold = True
            para.add_run(f"{healthcare_name}" if has_healthcare else 'Not designated')

            poa_status = poa.get('status', 'N/A')
            para = self.doc.add_paragraph()
            para.add_run('Status: ').bold = True
            para.add_run(poa_status.capitalize())

        # Trusted contacts
        trusted_contacts = estate_plan.get('trustedContacts', [])
        if trusted_contacts:
            self.doc.add_heading('Trusted Contacts', level=2)

            for contact in trusted_contacts:
                name = contact.get('name', 'N/A')
                relationship = contact.get('relationship', 'N/A')
                phone = contact.get('phone', 'N/A')

                para = self.doc.add_paragraph()
                para.add_run(f"{name} ({relationship})\n").bold = True
                para.add_run(f"Phone: {phone}")
                para.style = 'List Bullet'

        # Beneficiaries text
        beneficiaries_text = estate_plan.get('beneficiariesText')
        if beneficiaries_text:
            self.doc.add_heading('Beneficiaries', level=2)
            self.doc.add_paragraph(beneficiaries_text)

        # Professional team - Attorney
        professional_team = household.get('professionalTeam', {})
        attorney_name = professional_team.get('attorneyName')
        if attorney_name:
            para = self.doc.add_paragraph()
            para.add_run('Attorney: ').bold = True
            para.add_run(attorney_name)

        self.doc.add_page_break()

    def _add_meeting_notes(self, data: Dict[str, Any]):
        """Add meeting notes section."""
        self.doc.add_heading('Meeting Notes', level=1)

        meeting = self._get_meeting(data)

        if not meeting:
            self.doc.add_paragraph('No meeting data available.')
            return

        # Current meeting details
        meeting_date = meeting.get('date')
        location = meeting.get('location')
        agenda = meeting.get('agenda')

        if meeting_date or location:
            self.doc.add_heading('Meeting Information', level=2)

            if meeting_date:
                para = self.doc.add_paragraph()
                para.add_run('Date: ').bold = True
                para.add_run(str(meeting_date))

            if location:
                para = self.doc.add_paragraph()
                para.add_run('Location: ').bold = True
                para.add_run(location)

        # Agenda
        if agenda:
            self.doc.add_heading('Agenda', level=2)
            self.doc.add_paragraph(agenda)

        # Team notes
        team_notes = meeting.get('teamNotes')
        if team_notes:
            self.doc.add_heading('Team Notes', level=2)
            self.doc.add_paragraph(team_notes)

        # Last meeting recap (if available)
        last_meeting_recap = data.get('lastMeetingRecap', {})
        if last_meeting_recap:
            self.doc.add_heading('Last Meeting Recap', level=2)

            recap = last_meeting_recap.get('recap', '')
            if recap:
                self.doc.add_paragraph(recap)

            action_items = last_meeting_recap.get('actionItems', [])
            if action_items:
                self.doc.add_heading('Action Items from Last Meeting', level=3)
                for item in action_items:
                    para = self.doc.add_paragraph(item)
                    para.style = 'List Bullet'

        # Meeting topics/agenda items (if available as array)
        meeting_agenda = data.get('meetingAgenda', [])
        if meeting_agenda:
            self.doc.add_heading('Discussion Topics', level=2)

            for topic in meeting_agenda:
                if isinstance(topic, dict):
                    topic_name = topic.get('topic', 'Topic')
                    notes = topic.get('notes', '')

                    self.doc.add_heading(topic_name, level=3)
                    if notes:
                        self.doc.add_paragraph(notes)
                else:
                    self.doc.add_paragraph(str(topic), style='List Bullet')

        # Next meeting
        next_meeting = data.get('nextMeeting', {})
        if next_meeting:
            self.doc.add_heading('Next Meeting', level=2)

            scheduled_date = next_meeting.get('scheduledDate')
            next_agenda = next_meeting.get('agenda', '')

            if scheduled_date:
                para = self.doc.add_paragraph()
                para.add_run('Scheduled Date: ').bold = True
                para.add_run(scheduled_date)

            if next_agenda:
                self.doc.add_paragraph()
                para = self.doc.add_paragraph()
                para.add_run('Agenda: ').bold = True
                self.doc.add_paragraph(next_agenda)


# Create singleton instance
word_export_service = WordExportService()
