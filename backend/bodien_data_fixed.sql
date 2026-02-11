-- Bodien Test Data for Cloud SQL (Fixed with correct UUIDs)
-- Based on actual backend SQLAlchemy models

SET search_path TO external_data, compass, public;

-- Clean up existing Bodien data if any
DELETE FROM compass.snapshots WHERE report_id = '423b7952-f0d8-45ea-8514-e5c0e192cd68'::uuid;
DELETE FROM external_data.meetings WHERE meeting_id = 'f7218ecf-3277-4992-a62c-cc9cb751d107'::uuid;
DELETE FROM external_data.account_beneficiaries WHERE account_id IN (
    SELECT account_id FROM external_data.accounts WHERE household_id = '18415000-0000-0000-0000-000000000000'::uuid
);
DELETE FROM external_data.accounts WHERE household_id = '18415000-0000-0000-0000-000000000000'::uuid;
DELETE FROM external_data.household_members WHERE household_id = '18415000-0000-0000-0000-000000000000'::uuid;
DELETE FROM external_data.persons WHERE household_id = '18415000-0000-0000-0000-000000000000'::uuid;
DELETE FROM external_data.households WHERE household_id = '18415000-0000-0000-0000-000000000000'::uuid;

-- Insert Bodien household (UUID format)
INSERT INTO external_data.households (household_id, redtail_household_id, name, address_street, address_city, address_state, address_zip, primary_phone, primary_email, client_since)
VALUES (
    '18415000-0000-0000-0000-000000000000'::uuid,
    '18415',
    'Ron & Linda Bodien',
    '4008 Nebraska Ave',
    'Nashville',
    'TN',
    '37209',
    '7153168170',
    'lindajbodien@gmail.com',
    '2020-05-04'
);

-- Insert persons (Ron, Linda, Patrick)
INSERT INTO external_data.persons (person_id, redtail_contact_id, household_id, first_name, last_name, date_of_birth, email, phone)
VALUES
    ('1e649ecf-3277-4992-a62c-cc9cb751d1e1'::uuid, '107218', '18415000-0000-0000-0000-000000000000'::uuid, 'Ron', 'Bodien', '1950-03-15', NULL, NULL),
    ('2e649ecf-3277-4992-a62c-cc9cb751d1e2'::uuid, '107219', '18415000-0000-0000-0000-000000000000'::uuid, 'Linda', 'Bodien', '1952-08-22', 'lindajbodien@gmail.com', '7153168170'),
    ('3e649ecf-3277-4992-a62c-cc9cb751d1e3'::uuid, '107220', '18415000-0000-0000-0000-000000000000'::uuid, 'Patrick', 'Bodien', '1978-11-10', 'patrick.bodien@email.com', '612-555-9876');

-- Insert household members
INSERT INTO external_data.household_members (household_id, person_id, relationship_type)
VALUES
    ('18415000-0000-0000-0000-000000000000'::uuid, '1e649ecf-3277-4992-a62c-cc9cb751d1e1'::uuid, 'primary'),
    ('18415000-0000-0000-0000-000000000000'::uuid, '2e649ecf-3277-4992-a62c-cc9cb751d1e2'::uuid, 'spouse');

-- Insert accounts
INSERT INTO external_data.accounts (account_id, household_id, account_name, account_type, balance, custodian, primary_owner_name, is_qualified)
VALUES
    ('a1111111-3277-4992-a62c-cc9cb751d1e1'::uuid, '18415000-0000-0000-0000-000000000000'::uuid, 'Linda''s Evexia Income Alpha Trad IRA', 'Traditional IRA', 196434.00, 'Schwab', 'Linda Bodien', true),
    ('a2222222-3277-4992-a62c-cc9cb751d1e2'::uuid, '18415000-0000-0000-0000-000000000000'::uuid, 'Joint Evexia Income Alpha NQ', 'Brokerage', 361089.00, 'Schwab', 'Ron & Linda Bodien', false),
    ('a3333333-3277-4992-a62c-cc9cb751d1e3'::uuid, '18415000-0000-0000-0000-000000000000'::uuid, 'Ron''s Evexia Growth Fund Trad IRA', 'Traditional IRA', 287987.00, 'Schwab', 'Ron Bodien', true),
    ('a4444444-3277-4992-a62c-cc9cb751d1e4'::uuid, '18415000-0000-0000-0000-000000000000'::uuid, 'Schwab Checking', 'Checking', 25000.00, 'Schwab', 'Ron & Linda Bodien', false),
    ('a5555555-3277-4992-a62c-cc9cb751d1e5'::uuid, '18415000-0000-0000-0000-000000000000'::uuid, 'Schwab Savings', 'Savings', 15000.00, 'Schwab', 'Ron & Linda Bodien', false);

-- Insert account beneficiaries
INSERT INTO external_data.account_beneficiaries (account_id, person_id, beneficiary_type, share_percentage)
VALUES
    ('a1111111-3277-4992-a62c-cc9cb751d1e1'::uuid, '3e649ecf-3277-4992-a62c-cc9cb751d1e3'::uuid, 'primary', 100.00),
    ('a2222222-3277-4992-a62c-cc9cb751d1e2'::uuid, '3e649ecf-3277-4992-a62c-cc9cb751d1e3'::uuid, 'primary', 100.00),
    ('a3333333-3277-4992-a62c-cc9cb751d1e3'::uuid, '3e649ecf-3277-4992-a62c-cc9cb751d1e3'::uuid, 'primary', 100.00);

-- Insert meeting
INSERT INTO external_data.meetings (meeting_id, household_id, redtail_activity_id, meeting_date, meeting_type, notes)
VALUES (
    'f7218ecf-3277-4992-a62c-cc9cb751d107'::uuid,
    '18415000-0000-0000-0000-000000000000'::uuid,
    '107218',
    '2025-12-09',
    'Annual Review',
    'Focus Meeting 2 - Annual review and income planning discussion'
);

-- Insert compass snapshot with complete Bodien data
INSERT INTO compass.snapshots (report_id, meeting_id, trigger_type, status, payload, created_at)
VALUES (
    '423b7952-f0d8-45ea-8514-e5c0e192cd68'::uuid,
    'f7218ecf-3277-4992-a62c-cc9cb751d107'::uuid,
    'manual',
    'draft',
    '{
        "household": {
            "name": "Ron & Linda Bodien",
            "clients": [
                {
                    "firstName": "Ron",
                    "lastName": "Bodien",
                    "age": 75,
                    "email": null,
                    "employment": "Retired"
                },
                {
                    "firstName": "Linda",
                    "lastName": "Bodien",
                    "age": 73,
                    "email": "lindajbodien@gmail.com",
                    "employment": "Retired"
                }
            ],
            "contactInfo": {
                "phone": "7153168170",
                "address": "4008 Nebraska Ave, Nashville, TN 37209",
                "email": "lindajbodien@gmail.com",
                "clientSince": "2020-05-04"
            },
            "accounts": [
                {
                    "name": "Lindas Evexia Income Alpha Trad IRA",
                    "accountType": "Traditional IRA",
                    "balance": 196434.00,
                    "isQualified": true,
                    "owner": "Linda Bodien",
                    "custodian": "Schwab",
                    "beneficiariesText": "Patrick Bodien - 100%",
                    "distributions": {
                        "monthlyGross": 3176.47,
                        "monthlyNet": 2700.00,
                        "federalWithholding": 15,
                        "purpose": "RMD Satisfaction"
                    },
                    "rmd": {
                        "year": 2025,
                        "required": 28134.60,
                        "satisfied": true
                    }
                },
                {
                    "name": "Joint Evexia Income Alpha NQ",
                    "accountType": "Brokerage",
                    "balance": 361089.00,
                    "isQualified": false,
                    "owner": "Ron & Linda Bodien (Joint)",
                    "custodian": "Schwab",
                    "beneficiariesText": "Patrick Bodien - 100%",
                    "distributions": {
                        "monthlyGross": 6487.06,
                        "monthlyNet": 6487.06,
                        "federalWithholding": 0,
                        "purpose": "Travel and Mortgage"
                    }
                },
                {
                    "name": "Rons Evexia Growth Fund Trad IRA",
                    "accountType": "Traditional IRA",
                    "balance": 287987.00,
                    "isQualified": true,
                    "owner": "Ron Bodien",
                    "custodian": "Schwab",
                    "beneficiariesText": "Patrick Bodien - 100%"
                },
                {
                    "name": "Schwab Checking",
                    "accountType": "Checking",
                    "balance": 25000.00,
                    "isQualified": false,
                    "owner": "Ron & Linda Bodien (Joint)",
                    "custodian": "Schwab"
                },
                {
                    "name": "Schwab Savings",
                    "accountType": "Savings",
                    "balance": 15000.00,
                    "isQualified": false,
                    "owner": "Ron & Linda Bodien (Joint)",
                    "custodian": "Schwab"
                }
            ],
            "estatePlan": {
                "powerOfAttorney": {
                    "hasFinancialPOA": true,
                    "financialPOAName": "Patrick Bodien",
                    "hasHealthcarePOA": true,
                    "healthcarePOAName": "Patrick Bodien",
                    "status": "active"
                },
                "trustedContacts": [
                    {
                        "name": "Patrick Bodien",
                        "relationship": "son",
                        "phone": "612-555-9876",
                        "email": "patrick.bodien@email.com",
                        "personId": "3e649ecf-3277-4992-a62c-cc9cb751d1e3"
                    }
                ],
                "beneficiariesText": "Patrick Bodien - Primary 100%",
                "doneThoughEvexia": true,
                "copyOnFile": true,
                "estateDocsLocation": "Evexia Vault",
                "lastReview": "2025-07-15"
            },
            "professionalTeam": {
                "cpaName": "Johnson & Associates CPA",
                "cpaPhone": "615-555-0123",
                "cpaEmail": "mjohnson@johnsoncpa.com",
                "attorneyName": "Sarah Mitchell, Esq.",
                "attorneyPhone": "615-555-0456",
                "attorneyEmail": "smitchell@mitchelllaw.com",
                "insuranceAgent": "Mark Davidson - State Farm",
                "insurancePhone": "615-555-0789",
                "insuranceEmail": "mark@statefarm.com"
            },
            "emergencyContact": "Patrick Bodien (Son) - 612-555-9876",
            "compliance": {
                "poaOnFileEvexia": true,
                "poaOnFileCustodian": false
            }
        },
        "meeting": {
            "id": "f7218ecf-3277-4992-a62c-cc9cb751d107",
            "date": "2025-12-09",
            "type": "Annual Review",
            "series": "Focus Meeting 2",
            "lastMeeting": "2025-06-15",
            "attendees": ["Joel", "Jessica"],
            "preparedBy": ["Joel", "April"],
            "agenda": [
                "Topic 1: Income Department Review - Current status at 4.7 years vs 4-5 year target",
                "Topic 2: 2025 Tax Planning - Review withholding and projected underpayment",
                "Topic 3: Estate Planning & Beneficiary Review - Confirm all documents current",
                "Topic 4: Iowa Home Sale Proceeds - Review $350k deposit into Joint NQ account",
                "Topic 5: 2026 Planning - Discuss RMD strategy and potential Roth conversions"
            ],
            "milestones": {
                "clientAnniversary": "2020-05-04",
                "yearsAsClient": 5,
                "founderProBono": true,
                "comfortSpectrum": "4-5 years",
                "currentStatus": "Within target (4.7 years)"
            }
        },
        "calculations": {
            "incomeYears": {
                "totalIncomeAccounts": 557523.00,
                "monthlyDistributions": 9663.53,
                "annualWithdrawals": 115962.36,
                "incomeYears": 4.7,
                "targetRange": "4-5 years",
                "status": "Within target",
                "breakdown": {
                    "Lindas Evexia Income Alpha Trad IRA": 196434.00,
                    "Joint Evexia Income Alpha NQ": 361089.00
                }
            },
            "rmd": {
                "ron": {
                    "age": 75,
                    "factor": 24.6,
                    "required": 11707.60,
                    "ytd": 11707.60,
                    "satisfied": true
                },
                "linda": {
                    "age": 73,
                    "factor": 26.5,
                    "required": 28134.60,
                    "ytd": 38117.64,
                    "satisfied": true
                }
            },
            "taxPlanning": {
                "federalBracket": "12%",
                "stateTax": "None (TN)",
                "currentWithholding": "15% on IRA distributions",
                "projectedUnderpayment": "$4,000-5,000",
                "recommendation": "Increase federal withholding to 22% on remaining 2025 and all 2026 IRA distributions"
            },
            "recommendedSweep": {
                "amount": 33000,
                "from": "Rons Evexia Growth Fund Trad IRA",
                "to": "Lindas Evexia Income Alpha Trad IRA",
                "purpose": "Increase income years from 4.7 to 5.0 target",
                "newBalance": 590523.00,
                "newIncomeYears": 5.0
            }
        },
        "topics": [
            {
                "id": "topic-1",
                "title": "Income Department Review",
                "content": "Reviewed current income department status. Ron and Linda are at 4.7 years of income, which is within their comfort spectrum target of 4-5 years. Lindas Traditional IRA generates $3176.47 monthly gross ($2700 net after 15% withholding), satisfying her 2025 RMD of $28134.60. Joint NQ account provides $6487.06 monthly for travel ($1500) and mortgage ($4987.06). Discussed potential sweep of $33000 from growth account to increase income years to 5.0 target.",
                "category": "income"
            },
            {
                "id": "topic-2",
                "title": "2025 Tax Planning",
                "content": "Currently in 12% federal bracket with no state tax (TN resident). Current withholding is 15% federal on IRA distributions. Projected underpayment of $4000-5000 for 2025 due to Iowa home sale capital gains and increased IRA distributions. RECOMMENDATION: Increase federal withholding to 22% on remaining 2025 and all 2026 IRA distributions.",
                "category": "tax"
            },
            {
                "id": "topic-3",
                "title": "Estate Planning Update",
                "content": "All estate documents current and on file with Evexia. Financial and Healthcare POA executed with Patrick Bodien as agent. Documents reviewed 7/15/2025. Beneficiary designations confirmed: Patrick Bodien primary on all accounts, Bodien Trust as contingent. POA documents on file at Evexia but need to send copies to Schwab.",
                "category": "estate"
            },
            {
                "id": "topic-4",
                "title": "Iowa Home Sale Follow-up",
                "content": "Successfully deposited $350000 from Iowa home sale into Joint Evexia Income Alpha NQ account (February 2025). Funds immediately invested according to Income Alpha strategy. This significantly increased non-qualified assets and provides additional flexibility for future income needs.",
                "category": "portfolio"
            }
        ],
        "we_did": [
            {"description": "Reviewed income department status - confirmed 4.7 years within target range"},
            {"description": "Analyzed 2025 tax situation and identified potential underpayment issue"},
            {"description": "Confirmed all estate documents current and beneficiaries properly designated"},
            {"description": "Reviewed Iowa home sale proceeds deposit and investment allocation"},
            {"description": "Discussed Rons one-time RMD distribution used for water filtration system"},
            {"description": "Calculated recommended sweep amount to reach 5.0 year income target"}
        ],
        "they_did": [
            {"description": "Confirmed comfort with current 4.7 year income level"},
            {"description": "Agreed to increase federal withholding to 22% on IRA distributions"},
            {"description": "Reviewed and confirmed estate documents and POA arrangements"},
            {"description": "Discussed travel plans for 2026 - considering European river cruise"}
        ],
        "next_meeting_actions": [
            {"action": "Implement 22% federal withholding change on Lindas Traditional IRA distributions (Evexia action)"},
            {"action": "Send POA copies to Schwab for their records (Evexia action)"},
            {"action": "Execute recommended $33k sweep from Rons Growth IRA to Lindas Income Alpha IRA if approved (Evexia action)"},
            {"action": "Review 2025 tax return when completed by Johnson & Associates (Client & Evexia)"},
            {"action": "Schedule beneficiary review for annual checkup in June 2026 (Evexia action)"},
            {"action": "Provide updated travel fund needs estimate after booking cruise (Client action)"}
        ],
        "notes": "Overall excellent meeting. Ron and Linda are in great financial shape with income department well-positioned at 4.7 years. The Iowa home sale proceeds significantly strengthened their non-qualified account base. Tax withholding adjustment will prevent future underpayment issues. Estate documents are current and properly structured. Both clients expressed satisfaction with portfolio performance and Evexias proactive communication. Next Focus Meeting scheduled for June 2026."
    }'::jsonb,
    NOW()
);
