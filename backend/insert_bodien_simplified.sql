-- Bodien Family Test Data - Simplified for existing schema
-- Use this data with compass ID: 581afa48-51c5-4770-8d8f-c80e656e16e4

BEGIN;

-- Create/Update household
INSERT INTO external_data.households (
    household_id,
    name,
    client_since,
    referral_source,
    redtail_household_id,
    address_street,
    address_city,
    address_state,
    address_zip,
    primary_email,
    primary_phone,
    net_worth,
    created_at,
    updated_at
) VALUES (
    'd2649ecf-3277-4992-a62c-cc9cb751d1e5',
    'Ron & Linda Bodien',
    '2020-05-04',
    'Existing Client',
    '18415',
    '4008 Nebraska Ave',
    'Nashville',
    'TN',
    '37209',
    'lindajbodien@gmail.com',
    '7153168170',
    608852.00,
    NOW(),
    NOW()
) ON CONFLICT (household_id) DO UPDATE SET
    name = EXCLUDED.name,
    client_since = EXCLUDED.client_since,
    referral_source = EXCLUDED.referral_source,
    address_street = EXCLUDED.address_street,
    address_city = EXCLUDED.address_city,
    address_state = EXCLUDED.address_state,
    address_zip = EXCLUDED.address_zip,
    primary_email = EXCLUDED.primary_email,
    primary_phone = EXCLUDED.primary_phone,
    net_worth = EXCLUDED.net_worth,
    updated_at = NOW();

-- Insert Ron Bodien (Primary)
INSERT INTO external_data.persons (
    person_id,
    first_name,
    last_name,
    dob,
    email,
    phone,
    redtail_id,
    created_at,
    updated_at
) VALUES (
    '1e649ecf-3277-4992-a62c-cc9cb751d1e1',
    'Ron',
    'Bodien',
    '1950-08-19',
    NULL,
    NULL,
    '18415-1',
    NOW(),
    NOW()
) ON CONFLICT (person_id) DO UPDATE SET
    first_name = EXCLUDED.first_name,
    last_name = EXCLUDED.last_name,
    dob = EXCLUDED.dob,
    updated_at = NOW();

-- Insert Linda Bodien (Spouse)
INSERT INTO external_data.persons (
    person_id,
    first_name,
    last_name,
    dob,
    email,
    phone,
    redtail_id,
    created_at,
    updated_at
) VALUES (
    '2e649ecf-3277-4992-a62c-cc9cb751d1e2',
    'Linda',
    'Bodien',
    '1952-03-21',
    'lindajbodien@gmail.com',
    NULL,
    '18415-2',
    NOW(),
    NOW()
) ON CONFLICT (person_id) DO UPDATE SET
    first_name = EXCLUDED.first_name,
    last_name = EXCLUDED.last_name,
    dob = EXCLUDED.dob,
    email = EXCLUDED.email,
    updated_at = NOW();

-- Insert Patrick Bodien (Son/Beneficiary)
INSERT INTO external_data.persons (
    person_id,
    first_name,
    last_name,
    created_at,
    updated_at
) VALUES (
    '3e649ecf-3277-4992-a62c-cc9cb751d1e3',
    'Patrick',
    'Bodien',
    NOW(),
    NOW()
) ON CONFLICT (person_id) DO UPDATE SET
    first_name = EXCLUDED.first_name,
    last_name = EXCLUDED.last_name,
    updated_at = NOW();

-- Link persons to household
INSERT INTO external_data.household_members (
    household_id,
    person_id,
    client_index
) VALUES
    ('d2649ecf-3277-4992-a62c-cc9cb751d1e5', '1e649ecf-3277-4992-a62c-cc9cb751d1e1', 0),
    ('d2649ecf-3277-4992-a62c-cc9cb751d1e5', '2e649ecf-3277-4992-a62c-cc9cb751d1e2', 1)
ON CONFLICT (household_id, person_id) DO UPDATE SET client_index = EXCLUDED.client_index;

-- Insert Account 1: Linda's Traditional IRA
INSERT INTO external_data.accounts (
    account_id,
    household_id,
    name,
    account_type,
    balance,
    is_qualified,
    owner_id,
    created_at,
    updated_at
) VALUES (
    'acc1-linda-trad-ira-001',
    'd2649ecf-3277-4992-a62c-cc9cb751d1e5',
    'Linda''s Evexia Income Alpha Trad IRA',
    'Traditional IRA',
    196434.00,
    true,
    '2e649ecf-3277-4992-a62c-cc9cb751d1e2',
    NOW(),
    NOW()
) ON CONFLICT (account_id) DO UPDATE SET
    name = EXCLUDED.name,
    balance = EXCLUDED.balance,
    updated_at = NOW();

-- Add beneficiary for Linda's IRA
INSERT INTO external_data.account_beneficiaries (
    account_id,
    person_id,
    beneficiary_type
) VALUES (
    'acc1-linda-trad-ira-001',
    '3e649ecf-3277-4992-a62c-cc9cb751d1e3',
    'primary'
) ON CONFLICT (account_id, person_id) DO UPDATE SET
    beneficiary_type = EXCLUDED.beneficiary_type;

-- Insert Account 2: Joint Non-Qualified
INSERT INTO external_data.accounts (
    account_id,
    household_id,
    name,
    account_type,
    balance,
    is_qualified,
    owner_id,
    created_at,
    updated_at
) VALUES (
    'acc2-joint-nq-001',
    'd2649ecf-3277-4992-a62c-cc9cb751d1e5',
    'Joint Evexia Income Alpha NQ',
    'Brokerage',
    361089.00,
    false,
    '1e649ecf-3277-4992-a62c-cc9cb751d1e1',
    NOW(),
    NOW()
) ON CONFLICT (account_id) DO UPDATE SET
    name = EXCLUDED.name,
    balance = EXCLUDED.balance,
    updated_at = NOW();

-- Add beneficiary for Joint NQ
INSERT INTO external_data.account_beneficiaries (
    account_id,
    person_id,
    beneficiary_type
) VALUES (
    'acc2-joint-nq-001',
    '3e649ecf-3277-4992-a62c-cc9cb751d1e3',
    'primary'
) ON CONFLICT (account_id, person_id) DO UPDATE SET
    beneficiary_type = EXCLUDED.beneficiary_type;

-- Insert Account 3: Ron's Traditional IRA
INSERT INTO external_data.accounts (
    account_id,
    household_id,
    name,
    account_type,
    balance,
    is_qualified,
    owner_id,
    created_at,
    updated_at
) VALUES (
    'acc3-ron-trad-ira-001',
    'd2649ecf-3277-4992-a62c-cc9cb751d1e5',
    'Ron''s Schwab Growth Trad IRA',
    'Traditional IRA',
    133000.00,
    true,
    '1e649ecf-3277-4992-a62c-cc9cb751d1e1',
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
    owner_id,
    created_at,
    updated_at
) VALUES (
    'acc4-checking-001',
    'd2649ecf-3277-4992-a62c-cc9cb751d1e5',
    'Clear Lake Bank Checking (Joint)',
    'Checking',
    46167.00,
    false,
    '1e649ecf-3277-4992-a62c-cc9cb751d1e1',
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
    owner_id,
    created_at,
    updated_at
) VALUES (
    'acc5-savings-001',
    'd2649ecf-3277-4992-a62c-cc9cb751d1e5',
    'Clear Lake Bank Savings (Joint)',
    'Savings',
    5162.00,
    false,
    '1e649ecf-3277-4992-a62c-cc9cb751d1e1',
    NOW(),
    NOW()
) ON CONFLICT (account_id) DO UPDATE SET
    name = EXCLUDED.name,
    balance = EXCLUDED.balance,
    updated_at = NOW();

-- Insert Meeting
INSERT INTO external_data.meetings (
    meeting_id,
    household_id,
    meeting_date,
    meeting_type,
    created_at,
    updated_at
) VALUES (
    '107218',
    'd2649ecf-3277-4992-a62c-cc9cb751d1e5',
    '2025-12-09',
    'Annual Review',
    NOW(),
    NOW()
) ON CONFLICT (meeting_id) DO UPDATE SET
    meeting_date = EXCLUDED.meeting_date,
    meeting_type = EXCLUDED.meeting_type,
    updated_at = NOW();

COMMIT;

-- Verify the data
SELECT
    h.household_id,
    h.name,
    h.client_since,
    COUNT(DISTINCT p.person_id) as person_count,
    COUNT(DISTINCT a.account_id) as account_count,
    SUM(a.balance) as total_balance
FROM external_data.households h
LEFT JOIN external_data.household_members hm ON h.household_id = hm.household_id
LEFT JOIN external_data.persons p ON hm.person_id = p.person_id
LEFT JOIN external_data.accounts a ON h.household_id = a.household_id
WHERE h.household_id = 'd2649ecf-3277-4992-a62c-cc9cb751d1e5'
GROUP BY h.household_id, h.name, h.client_since;

-- Show persons
SELECT person_id, first_name, last_name, dob, email
FROM external_data.persons
WHERE person_id IN (
    '1e649ecf-3277-4992-a62c-cc9cb751d1e1',
    '2e649ecf-3277-4992-a62c-cc9cb751d1e2',
    '3e649ecf-3277-4992-a62c-cc9cb751d1e3'
);

-- Show accounts
SELECT account_id, name, account_type, balance, is_qualified
FROM external_data.accounts
WHERE household_id = 'd2649ecf-3277-4992-a62c-cc9cb751d1e5'
ORDER BY balance DESC;
