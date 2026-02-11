-- Add test accounts and beneficiaries to verify enhanced account extraction

\set household_id 'a1b2c3d4-e5f6-7890-abcd-ef1234567890'
\set person_id 'b2c3d4e5-f678-90ab-cdef-123456789abc'
\set account1_id 'd4e5f678-90ab-cdef-1234-567890abcdef'
\set account2_id 'e5f67890-abcd-ef12-3456-7890abcdef12'

-- 1. Insert IRA account (qualified)
INSERT INTO external_data.accounts (
    account_id, external_account_id, household_id, owner_id,
    name, balance, account_type, is_qualified,
    cumulative_distributions, beneficiaries_text,
    created_at, updated_at
)
VALUES (
    :'account1_id',
    'ORION-12345',
    :'household_id',
    :'person_id',
    'Traditional IRA',
    350000.00,
    'IRA',
    true,
    25000.00,
    'Primary: Paula Bakovka (100%)',
    NOW(),
    NOW()
)
ON CONFLICT (account_id) DO NOTHING;

-- 2. Insert Brokerage account (non-qualified)
INSERT INTO external_data.accounts (
    account_id, external_account_id, household_id, owner_id,
    name, balance, account_type, is_qualified,
    cumulative_distributions, beneficiaries_text,
    created_at, updated_at
)
VALUES (
    :'account2_id',
    'ORION-67890',
    :'household_id',
    :'person_id',
    'Joint Brokerage Account',
    500000.00,
    'Brokerage',
    false,
    0.00,
    'Primary: Paula Bakovka (100%)',
    NOW(),
    NOW()
)
ON CONFLICT (account_id) DO NOTHING;

-- 3. Add beneficiary link for account1 (IRA)
INSERT INTO external_data.account_beneficiaries (
    account_id, person_id, share_pct
)
VALUES (
    :'account1_id',
    :'person_id',
    100.00
)
ON CONFLICT (account_id, person_id) DO NOTHING;

-- 4. Add beneficiary link for account2 (Brokerage)
INSERT INTO external_data.account_beneficiaries (
    account_id, person_id, share_pct
)
VALUES (
    :'account2_id',
    :'person_id',
    100.00
)
ON CONFLICT (account_id, person_id) DO NOTHING;

-- Verify accounts were created
SELECT
    'Account Created' as status,
    name,
    account_type,
    is_qualified,
    balance::text,
    beneficiaries_text
FROM external_data.accounts
WHERE household_id = :'household_id'
ORDER BY created_at DESC;

-- Verify beneficiaries were linked
SELECT
    'Beneficiary Link' as status,
    a.name as account_name,
    p.first_name || ' ' || p.last_name as beneficiary_name,
    ab.share_pct::text || '%' as share
FROM external_data.account_beneficiaries ab
JOIN external_data.accounts a ON ab.account_id = a.account_id
JOIN external_data.persons p ON ab.person_id = p.person_id
WHERE a.household_id = :'household_id';
