-- Bodien Family Test Data
-- Compass ID: 423b7952-f0d8-45ea-8514-e5c0e192cd68
-- Household ID: 18415 (from Redtail)
-- Activity ID: 107218

-- First, let's create the household
INSERT INTO external_data.households (
    household_id,
    name,
    client_since,
    referral_source,
    redtail_contact_id,
    category,
    created_at,
    updated_at
) VALUES (
    'd2649ecf-3277-4992-a62c-cc9cb751d1e5',  -- household_id
    'Ron & Linda Bodien',
    '2020-05-04',
    'Existing Client',
    '18415',
    'Active Client',
    NOW(),
    NOW()
) ON CONFLICT (household_id) DO UPDATE SET
    name = EXCLUDED.name,
    client_since = EXCLUDED.client_since,
    referral_source = EXCLUDED.referral_source,
    category = EXCLUDED.category,
    updated_at = NOW();

-- Insert Ron Bodien (Primary Client)
INSERT INTO external_data.persons (
    person_id,
    first_name,
    last_name,
    date_of_birth,
    email,
    phone,
    redtail_contact_id,
    created_at,
    updated_at
) VALUES (
    '1e649ecf-3277-4992-a62c-cc9cb751d1e1',  -- person_id for Ron
    'Ron',
    'Bodien',
    '1950-08-19',
    NULL,
    NULL,
    '18415',
    NOW(),
    NOW()
) ON CONFLICT (person_id) DO UPDATE SET
    first_name = EXCLUDED.first_name,
    last_name = EXCLUDED.last_name,
    date_of_birth = EXCLUDED.date_of_birth,
    updated_at = NOW();

-- Insert Linda Bodien (Spouse)
INSERT INTO external_data.persons (
    person_id,
    first_name,
    last_name,
    date_of_birth,
    email,
    phone,
    redtail_contact_id,
    created_at,
    updated_at
) VALUES (
    '2e649ecf-3277-4992-a62c-cc9cb751d1e2',  -- person_id for Linda
    'Linda',
    'Bodien',
    '1952-03-21',
    'lindajbodien@gmail.com',
    NULL,
    '18415',
    NOW(),
    NOW()
) ON CONFLICT (person_id) DO UPDATE SET
    first_name = EXCLUDED.first_name,
    last_name = EXCLUDED.last_name,
    date_of_birth = EXCLUDED.date_of_birth,
    email = EXCLUDED.email,
    updated_at = NOW();

-- Link persons to household
INSERT INTO external_data.household_members (
    household_id,
    person_id,
    relationship_type,
    is_primary
) VALUES
    ('d2649ecf-3277-4992-a62c-cc9cb751d1e5', '1e649ecf-3277-4992-a62c-cc9cb751d1e1', 'client', true),
    ('d2649ecf-3277-4992-a62c-cc9cb751d1e5', '2e649ecf-3277-4992-a62c-cc9cb751d1e2', 'spouse', false)
ON CONFLICT (household_id, person_id) DO NOTHING;

-- Insert Patrick Bodien (Son - Beneficiary)
INSERT INTO external_data.persons (
    person_id,
    first_name,
    last_name,
    created_at,
    updated_at
) VALUES (
    '3e649ecf-3277-4992-a62c-cc9cb751d1e3',  -- person_id for Patrick
    'Patrick',
    'Bodien',
    NOW(),
    NOW()
) ON CONFLICT (person_id) DO UPDATE SET
    first_name = EXCLUDED.first_name,
    last_name = EXCLUDED.last_name,
    updated_at = NOW();

-- Insert Account 1: Linda's Traditional IRA (Income Alpha)
INSERT INTO external_data.accounts (
    account_id,
    household_id,
    name,
    account_type,
    balance,
    is_qualified,
    custodian,
    owner_person_id,
    beneficiaries_text,
    created_at,
    updated_at
) VALUES (
    'acc1-linda-trad-ira-001',
    'd2649ecf-3277-4992-a62c-cc9cb751d1e5',
    'Linda''s Evexia Income Alpha Trad IRA',
    'Traditional IRA',
    196434.00,
    true,
    'Schwab',
    '2e649ecf-3277-4992-a62c-cc9cb751d1e2',  -- Linda
    'Patrick Bodien (son), Bodien Trust (contingent)',
    NOW(),
    NOW()
) ON CONFLICT (account_id) DO UPDATE SET
    name = EXCLUDED.name,
    balance = EXCLUDED.balance,
    beneficiaries_text = EXCLUDED.beneficiaries_text,
    updated_at = NOW();

-- Add beneficiary for Linda's IRA
INSERT INTO external_data.account_beneficiaries (
    account_id,
    person_id,
    share_percentage,
    beneficiary_type,
    relationship
) VALUES (
    'acc1-linda-trad-ira-001',
    '3e649ecf-3277-4992-a62c-cc9cb751d1e3',  -- Patrick
    100.0,
    'primary',
    'son'
) ON CONFLICT (account_id, person_id) DO UPDATE SET
    share_percentage = EXCLUDED.share_percentage,
    beneficiary_type = EXCLUDED.beneficiary_type;

-- Insert Account 2: Joint Non-Qualified (Income Alpha)
INSERT INTO external_data.accounts (
    account_id,
    household_id,
    name,
    account_type,
    balance,
    is_qualified,
    custodian,
    owner_person_id,
    beneficiaries_text,
    created_at,
    updated_at
) VALUES (
    'acc2-joint-nq-001',
    'd2649ecf-3277-4992-a62c-cc9cb751d1e5',
    'Joint Evexia Income Alpha NQ',
    'Brokerage',
    361089.00,
    false,
    'Schwab',
    '1e649ecf-3277-4992-a62c-cc9cb751d1e1',  -- Ron (joint ownership implied)
    'Patrick Bodien (son), Bodien Trust (contingent) - Update pending with Schwab',
    NOW(),
    NOW()
) ON CONFLICT (account_id) DO UPDATE SET
    name = EXCLUDED.name,
    balance = EXCLUDED.balance,
    beneficiaries_text = EXCLUDED.beneficiaries_text,
    updated_at = NOW();

-- Add beneficiary for Joint NQ
INSERT INTO external_data.account_beneficiaries (
    account_id,
    person_id,
    share_percentage,
    beneficiary_type,
    relationship
) VALUES (
    'acc2-joint-nq-001',
    '3e649ecf-3277-4992-a62c-cc9cb751d1e3',  -- Patrick
    100.0,
    'primary',
    'son'
) ON CONFLICT (account_id, person_id) DO UPDATE SET
    share_percentage = EXCLUDED.share_percentage,
    beneficiary_type = EXCLUDED.beneficiary_type;

-- Insert Account 3: Ron's Traditional IRA (Growth)
INSERT INTO external_data.accounts (
    account_id,
    household_id,
    name,
    account_type,
    balance,
    is_qualified,
    custodian,
    owner_person_id,
    created_at,
    updated_at
) VALUES (
    'acc3-ron-trad-ira-001',
    'd2649ecf-3277-4992-a62c-cc9cb751d1e5',
    'Ron''s Schwab Growth Trad IRA',
    'Traditional IRA',
    133000.00,  -- Estimated from RMD
    true,
    'Schwab',
    '1e649ecf-3277-4992-a62c-cc9cb751d1e1',  -- Ron
    NOW(),
    NOW()
) ON CONFLICT (account_id) DO UPDATE SET
    name = EXCLUDED.name,
    balance = EXCLUDED.balance,
    updated_at = NOW();

-- Insert Account 4: Checking
INSERT INTO external_data.accounts (
    account_id,
    household_id,
    name,
    account_type,
    balance,
    is_qualified,
    custodian,
    owner_person_id,
    created_at,
    updated_at
) VALUES (
    'acc4-checking-001',
    'd2649ecf-3277-4992-a62c-cc9cb751d1e5',
    'Clear Lake Bank Checking (Joint)',
    'Checking',
    46167.00,
    false,
    'Clear Lake Bank',
    '1e649ecf-3277-4992-a62c-cc9cb751d1e1',  -- Ron (joint)
    NOW(),
    NOW()
) ON CONFLICT (account_id) DO UPDATE SET
    name = EXCLUDED.name,
    balance = EXCLUDED.balance,
    updated_at = NOW();

-- Insert Account 5: Savings
INSERT INTO external_data.accounts (
    account_id,
    household_id,
    name,
    account_type,
    balance,
    is_qualified,
    custodian,
    owner_person_id,
    created_at,
    updated_at
) VALUES (
    'acc5-savings-001',
    'd2649ecf-3277-4992-a62c-cc9cb751d1e5',
    'Clear Lake Bank Savings (Joint)',
    'Savings',
    5162.00,
    false,
    'Clear Lake Bank',
    '1e649ecf-3277-4992-a62c-cc9cb751d1e1',  -- Ron (joint)
    NOW(),
    NOW()
) ON CONFLICT (account_id) DO UPDATE SET
    name = EXCLUDED.name,
    balance = EXCLUDED.balance,
    updated_at = NOW();

-- Insert Meeting Information
INSERT INTO external_data.meetings (
    meeting_id,
    household_id,
    meeting_date,
    meeting_type,
    meeting_series,
    meeting_agenda,
    meeting_location,
    attendees,
    notes,
    redtail_activity_id,
    created_at,
    updated_at
) VALUES (
    '107218',
    'd2649ecf-3277-4992-a62c-cc9cb751d1e5',
    '2025-12-09',
    'Annual Review',
    'Focus Meeting 2',
    'Topic 1: Income Department Review (4.7 years), Topic 2: 2025 Tax Planning, Topic 3: Estate Planning & Beneficiary Review',
    'Evexia Wealth Office',
    '["Joel", "Jessica"]'::jsonb,
    'Client anniversary: 05/04/2020 (~5 years). Founder Pro Bono: Yes. Comfort spectrum: 4-5 years. Current status: Within target (4.7 years).',
    '107218',
    NOW(),
    NOW()
) ON CONFLICT (meeting_id) DO UPDATE SET
    meeting_date = EXCLUDED.meeting_date,
    meeting_type = EXCLUDED.meeting_type,
    meeting_series = EXCLUDED.meeting_series,
    meeting_agenda = EXCLUDED.meeting_agenda,
    attendees = EXCLUDED.attendees,
    notes = EXCLUDED.notes,
    updated_at = NOW();

-- Insert Compass Snapshot with full data
INSERT INTO external_data.compass_snapshots (
    report_id,
    household_id,
    meeting_id,
    snapshot_data,
    status,
    created_at,
    updated_at
) VALUES (
    '423b7952-f0d8-45ea-8514-e5c0e192cd68',
    'd2649ecf-3277-4992-a62c-cc9cb751d1e5',
    '107218',
    jsonb_build_object(
        'id', '423b7952-f0d8-45ea-8514-e5c0e192cd68',
        'status', 'draft',
        'household', jsonb_build_object(
            'id', 'd2649ecf-3277-4992-a62c-cc9cb751d1e5',
            'name', 'Ron & Linda Bodien',
            'clients', jsonb_build_array(
                jsonb_build_object(
                    'id', '1e649ecf-3277-4992-a62c-cc9cb751d1e1',
                    'firstName', 'Ron',
                    'lastName', 'Bodien',
                    'dateOfBirth', '1950-08-19',
                    'age', 75,
                    'email', null,
                    'employment', 'Retired'
                ),
                jsonb_build_object(
                    'id', '2e649ecf-3277-4992-a62c-cc9cb751d1e2',
                    'firstName', 'Linda',
                    'lastName', 'Bodien',
                    'dateOfBirth', '1952-03-21',
                    'age', 73,
                    'email', 'lindajbodien@gmail.com',
                    'employment', 'Retired'
                )
            ),
            'contactInfo', jsonb_build_object(
                'phone', '',
                'address', 'Tennessee',
                'clientSince', '2020-05-04'
            ),
            'emergencyContact', '',
            'estatePlan', jsonb_build_object(
                'powerOfAttorney', jsonb_build_object(
                    'hasFinancialPOA', true,
                    'financialPOAName', '',
                    'hasHealthcarePOA', true,
                    'healthcarePOAName', '',
                    'status', 'active'
                ),
                'trustedContacts', jsonb_build_array(
                    jsonb_build_object(
                        'personId', '3e649ecf-3277-4992-a62c-cc9cb751d1e3',
                        'name', 'Patrick Bodien',
                        'relationship', 'son',
                        'phone', ''
                    )
                ),
                'beneficiariesText', 'Patrick Bodien (son), Bodien Trust (contingent)',
                'estateDocsLocation', 'On file with Evexia',
                'lastReview', '2025-07-15',
                'doneThoughEvexia', true,
                'copyOnFile', true
            ),
            'professionalTeam', jsonb_build_object(
                'cpaName', '',
                'attorneyName', '',
                'insuranceAgent', ''
            ),
            'servicing', jsonb_build_object(
                'lastReviewDate', '2025-06-03',
                'nextReviewDate', null
            ),
            'tags', jsonb_build_array(),
            'category', 'Active Client',
            'taxAndAccountingNotes', 'Evexia Accounting Client. Permission to share tax info given 11/12/2024.',
            'accounts', jsonb_build_array(
                jsonb_build_object(
                    'id', 'acc1-linda-trad-ira-001',
                    'name', 'Linda''s Evexia Income Alpha Trad IRA',
                    'accountType', 'Traditional IRA',
                    'balance', 196434.00,
                    'isQualified', true,
                    'custodian', 'Schwab',
                    'owner', 'Linda Bodien',
                    'beneficiariesText', 'Patrick Bodien (son), Bodien Trust (contingent)',
                    'distributions', jsonb_build_object(
                        'monthlyGross', 3176.47,
                        'federalWithholding', 15,
                        'monthlyNet', 2700.00,
                        'purpose', 'Supplemental income + RMD'
                    ),
                    'rmd', jsonb_build_object(
                        'year', 2025,
                        'required', 28134.60,
                        'satisfied', true,
                        'ytdDistributions', 29464.21,
                        'method', 'Monthly distributions'
                    )
                ),
                jsonb_build_object(
                    'id', 'acc2-joint-nq-001',
                    'name', 'Joint Evexia Income Alpha NQ',
                    'accountType', 'Brokerage',
                    'balance', 361089.00,
                    'isQualified', false,
                    'custodian', 'Schwab',
                    'owner', 'Ron & Linda Bodien (Joint)',
                    'beneficiariesText', 'Patrick Bodien (son), Bodien Trust (contingent) - Update pending',
                    'distributions', jsonb_build_object(
                        'travel', 1500.00,
                        'mortgage', 4987.06,
                        'total', 6487.06
                    ),
                    'notes', 'Added $350k from Iowa home sale (Feb 2025)'
                ),
                jsonb_build_object(
                    'id', 'acc3-ron-trad-ira-001',
                    'name', 'Ron''s Schwab Growth Trad IRA',
                    'accountType', 'Traditional IRA',
                    'balance', 133000.00,
                    'isQualified', true,
                    'custodian', 'Schwab',
                    'owner', 'Ron Bodien',
                    'rmd', jsonb_build_object(
                        'year', 2025,
                        'required', 5435.42,
                        'satisfied', true,
                        'distribution', jsonb_build_object(
                            'date', '2025-08-01',
                            'gross', 7647.06,
                            'net', 6500.00,
                            'withholding', 15,
                            'purpose', 'Water filtration system + RMD'
                        )
                    )
                ),
                jsonb_build_object(
                    'id', 'acc4-checking-001',
                    'name', 'Clear Lake Bank Checking (Joint)',
                    'accountType', 'Checking',
                    'balance', 46167.00,
                    'isQualified', false,
                    'owner', 'Joint'
                ),
                jsonb_build_object(
                    'id', 'acc5-savings-001',
                    'name', 'Clear Lake Bank Savings (Joint)',
                    'accountType', 'Savings',
                    'balance', 5162.00,
                    'isQualified', false,
                    'owner', 'Joint',
                    'purpose', 'Travel fund'
                )
            ),
            'netWorth', jsonb_build_object(
                'amount', 608852.00,
                'asOfDate', '2025-12-09'
            ),
            'compliance', jsonb_build_object(
                'age62Plus', true,
                'hasTrustedContact', false,
                'hasFinancialPOA', true,
                'poaActive', true,
                'poaOnFileEvexia', true,
                'poaOnFileCustodian', false,
                'comfortSpectrumOnFile', true,
                'inAlignment', true,
                'evexiaAccountingClient', true,
                'permissionToShareTaxInfo', true,
                'permissionDate', '2024-11-12',
                'taxSensitiveClient', false
            )
        ),
        'meeting', jsonb_build_object(
            'id', '107218',
            'date', '2025-12-09',
            'type', 'Annual Review',
            'series', 'Focus Meeting 2',
            'lastMeeting', '2025-06-03',
            'attendees', jsonb_build_array('Joel', 'Jessica'),
            'preparedBy', jsonb_build_array('Joel', 'April'),
            'agenda', jsonb_build_array(
                'Topic 1: Income Department Review (4.7 years)',
                'Topic 2: 2025 Tax Planning',
                'Topic 3: Estate Planning & Beneficiary Review'
            ),
            'milestones', jsonb_build_object(
                'clientAnniversary', '2020-05-04',
                'yearsAsClient', 5,
                'founderProBono', true,
                'comfortSpectrum', '4-5 years',
                'currentStatus', 'Within target (4.7 years)'
            )
        ),
        'calculations', jsonb_build_object(
            'incomeYears', jsonb_build_object(
                'totalIncomeAccounts', 557523.00,
                'monthlyDistributions', 9663.53,
                'annualWithdrawals', 115962.36,
                'incomeYears', 4.7,
                'targetRange', '4-5 years',
                'status', 'Within target',
                'breakdown', jsonb_build_object(
                    'lindaTradIRA', 196434.00,
                    'jointNQ', 361089.00
                )
            ),
            'rmd', jsonb_build_object(
                'linda', jsonb_build_object(
                    'age', 73,
                    'factor', 26.5,
                    'required', 28134.60,
                    'satisfied', true,
                    'ytd', 29464.21
                ),
                'ron', jsonb_build_object(
                    'age', 75,
                    'factor', 24.6,
                    'required', 5435.42,
                    'satisfied', true,
                    'amount', 7647.06
                )
            ),
            'recommendedSweep', jsonb_build_object(
                'amount', 33000.00,
                'from', 'Linda''s Growth Trad IRA',
                'to', 'Linda''s Income Alpha Trad IRA',
                'purpose', 'Increase to 5.0 year target',
                'newBalance', 590523.00,
                'newIncomeYears', 5.0
            ),
            'taxPlanning', jsonb_build_object(
                'federalBracket', '12%',
                'stateTax', 0,
                'currentWithholding', '15% federal on IRA distributions',
                'projectedUnderpayment', '4000-5000',
                'recommendation', 'Increase withholding to 22%'
            )
        )
    ),
    'draft',
    NOW(),
    NOW()
) ON CONFLICT (report_id) DO UPDATE SET
    snapshot_data = EXCLUDED.snapshot_data,
    updated_at = NOW();

-- Verify the insert
SELECT
    r.report_id,
    h.name as household_name,
    m.meeting_date,
    m.meeting_type,
    COUNT(a.account_id) as account_count
FROM external_data.compass_snapshots r
LEFT JOIN external_data.households h ON r.household_id = h.household_id
LEFT JOIN external_data.meetings m ON r.meeting_id = m.meeting_id
LEFT JOIN external_data.accounts a ON a.household_id = h.household_id
WHERE r.report_id = '423b7952-f0d8-45ea-8514-e5c0e192cd68'
GROUP BY r.report_id, h.name, m.meeting_date, m.meeting_type;
