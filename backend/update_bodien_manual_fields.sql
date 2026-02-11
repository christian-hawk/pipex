-- Update Bodien Compass with Manual Entry Fields
-- This updates the compass snapshot with all manually-entered fields for testing Step 2 & 3

BEGIN;

-- Update the compass snapshot with comprehensive manual entry fields
UPDATE compass.snapshots
SET payload = jsonb_set(
    jsonb_set(
        jsonb_set(
            jsonb_set(
                jsonb_set(
                    payload,
                    '{household,professionalTeam}',
                    '{
                        "cpaName": "Johnson & Associates CPA",
                        "cpaPhone": "615-555-0123",
                        "cpaEmail": "mjohnson@johnsoncpa.com",
                        "attorneyName": "Sarah Mitchell, Esq.",
                        "attorneyPhone": "615-555-0456",
                        "attorneyEmail": "smitchell@mitchelllaw.com",
                        "insuranceAgent": "Mark Davidson - State Farm",
                        "insurancePhone": "615-555-0789",
                        "insuranceEmail": "mark@statefarm.com"
                    }'::jsonb
                ),
                '{household,estatePlan,powerOfAttorney,financialPOAName}',
                '"Patrick Bodien"'::jsonb
            ),
            '{household,estatePlan,powerOfAttorney,healthcarePOAName}',
            '"Patrick Bodien"'::jsonb
        ),
        '{household,estatePlan,trustedContacts}',
        '[
            {
                "personId": "3e649ecf-3277-4992-a62c-cc9cb751d1e3",
                "name": "Patrick Bodien",
                "relationship": "son",
                "phone": "612-555-9876",
                "email": "patrick.bodien@email.com"
            }
        ]'::jsonb
    ),
    '{household,emergencyContact}',
    '"Patrick Bodien (Son) - 612-555-9876"'::jsonb
),
payload = jsonb_set(
    payload,
    '{household,taxAndAccountingNotes}',
    '"Evexia Accounting Client since 2024. Permission to share tax info given 11/12/2024. Current year estimated tax payments: Q1 $4,000, Q2 $4,000, Q3 $4,000, Q4 pending. May need to increase withholding on IRA distributions to avoid underpayment penalty."'::jsonb
),
payload = jsonb_set(
    payload,
    '{meeting,agenda}',
    '[
        "Topic 1: Income Department Review - Current status at 4.7 years vs 4-5 year target",
        "Topic 2: 2025 Tax Planning - Review withholding and projected underpayment",
        "Topic 3: Estate Planning & Beneficiary Review - Confirm all documents current",
        "Topic 4: Iowa Home Sale Proceeds - Review $350k deposit into Joint NQ account",
        "Topic 5: 2026 Planning - Discuss RMD strategy and potential Roth conversions"
    ]'::jsonb
),
payload = jsonb_set(
    payload,
    '{topics}',
    '[
        {
            "id": "topic-1",
            "title": "Income Department Review",
            "content": "Reviewed current income department status. Ron and Linda are at 4.7 years of income, which is within their comfort spectrum target of 4-5 years. Linda'\''s Traditional IRA generates $3,176.47 monthly gross ($2,700 net after 15% withholding), satisfying her 2025 RMD of $28,134.60. Joint NQ account provides $6,487.06 monthly for travel ($1,500) and mortgage ($4,987.06). Discussed potential sweep of $33,000 from growth account to increase income years to 5.0 target.",
            "category": "income"
        },
        {
            "id": "topic-2",
            "title": "2025 Tax Planning",
            "content": "Currently in 12% federal bracket with no state tax (TN resident). Current withholding is 15% federal on IRA distributions. Projected underpayment of $4,000-5,000 for 2025 due to Iowa home sale capital gains and increased IRA distributions. RECOMMENDATION: Increase federal withholding to 22% on remaining 2025 and all 2026 IRA distributions. This will add approximately $222/month in additional withholding but will prevent underpayment penalties and quarterly payment requirements.",
            "category": "tax"
        },
        {
            "id": "topic-3",
            "title": "Estate Planning Update",
            "content": "All estate documents current and on file with Evexia. Financial and Healthcare POA executed with Patrick Bodien as agent. Documents reviewed 7/15/2025. Beneficiary designations confirmed: Patrick Bodien primary on all accounts, Bodien Trust as contingent. Discussed importance of keeping beneficiaries current and reviewing annually. POA documents on file at Evexia but need to send copies to Schwab for their records.",
            "category": "estate"
        },
        {
            "id": "topic-4",
            "title": "Iowa Home Sale Follow-up",
            "content": "Successfully deposited $350,000 from Iowa home sale into Joint Evexia Income Alpha NQ account (February 2025). Funds immediately invested according to Income Alpha strategy. This significantly increased non-qualified assets and provides additional flexibility for future income needs. Discussed tax implications - long-term capital gains already accounted for in 2024 tax return. No additional action needed.",
            "category": "portfolio"
        }
    ]'::jsonb
),
payload = jsonb_set(
    payload,
    '{we_did}',
    '[
        {"description": "Reviewed income department status - confirmed 4.7 years within target range"},
        {"description": "Analyzed 2025 tax situation and identified potential underpayment issue"},
        {"description": "Confirmed all estate documents current and beneficiaries properly designated"},
        {"description": "Reviewed Iowa home sale proceeds deposit and investment allocation"},
        {"description": "Discussed Ron'\''s one-time RMD distribution used for water filtration system"},
        {"description": "Calculated recommended sweep amount to reach 5.0 year income target"}
    ]'::jsonb
),
payload = jsonb_set(
    payload,
    '{they_did}',
    '[
        {"description": "Confirmed comfort with current 4.7 year income level"},
        {"description": "Agreed to increase federal withholding to 22% on IRA distributions"},
        {"description": "Reviewed and confirmed estate documents and POA arrangements"},
        {"description": "Discussed travel plans for 2026 - considering European river cruise"}
    ]'::jsonb
),
payload = jsonb_set(
    payload,
    '{next_meeting_actions}',
    '[
        {"action": "Implement 22% federal withholding change on Linda'\''s Traditional IRA distributions (Evexia action)"},
        {"action": "Send POA copies to Schwab for their records (Evexia action)"},
        {"action": "Execute recommended $33k sweep from Ron'\''s Growth IRA to Linda'\''s Income Alpha IRA if approved (Evexia action)"},
        {"action": "Review 2025 tax return when completed by Johnson & Associates (Client & Evexia)"},
        {"action": "Schedule beneficiary review for annual checkup in June 2026 (Evexia action)"},
        {"action": "Provide updated travel fund needs estimate after booking cruise (Client action)"}
    ]'::jsonb
),
payload = jsonb_set(
    payload,
    '{notes}',
    '"Overall excellent meeting. Ron and Linda are in great financial shape with income department well-positioned at 4.7 years. The Iowa home sale proceeds significantly strengthened their non-qualified account base. Tax withholding adjustment will prevent future underpayment issues. Estate documents are current and properly structured. Both clients expressed satisfaction with portfolio performance and Evexia'\''s proactive communication. Next Focus Meeting scheduled for June 2026."'::jsonb
),
payload = jsonb_set(
    payload,
    '{calculations,taxPlanning,notes}',
    '"Current 12% federal bracket appropriate for income level. Tennessee residency provides state tax benefit. Increased withholding to 22% will cover projected liability and provide small refund. Monitor IRMAA brackets for Medicare premiums - currently well below thresholds. Consider Roth conversion opportunities in future years if income drops or tax brackets change."'::jsonb
)
WHERE report_id = '423b7952-f0d8-45ea-8514-e5c0e192cd68';

-- Verify the update
SELECT
    report_id,
    status,
    payload -> 'household' -> 'professionalTeam' ->> 'cpaName' as cpa_name,
    payload -> 'household' -> 'professionalTeam' ->> 'attorneyName' as attorney_name,
    payload -> 'household' -> 'estatePlan' -> 'powerOfAttorney' ->> 'financialPOAName' as poa_name,
    jsonb_array_length(payload -> 'topics') as topic_count,
    jsonb_array_length(payload -> 'we_did') as we_did_count,
    jsonb_array_length(payload -> 'next_meeting_actions') as action_count
FROM compass.snapshots
WHERE report_id = '423b7952-f0d8-45ea-8514-e5c0e192cd68';

COMMIT;
