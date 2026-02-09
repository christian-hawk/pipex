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
        household_info = data.get('householdInfo', {})
        client_name = household_info.get('householdName', 'Client')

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
        meeting_completion = data.get('meetingCompletion', {})
        self.doc.add_paragraph(f"Meeting Date: {datetime.now().strftime('%B %d, %Y')}")

        prepared_by = meeting_completion.get('preparedBy', [])
        if prepared_by:
            self.doc.add_paragraph(f"Prepared By: {', '.join(prepared_by)}")

        attendees = meeting_completion.get('meetingAttendees', [])
        if attendees:
            self.doc.add_paragraph(f"Attendees: {', '.join(attendees)}")

        self.doc.add_paragraph()  # Spacing

        # Key highlights
        self.doc.add_heading('Key Highlights', level=2)

        # Portfolio summary
        portfolio = data.get('portfolio', {})
        aum_total = portfolio.get('totalAUM', 0)
        self.doc.add_paragraph(f"• Total Assets Under Management: ${aum_total:,.2f}")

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
        household_info = data.get('householdInfo', {})
        client_info = data.get('clientInfo', {})

        # Create table for client details
        table = self.doc.add_table(rows=1, cols=2)
        table.style = 'Light Grid Accent 1'

        # Header row
        hdr_cells = table.rows[0].cells
        hdr_cells[0].text = 'Field'
        hdr_cells[1].text = 'Value'

        # Add client data
        client_data = [
            ('Household Name', household_info.get('householdName', 'N/A')),
            ('Primary Client', client_info.get('primaryClient', 'N/A')),
            ('Spouse/Partner', client_info.get('spouse', 'N/A')),
            ('Client Since', household_info.get('clientSince', 'N/A')),
            ('Phone', client_info.get('phone', 'N/A')),
            ('Email', client_info.get('email', 'N/A')),
            ('Address', client_info.get('address', 'N/A')),
        ]

        for field, value in client_data:
            row_cells = table.add_row().cells
            row_cells[0].text = field
            row_cells[1].text = str(value)

        self.doc.add_paragraph()  # Spacing

    def _add_portfolio_summary(self, data: Dict[str, Any]):
        """Add portfolio summary section."""
        self.doc.add_heading('Portfolio Summary', level=1)

        portfolio = data.get('portfolio', {})

        # Total AUM
        aum_total = portfolio.get('totalAUM', 0)
        para = self.doc.add_paragraph()
        para.add_run('Total Assets Under Management: ').bold = True
        para.add_run(f"${aum_total:,.2f}")

        # Asset allocation
        qualified = portfolio.get('qualifiedBalance', 0)
        non_qualified = portfolio.get('nonQualifiedBalance', 0)

        self.doc.add_heading('Asset Allocation', level=2)
        para = self.doc.add_paragraph()
        para.add_run(f"Qualified Accounts: ${qualified:,.2f}\n")
        para.add_run(f"Non-Qualified Accounts: ${non_qualified:,.2f}")

        # Accounts list
        accounts = portfolio.get('accounts', [])
        if accounts:
            self.doc.add_heading('Account Details', level=2)

            for account in accounts:
                account_name = account.get('accountName', 'Account')
                balance = account.get('balance', 0)
                account_type = account.get('accountType', 'N/A')

                para = self.doc.add_paragraph()
                para.add_run(f"{account_name}\n").bold = True
                para.add_run(f"Type: {account_type}\n")
                para.add_run(f"Balance: ${balance:,.2f}")
                para.style = 'List Bullet'

        self.doc.add_page_break()

    def _add_income_planning(self, data: Dict[str, Any]):
        """Add income planning section."""
        self.doc.add_heading('Income Planning', level=1)

        income_dept = data.get('incomeDepartment', {})

        # Current income
        current_income = income_dept.get('currentIncome', {})
        if current_income:
            self.doc.add_heading('Current Income', level=2)

            sources = current_income.get('sources', [])
            for source in sources:
                source_name = source.get('name', 'Source')
                amount = source.get('amount', 0)

                para = self.doc.add_paragraph()
                para.add_run(f"{source_name}: ").bold = True
                para.add_run(f"${amount:,.2f}")

        # Retirement income
        retirement_income = income_dept.get('retirementIncome', {})
        if retirement_income:
            self.doc.add_heading('Retirement Income Projection', level=2)

            projected_amount = retirement_income.get('projectedMonthlyIncome', 0)
            para = self.doc.add_paragraph()
            para.add_run('Projected Monthly Income: ').bold = True
            para.add_run(f"${projected_amount:,.2f}")

        self.doc.add_page_break()

    def _add_tax_planning(self, data: Dict[str, Any]):
        """Add tax planning section."""
        self.doc.add_heading('Tax Planning', level=1)

        tax_info = data.get('taxInfo', {})

        # Tax bracket
        tax_bracket = tax_info.get('currentTaxBracket', 'N/A')
        para = self.doc.add_paragraph()
        para.add_run('Current Tax Bracket: ').bold = True
        para.add_run(tax_bracket)

        # Tax considerations
        considerations = tax_info.get('taxConsiderations', '')
        if considerations:
            self.doc.add_heading('Tax Considerations', level=2)
            self.doc.add_paragraph(considerations)

        # RMD info
        rmd_info = tax_info.get('rmdInfo', {})
        if rmd_info:
            self.doc.add_heading('Required Minimum Distributions (RMDs)', level=2)

            rmd_age = rmd_info.get('rmdAge')
            rmd_amount = rmd_info.get('projectedRMD', 0)

            if rmd_age:
                self.doc.add_paragraph(f"RMD Age: {rmd_age}")
            if rmd_amount:
                self.doc.add_paragraph(f"Projected RMD: ${rmd_amount:,.2f}")

        self.doc.add_page_break()

    def _add_estate_planning(self, data: Dict[str, Any]):
        """Add estate planning section."""
        self.doc.add_heading('Estate Planning', level=1)

        estate_info = data.get('estateInfo', {})

        # Estate documents
        self.doc.add_heading('Estate Documents', level=2)

        estate_data = [
            ('Trust Type', estate_info.get('trustType', 'N/A')),
            ('Will Location', estate_info.get('willLocation', 'N/A')),
            ('Last Updated', estate_info.get('lastUpdated', 'N/A')),
            ('Attorney', estate_info.get('attorney', 'N/A')),
        ]

        for field, value in estate_data:
            para = self.doc.add_paragraph()
            para.add_run(f"{field}: ").bold = True
            para.add_run(str(value))

        # Beneficiaries
        beneficiaries = estate_info.get('beneficiaries', [])
        if beneficiaries:
            self.doc.add_heading('Beneficiaries', level=2)

            for beneficiary in beneficiaries:
                name = beneficiary.get('name', 'N/A')
                relationship = beneficiary.get('relationship', 'N/A')
                percentage = beneficiary.get('percentage', 0)

                para = self.doc.add_paragraph()
                para.add_run(f"{name} ({relationship}): ").bold = True
                para.add_run(f"{percentage}%")
                para.style = 'List Bullet'

        self.doc.add_page_break()

    def _add_meeting_notes(self, data: Dict[str, Any]):
        """Add meeting notes section."""
        self.doc.add_heading('Meeting Notes', level=1)

        # Last meeting recap
        last_meeting = data.get('lastMeetingRecap', {})
        if last_meeting:
            self.doc.add_heading('Last Meeting Recap', level=2)

            recap = last_meeting.get('recap', '')
            if recap:
                self.doc.add_paragraph(recap)

            action_items = last_meeting.get('actionItems', [])
            if action_items:
                self.doc.add_heading('Action Items from Last Meeting', level=3)
                for item in action_items:
                    para = self.doc.add_paragraph(item)
                    para.style = 'List Bullet'

        # Meeting topics
        meeting_topics = data.get('meetingTopics', [])
        if meeting_topics:
            self.doc.add_heading('Discussion Topics', level=2)

            for topic in meeting_topics:
                topic_name = topic.get('topic', 'Topic')
                notes = topic.get('notes', '')

                self.doc.add_heading(topic_name, level=3)
                if notes:
                    self.doc.add_paragraph(notes)

        # Next meeting
        next_meeting = data.get('nextMeeting', {})
        if next_meeting:
            self.doc.add_heading('Next Meeting', level=2)

            scheduled_date = next_meeting.get('scheduledDate')
            agenda = next_meeting.get('agenda', '')

            if scheduled_date:
                para = self.doc.add_paragraph()
                para.add_run('Scheduled Date: ').bold = True
                para.add_run(scheduled_date)

            if agenda:
                self.doc.add_paragraph()
                para = self.doc.add_paragraph()
                para.add_run('Agenda: ').bold = True
                self.doc.add_paragraph(agenda)


# Create singleton instance
word_export_service = WordExportService()
