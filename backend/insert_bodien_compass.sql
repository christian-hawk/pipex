-- Insert Bodien Family Compass Data
-- This creates a complete compass with all test data pre-populated

BEGIN;

-- Clean up any existing data for this household
DELETE FROM compass.snapshots WHERE report_id = '423b7952-f0d8-45ea-8514-e5c0e192cd68';
DELETE FROM compass.snapshots WHERE meeting_id IN (
    SELECT meeting_id FROM external_data.meetings WHERE household_id = 'd2649ecf-3277-4992-a62c-cc9cb751d1e5'
);

DELETE FROM external_data.meeting_participants WHERE meeting_id IN (
    SELECT meeting_id FROM external_data.meetings WHERE household_id = 'd2649ecf-3277-4992-a62c-cc9cb751d1e5'
);

DELETE FROM external_data.account_beneficiaries WHERE account_id IN (
    SELECT account_id FROM external_data.accounts WHERE household_id = 'd2649ecf-3277-4992-a62c-cc9cb751d1e5'
);

DELETE FROM external_data.accounts WHERE household_id = 'd2649ecf-3277-4992-a62c-cc9cb751d1e5';
DELETE FROM external_data.household_members WHERE household_id = 'd2649ecf-3277-4992-a62c-cc9cb751d1e5';
DELETE FROM external_data.meetings WHERE household_id = 'd2649ecf-3277-4992-a62c-cc9cb751d1e5';
DELETE FROM external_data.households WHERE household_id = 'd2649ecf-3277-4992-a62c-cc9cb751d1e5';
DELETE FROM external_data.persons WHERE person_id IN ('1e649ecf-3277-4992-a62c-cc9cb751d1e1', '2e649ecf-3277-4992-a62c-cc9cb751d1e2', '3e649ecf-3277-4992-a62c-cc9cb751d1e3');

-- Insert household (using NULL for redtail_household_id to avoid conflicts)
INSERT INTO external_data.households (household_id, name, client_since, referral_source, redtail_household_id)
VALUES ('d2649ecf-3277-4992-a62c-cc9cb751d1e5', 'Ron & Linda Bodien', '2020-05-04', 'Existing Client', NULL)
ON CONFLICT (household_id) DO UPDATE SET
    name = EXCLUDED.name,
    client_since = EXCLUDED.client_since,
    referral_source = EXCLUDED.referral_source;

-- Insert persons
INSERT INTO external_data.persons (person_id, first_name, last_name, dob, email) VALUES
('1e649ecf-3277-4992-a62c-cc9cb751d1e1', 'Ron', 'Bodien', '1950-08-19', NULL),
('2e649ecf-3277-4992-a62c-cc9cb751d1e2', 'Linda', 'Bodien', '1952-03-21', 'lindajbodien@gmail.com'),
('3e649ecf-3277-4992-a62c-cc9cb751d1e3', 'Patrick', 'Bodien', NULL, NULL);

-- Link persons to household
INSERT INTO external_data.household_members (household_id, person_id, client_index) VALUES
('d2649ecf-3277-4992-a62c-cc9cb751d1e5', '1e649ecf-3277-4992-a62c-cc9cb751d1e1', 0),
('d2649ecf-3277-4992-a62c-cc9cb751d1e5', '2e649ecf-3277-4992-a62c-cc9cb751d1e2', 1);

-- Insert accounts (using proper UUIDs)
INSERT INTO external_data.accounts (account_id, household_id, name, account_type, balance, is_qualified, owner_id) VALUES
('a1111111-3277-4992-a62c-cc9cb751d1e1', 'd2649ecf-3277-4992-a62c-cc9cb751d1e5', 'Linda''s Evexia Income Alpha Trad IRA', 'Traditional IRA', 196434.00, true, '2e649ecf-3277-4992-a62c-cc9cb751d1e2'),
('a2222222-3277-4992-a62c-cc9cb751d1e2', 'd2649ecf-3277-4992-a62c-cc9cb751d1e5', 'Joint Evexia Income Alpha NQ', 'Brokerage', 361089.00, false, '1e649ecf-3277-4992-a62c-cc9cb751d1e1'),
('a3333333-3277-4992-a62c-cc9cb751d1e3', 'd2649ecf-3277-4992-a62c-cc9cb751d1e5', 'Ron''s Schwab Growth Trad IRA', 'Traditional IRA', 133000.00, true, '1e649ecf-3277-4992-a62c-cc9cb751d1e1'),
('a4444444-3277-4992-a62c-cc9cb751d1e4', 'd2649ecf-3277-4992-a62c-cc9cb751d1e5', 'Clear Lake Bank Checking (Joint)', 'Checking', 46167.00, false, '1e649ecf-3277-4992-a62c-cc9cb751d1e1'),
('a5555555-3277-4992-a62c-cc9cb751d1e5', 'd2649ecf-3277-4992-a62c-cc9cb751d1e5', 'Clear Lake Bank Savings (Joint)', 'Savings', 5162.00, false, '1e649ecf-3277-4992-a62c-cc9cb751d1e1');

-- Add beneficiaries
INSERT INTO external_data.account_beneficiaries (account_id, person_id, share_pct) VALUES
('a1111111-3277-4992-a62c-cc9cb751d1e1', '3e649ecf-3277-4992-a62c-cc9cb751d1e3', 100.00),
('a2222222-3277-4992-a62c-cc9cb751d1e2', '3e649ecf-3277-4992-a62c-cc9cb751d1e3', 100.00);

-- Insert meeting
INSERT INTO external_data.meetings (meeting_id, household_id, meeting_date, meeting_type)
VALUES ('f7218ecf-3277-4992-a62c-cc9cb751d107', 'd2649ecf-3277-4992-a62c-cc9cb751d1e5', '2025-12-09', 'Annual Review');

-- Insert compass snapshot with complete Bodien data
INSERT INTO compass.snapshots (
    report_id,
    meeting_id,
    trigger_type,
    status,
    payload
) VALUES (
    '423b7952-f0d8-45ea-8514-e5c0e192cd68',
    'f7218ecf-3277-4992-a62c-cc9cb751d107',
    'manual',
    'draft',
    $${"id":"423b7952-f0d8-45ea-8514-e5c0e192cd68","status":"draft","household":{"id":"d2649ecf-3277-4992-a62c-cc9cb751d1e5","name":"Ron & Linda Bodien","clients":[{"id":"1e649ecf-3277-4992-a62c-cc9cb751d1e1","firstName":"Ron","lastName":"Bodien","dateOfBirth":"1950-08-19","age":75,"email":null,"employment":"Retired"},{"id":"2e649ecf-3277-4992-a62c-cc9cb751d1e2","firstName":"Linda","lastName":"Bodien","dateOfBirth":"1952-03-21","age":73,"email":"lindajbodien@gmail.com","employment":"Retired"}],"contactInfo":{"phone":"7153168170","address":"4008 Nebraska Ave, Nashville, TN 37209","clientSince":"2020-05-04"},"emergencyContact":"","estatePlan":{"powerOfAttorney":{"hasFinancialPOA":true,"financialPOAName":"","hasHealthcarePOA":true,"healthcarePOAName":"","status":"active"},"trustedContacts":[{"personId":"3e649ecf-3277-4992-a62c-cc9cb751d1e3","name":"Patrick Bodien","relationship":"son","phone":""}],"beneficiariesText":"Patrick Bodien (son), Bodien Trust (contingent)","estateDocsLocation":"On file with Evexia","lastReview":"2025-07-15","doneThoughEvexia":true,"copyOnFile":true},"professionalTeam":{"cpaName":"","attorneyName":"","insuranceAgent":""},"servicing":{"lastReviewDate":"2025-06-03","nextReviewDate":null},"tags":[],"category":"Active Client","taxAndAccountingNotes":"Evexia Accounting Client. Permission to share tax info given 11/12/2024.","accounts":[{"id":"acc1-linda-trad-ira-001","name":"Linda's Evexia Income Alpha Trad IRA","accountType":"Traditional IRA","balance":196434.00,"isQualified":true,"custodian":"Schwab","owner":"Linda Bodien","beneficiariesText":"Patrick Bodien (son), Bodien Trust (contingent)","distributions":{"monthlyGross":3176.47,"federalWithholding":15,"monthlyNet":2700.00,"purpose":"Supplemental income + RMD"},"rmd":{"year":2025,"required":28134.60,"satisfied":true,"ytdDistributions":29464.21,"method":"Monthly distributions"}},{"id":"acc2-joint-nq-001","name":"Joint Evexia Income Alpha NQ","accountType":"Brokerage","balance":361089.00,"isQualified":false,"custodian":"Schwab","owner":"Ron & Linda Bodien (Joint)","beneficiariesText":"Patrick Bodien (son), Bodien Trust (contingent)","distributions":{"travel":1500.00,"mortgage":4987.06,"total":6487.06},"notes":"Added $350k from Iowa home sale (Feb 2025)"},{"id":"acc3-ron-trad-ira-001","name":"Ron's Schwab Growth Trad IRA","accountType":"Traditional IRA","balance":133000.00,"isQualified":true,"custodian":"Schwab","owner":"Ron Bodien","rmd":{"year":2025,"required":5435.42,"satisfied":true,"distribution":{"date":"2025-08-01","gross":7647.06,"net":6500.00,"withholding":15,"purpose":"Water filtration system + RMD"}}},{"id":"acc4-checking-001","name":"Clear Lake Bank Checking (Joint)","accountType":"Checking","balance":46167.00,"isQualified":false,"owner":"Joint"},{"id":"acc5-savings-001","name":"Clear Lake Bank Savings (Joint)","accountType":"Savings","balance":5162.00,"isQualified":false,"owner":"Joint","purpose":"Travel fund"}],"netWorth":{"amount":608852.00,"asOfDate":"2025-12-09"},"compliance":{"age62Plus":true,"hasTrustedContact":false,"hasFinancialPOA":true,"poaActive":true,"poaOnFileEvexia":true,"poaOnFileCustodian":false,"comfortSpectrumOnFile":true,"inAlignment":true,"evexiaAccountingClient":true,"permissionToShareTaxInfo":true,"permissionDate":"2024-11-12","taxSensitiveClient":false}},"meeting":{"id":"f7218ecf-3277-4992-a62c-cc9cb751d107","date":"2025-12-09","type":"Annual Review","series":"Focus Meeting 2","lastMeeting":"2025-06-03","attendees":["Joel","Jessica"],"preparedBy":["Joel","April"],"agenda":["Topic 1: Income Department Review (4.7 years)","Topic 2: 2025 Tax Planning","Topic 3: Estate Planning & Beneficiary Review"],"milestones":{"clientAnniversary":"2020-05-04","yearsAsClient":5,"founderProBono":true,"comfortSpectrum":"4-5 years","currentStatus":"Within target (4.7 years)"}},"calculations":{"incomeYears":{"totalIncomeAccounts":557523.00,"monthlyDistributions":9663.53,"annualWithdrawals":115962.36,"incomeYears":4.7,"targetRange":"4-5 years","status":"Within target","breakdown":{"lindaTradIRA":196434.00,"jointNQ":361089.00}},"rmd":{"linda":{"age":73,"factor":26.5,"required":28134.60,"satisfied":true,"ytd":29464.21},"ron":{"age":75,"factor":24.6,"required":5435.42,"satisfied":true,"amount":7647.06}},"recommendedSweep":{"amount":33000.00,"from":"Linda's Growth Trad IRA","to":"Linda's Income Alpha Trad IRA","purpose":"Increase to 5.0 year target","newBalance":590523.00,"newIncomeYears":5.0},"taxPlanning":{"federalBracket":"12%","stateTax":0,"currentWithholding":"15% federal on IRA distributions","projectedUnderpayment":"4000-5000","recommendation":"Increase withholding to 22%"}}}$$::jsonb
);

COMMIT;

-- Verify
SELECT
    r.report_id,
    h.name as household_name,
    m.meeting_date,
    r.status,
    COUNT(DISTINCT a.account_id) as account_count,
    SUM(a.balance) as total_balance
FROM compass.snapshots r
JOIN external_data.meetings m ON r.meeting_id = m.meeting_id
JOIN external_data.households h ON m.household_id = h.household_id
LEFT JOIN external_data.accounts a ON h.household_id = a.household_id
WHERE r.report_id = '423b7952-f0d8-45ea-8514-e5c0e192cd68'
GROUP BY r.report_id, h.name, m.meeting_date, r.status;

COMMIT;
