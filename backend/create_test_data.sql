-- Create test data for activity 108722 (Paula Bakovka)
-- This allows testing the complete compass creation flow

-- Generate UUIDs for household, person, and meeting
\set household_id 'a1b2c3d4-e5f6-7890-abcd-ef1234567890'
\set person_id 'b2c3d4e5-f678-90ab-cdef-123456789abc'
\set meeting_id 'c3d4e5f6-7890-abcd-ef12-34567890abcd'

-- 1. Insert household for Paula Bakovka
INSERT INTO external_data.households (
    household_id, redtail_household_id, name,
    primary_email, primary_phone,
    address_street, address_city, address_state, address_zip,
    created_at, updated_at
)
VALUES (
    :'household_id',
    '17452',  -- Paula Bakovka's Redtail contact ID
    'Paula Bakovka',
    'paula.bakovka@example.com',
    '(555) 123-4567',
    '123 Main Street',
    'Springfield',
    'IL',
    '62701',
    NOW(),
    NOW()
)
ON CONFLICT (household_id) DO NOTHING;

-- 2. Insert person for Paula Bakovka
INSERT INTO external_data.persons (
    person_id, redtail_id, first_name, last_name, dob,
    email, phone,
    created_at, updated_at
)
VALUES (
    :'person_id',
    '17452',
    'Paula',
    'Bakovka',
    '1970-01-01',
    'paula.bakovka@example.com',
    '(555) 123-4567',
    NOW(),
    NOW()
)
ON CONFLICT (person_id) DO NOTHING;

-- 3. Link person to household
INSERT INTO external_data.household_members (
    household_id, person_id, client_index
)
VALUES (
    :'household_id',
    :'person_id',
    1
)
ON CONFLICT (household_id, person_id) DO NOTHING;

-- 4. Insert meeting for activity 108722
INSERT INTO external_data.meetings (
    meeting_id, household_id, meeting_date, meeting_type, external_event_id, team_notes,
    created_at, updated_at
)
VALUES (
    :'meeting_id',  -- Use generated UUID
    :'household_id',
    '2026-03-04',  -- From Redtail: 2026-03-03T23:00:00.000Z
    'Annual Review',
    '108722',  -- Store Redtail activity ID here
    'Test meeting created for compass testing - Annual Review with Jessica',
    NOW(),
    NOW()
)
ON CONFLICT (meeting_id) DO NOTHING;

-- Verify data was inserted
SELECT 'Households:' as table_name, COUNT(*) as count FROM external_data.households
UNION ALL
SELECT 'Persons:', COUNT(*) FROM external_data.persons
UNION ALL
SELECT 'Household Members:', COUNT(*) FROM external_data.household_members
UNION ALL
SELECT 'Meetings:', COUNT(*) FROM external_data.meetings;

-- Show the created data
SELECT
    'Meeting' as type,
    meeting_id::text as id,
    meeting_type as name,
    'Activity: ' || external_event_id || ', Date: ' || meeting_date::text as info
FROM external_data.meetings
WHERE meeting_id = :'meeting_id'
UNION ALL
SELECT
    'Household',
    household_id::text,
    name,
    COALESCE(primary_email, 'no email') || ', ' || COALESCE(primary_phone, 'no phone')
FROM external_data.households
WHERE household_id = :'household_id';
