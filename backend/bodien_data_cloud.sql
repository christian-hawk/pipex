-- Bodien Test Data for Cloud SQL
-- Assumes Alembic migrations have been run (alembic upgrade head)

SET search_path TO external_data, compass, auth, public;

-- Define UUIDs as variables for readability
-- Household
\set household_uuid '18415000-0000-0000-0000-000000000000'

-- Persons
\set ron_uuid '1e649ecf-3277-4992-a62c-cc9cb751d1e1'
\set linda_uuid '2e649ecf-3277-4992-a62c-cc9cb751d1e2'
\set patrick_uuid '3e649ecf-3277-4992-a62c-cc9cb751d1e3'

-- Accounts
\set linda_ira_uuid 'a1111111-3277-4992-a62c-cc9cb751d1e1'
\set joint_nq_uuid 'a2222222-3277-4992-a62c-cc9cb751d1e2'
\set ron_ira_uuid 'a3333333-3277-4992-a62c-cc9cb751d1e3'
\set checking_uuid 'a4444444-3277-4992-a62c-cc9cb751d1e4'
\set savings_uuid 'a5555555-3277-4992-a62c-cc9cb751d1e5'

-- Meeting & Report
\set meeting_uuid 'f7218ecf-3277-4992-a62c-cc9cb751d107'
\set report_uuid '423b7952-f0d8-45ea-8514-e5c0e192cd68'

-- Clean up existing Bodien data if any
DELETE FROM compass.snapshots WHERE report_id = '423b7952-f0d8-45ea-8514-e5c0e192cd68'::uuid;
DELETE FROM external_data.account_beneficiaries WHERE account_id IN (
    SELECT account_id FROM external_data.accounts WHERE household_id = '18415000-0000-0000-0000-000000000000'::uuid
);
DELETE FROM external_data.accounts WHERE household_id = '18415000-0000-0000-0000-000000000000'::uuid;
DELETE FROM external_data.meetings WHERE meeting_id = 'f7218ecf-3277-4992-a62c-cc9cb751d107'::uuid;
DELETE FROM external_data.household_members WHERE household_id = '18415000-0000-0000-0000-000000000000'::uuid;
DELETE FROM external_data.persons WHERE person_id IN (
    '1e649ecf-3277-4992-a62c-cc9cb751d1e1'::uuid,
    '2e649ecf-3277-4992-a62c-cc9cb751d1e2'::uuid,
    '3e649ecf-3277-4992-a62c-cc9cb751d1e3'::uuid
);
DELETE FROM external_data.households WHERE household_id = '18415000-0000-0000-0000-000000000000'::uuid;

-- Insert Bodien household (with UUID)
INSERT INTO external_data.households (
    household_id,
    redtail_household_id,
    name,
    primary_phone,
    primary_email,
    address_street,
    address_city,
    address_state,
    address_zip,
    client_since
)
VALUES (
    '18415000-0000-0000-0000-000000000000'::uuid,
    '18415',
    'Ron & Linda Bodien',
    '7153168170',
    'lindajbodien@gmail.com',
    '4008 Nebraska Ave',
    'Nashville',
    'TN',
    '37209',
    '2020-05-04'
);

-- Insert persons (Ron, Linda, Patrick) - NO household_id column!
INSERT INTO external_data.persons (person_id, redtail_id, first_name, last_name, dob, email, phone)
VALUES
    ('1e649ecf-3277-4992-a62c-cc9cb751d1e1'::uuid, '107218', 'Ron', 'Bodien', '1950-03-15', NULL, NULL),
    ('2e649ecf-3277-4992-a62c-cc9cb751d1e2'::uuid, '107219', 'Linda', 'Bodien', '1952-08-22', 'lindajbodien@gmail.com', '7153168170'),
    ('3e649ecf-3277-4992-a62c-cc9cb751d1e3'::uuid, '107220', 'Patrick', 'Bodien', '1978-11-10', 'patrick.bodien@email.com', '612-555-9876');

-- Insert household members (joins persons to household)
INSERT INTO external_data.household_members (household_id, person_id, client_index)
VALUES
    ('18415000-0000-0000-0000-000000000000'::uuid, '1e649ecf-3277-4992-a62c-cc9cb751d1e1'::uuid, 0),
    ('18415000-0000-0000-0000-000000000000'::uuid, '2e649ecf-3277-4992-a62c-cc9cb751d1e2'::uuid, 1);

-- Insert accounts (with owner_id as UUID FK to persons, NO custodian/owner text columns)
INSERT INTO external_data.accounts (
    account_id,
    household_id,
    owner_id,
    name,
    account_type,
    balance,
    is_qualified,
    beneficiaries_text
)
VALUES
    (
        'a1111111-3277-4992-a62c-cc9cb751d1e1'::uuid,
        '18415000-0000-0000-0000-000000000000'::uuid,
        '2e649ecf-3277-4992-a62c-cc9cb751d1e2'::uuid,  -- Linda
        'Linda''s Evexia Income Alpha Trad IRA',
        'Traditional IRA',
        196434.00,
        true,
        'Patrick Bodien - 100%'
    ),
    (
        'a2222222-3277-4992-a62c-cc9cb751d1e2'::uuid,
        '18415000-0000-0000-0000-000000000000'::uuid,
        '1e649ecf-3277-4992-a62c-cc9cb751d1e1'::uuid,  -- Ron (primary owner for joint)
        'Joint Evexia Income Alpha NQ',
        'Brokerage',
        361089.00,
        false,
        'Patrick Bodien - 100%'
    ),
    (
        'a3333333-3277-4992-a62c-cc9cb751d1e3'::uuid,
        '18415000-0000-0000-0000-000000000000'::uuid,
        '1e649ecf-3277-4992-a62c-cc9cb751d1e1'::uuid,  -- Ron
        'Ron''s Evexia Growth Fund Trad IRA',
        'Traditional IRA',
        287987.00,
        true,
        'Patrick Bodien - 100%'
    ),
    (
        'a4444444-3277-4992-a62c-cc9cb751d1e4'::uuid,
        '18415000-0000-0000-0000-000000000000'::uuid,
        '1e649ecf-3277-4992-a62c-cc9cb751d1e1'::uuid,  -- Ron (primary owner for joint)
        'Schwab Checking',
        'Checking',
        25000.00,
        false,
        NULL
    ),
    (
        'a5555555-3277-4992-a62c-cc9cb751d1e5'::uuid,
        '18415000-0000-0000-0000-000000000000'::uuid,
        '1e649ecf-3277-4992-a62c-cc9cb751d1e1'::uuid,  -- Ron (primary owner for joint)
        'Schwab Savings',
        'Savings',
        15000.00,
        false,
        NULL
    );

-- Insert account beneficiaries
INSERT INTO external_data.account_beneficiaries (account_id, person_id, share_pct)
VALUES
    ('a1111111-3277-4992-a62c-cc9cb751d1e1'::uuid, '3e649ecf-3277-4992-a62c-cc9cb751d1e3'::uuid, 100.00),
    ('a2222222-3277-4992-a62c-cc9cb751d1e2'::uuid, '3e649ecf-3277-4992-a62c-cc9cb751d1e3'::uuid, 100.00),
    ('a3333333-3277-4992-a62c-cc9cb751d1e3'::uuid, '3e649ecf-3277-4992-a62c-cc9cb751d1e3'::uuid, 100.00);

-- Insert meeting
INSERT INTO external_data.meetings (meeting_id, household_id, meeting_date, meeting_type, team_notes)
VALUES (
    'f7218ecf-3277-4992-a62c-cc9cb751d107'::uuid,
    '18415000-0000-0000-0000-000000000000'::uuid,
    '2025-12-09',
    'Annual Review',
    'Focus Meeting 2 - Annual review and income planning discussion'
);

-- Insert compass snapshot (NO compass.reports table exists in migrations!)
INSERT INTO compass.snapshots (
    report_id,
    meeting_id,
    trigger_type,
    status,
    payload,
    created_at,
    generated_at
)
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
                    "beneficiariesText": "Patrick Bodien - 100%"
                },
                {
                    "name": "Joint Evexia Income Alpha NQ",
                    "accountType": "Brokerage",
                    "balance": 361089.00,
                    "isQualified": false,
                    "owner": "Ron & Linda Bodien (Joint)",
                    "custodian": "Schwab",
                    "beneficiariesText": "Patrick Bodien - 100%"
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
                        "email": "patrick.bodien@email.com"
                    }
                ],
                "beneficiariesText": "Patrick Bodien - Primary 100%",
                "doneThoughEvexia": true,
                "copyOnFile": true,
                "lastReview": "2025-07-15"
            },
            "professionalTeam": {
                "cpaName": "Johnson & Associates CPA",
                "cpaPhone": "615-555-0123",
                "cpaEmail": "mjohnson@johnsoncpa.com",
                "attorneyName": "Sarah Mitchell, Esq.",
                "attorneyPhone": "615-555-0456",
                "attorneyEmail": "smitchell@mitchelllaw.com"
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
            "attendees": ["Joel", "Jessica"],
            "preparedBy": ["Joel", "April"],
            "agenda": [
                "Topic 1: Income Department Review",
                "Topic 2: 2025 Tax Planning",
                "Topic 3: Estate Planning Review",
                "Topic 4: Iowa Home Sale Follow-up"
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
                "status": "Within target"
            }
        },
        "topics": [
            {
                "id": "topic-1",
                "title": "Income Department Review",
                "content": "Reviewed current income department status. Ron and Linda are at 4.7 years of income.",
                "category": "income"
            }
        ],
        "we_did": [
            {"description": "Reviewed income department status"},
            {"description": "Analyzed 2025 tax situation"}
        ],
        "they_did": [
            {"description": "Confirmed comfort with current income level"},
            {"description": "Agreed to increase federal withholding"}
        ],
        "next_meeting_actions": [
            {"action": "Implement 22% federal withholding change"},
            {"action": "Send POA copies to Schwab"}
        ],
        "notes": "Overall excellent meeting. Ron and Linda are in great financial shape."
    }'::jsonb,
    NOW(),
    NOW()
);
