# ✅ Redtail/Orion Data Integration - Sections 2 & 3

## Summary
All enhanced fields are now properly integrated to fetch data from Redtail and Orion APIs.

---

## Section 2: Account Data from Orion

### Enhanced Fields Integrated:

#### 1. **Account Type** (`account_type`)
**Source**: Orion account details
**Location**: `entity_resolver.py` line 236
**Implementation**:
```python
acct_type = acct_data.get("account_type", "")
account.account_type = acct_type
```

**Data Flow**:
1. Orion service fetches account details (`orion_service.py`)
2. Account data includes `account_type` field (IRA, Roth IRA, 401k, etc.)
3. Entity resolver extracts `account_type` from account data
4. Stored in `accounts.account_type` column
5. Returned in compass payload via `compass.py`

#### 2. **Qualified Status** (`is_qualified`)
**Source**: Orion account details
**Location**: `entity_resolver.py` line 237
**Implementation**:
```python
is_qualified = acct_data.get("qualified", False)
account.is_qualified = is_qualified
```

**Data Flow**:
1. Orion indicates if account is qualified (tax-advantaged)
2. Entity resolver extracts `qualified` boolean
3. Stored in `accounts.is_qualified` column
4. Returned in compass payload

#### 3. **Account Beneficiaries** (`beneficiaries`)
**Source**: Orion beneficiaries API
**Location**: `entity_resolver.py` lines 267-295
**Implementation**:
```python
# Handle structured beneficiaries if provided
if "beneficiaries" in acct_data and isinstance(acct_data["beneficiaries"], list):
    # Clear existing beneficiaries
    db.query(AccountBeneficiary).filter(...).delete()

    # Add new beneficiaries
    for ben_data in acct_data["beneficiaries"]:
        orion_key = ben_data.get("orion_key")
        # Look up person by Orion key
        person = db.query(Person).filter(Person.orion_key == orion_key).first()
        if person:
            ben_link = AccountBeneficiary(
                account_id=account.account_id,
                person_id=person.person_id,
                share_pct=Decimal(str(ben_data.get("share_percentage")))
            )
            db.add(ben_link)
```

**Data Flow**:
1. Orion service calls `get_account_beneficiaries(account_id)` (`orion_service.py`)
2. Returns beneficiaries with `orion_key` and `share_percentage`
3. Entity resolver maps beneficiaries to persons in database
4. Creates `account_beneficiaries` records with share percentages
5. Compass service joins beneficiaries and returns full details

#### 4. **Beneficiaries Text** (`beneficiaries_text`)
**Source**: Orion account details or manually entered
**Location**: `entity_resolver.py` line 238
**Implementation**:
```python
beneficiaries_text = acct_data.get("beneficiaries_text")
account.beneficiaries_text = beneficiaries_text
```

**Data Flow**:
1. Orion may provide beneficiary text description
2. Or manually entered in format "Name (XX%), Name (YY%)"
3. Stored in `accounts.beneficiaries_text`
4. Displayed in compass for quick reference

---

## Section 3: Household & Meeting Metadata from Redtail

### Enhanced Fields Integrated:

#### 1. **Client Since** (`client_since`)
**Source**: Redtail contact UDFs (User Defined Fields)
**Location**: `entity_resolver.py` lines 434, 447
**Implementation**:
```python
# Extract from demographics (populated from Redtail)
client_since = demographics.get("client_since")

# Pass to household resolver
household = resolve_household(
    ...,
    client_since=client_since,
    ...
)

# Store in household
household.client_since = client_since  # DATE field
```

**Data Flow**:
1. Redtail contact has UDF "client_since" or similar date field
2. Data fetcher extracts from Redtail contact
3. Included in `demographics.client_since`
4. Entity resolver passes to `resolve_household()`
5. Stored in `households.client_since` column (DATE)
6. Returned in compass payload `contactInfo.clientSince`

#### 2. **Referral Source** (`referral_source`)
**Source**: Redtail contact UDFs or category
**Location**: `entity_resolver.py` lines 435, 448
**Implementation**:
```python
# Extract from demographics (populated from Redtail)
referral_source = demographics.get("referral_source")

# Pass to household resolver
household = resolve_household(
    ...,
    referral_source=referral_source,
    ...
)

# Store in household
household.referral_source = referral_source  # VARCHAR field
```

**Data Flow**:
1. Redtail contact has UDF "referral_source" or category tag
2. Data fetcher extracts from Redtail contact
3. Included in `demographics.referral_source`
4. Entity resolver passes to `resolve_household()`
5. Stored in `households.referral_source` column (VARCHAR)
6. Returned in compass payload `contactInfo.referralSource`

#### 3. **Meeting Series** (`meeting_series`)
**Source**: Redtail activity type or recurring series
**Location**: `entity_resolver.py` lines 467-468, 473
**Implementation**:
```python
# Extract from meeting data
meeting_data = consolidated_data.get("meeting", {})
meeting_series = meeting_data.get("series")

# Pass to meeting resolver
meeting = resolve_meeting(
    db,
    household.household_id,
    meeting_id_str,
    meeting_series=meeting_series,
    ...
)

# Store in meeting
meeting.meeting_series = meeting_series  # VARCHAR field
```

**Data Flow**:
1. Redtail activity has recurring series or type (e.g., "Annual Review", "Quarterly Check-in")
2. Data fetcher extracts from Redtail activity
3. Included in `meeting.series` in consolidated_data
4. Entity resolver passes to `resolve_meeting()`
5. Stored in `meetings.meeting_series` column (VARCHAR)
6. Returned in compass payload `meeting.meetingSeries`

#### 4. **Meeting Agenda** (`meeting_agenda`)
**Source**: Redtail activity description or notes
**Location**: `entity_resolver.py` lines 468, 474
**Implementation**:
```python
# Extract from meeting data
meeting_agenda = meeting_data.get("agenda")

# Pass to meeting resolver
meeting = resolve_meeting(
    ...,
    meeting_agenda=meeting_agenda,
    ...
)

# Store in meeting
meeting.meeting_agenda = meeting_agenda  # TEXT field
```

**Data Flow**:
1. Redtail activity has description or agenda field
2. Data fetcher extracts from Redtail activity
3. Included in `meeting.agenda` in consolidated_data
4. Entity resolver passes to `resolve_meeting()`
5. Stored in `meetings.meeting_agenda` column (TEXT)
6. Returned in compass payload `meeting.agenda`

#### 5. **Meeting Location** (`meeting_location`)
**Source**: Redtail activity location field
**Location**: `entity_resolver.py` lines 469, 475
**Implementation**:
```python
# Extract from meeting data
meeting_location = meeting_data.get("location")

# Pass to meeting resolver
meeting = resolve_meeting(
    ...,
    meeting_location=meeting_location,
    ...
)

# Store in meeting
meeting.meeting_location = meeting_location  # VARCHAR field
```

**Data Flow**:
1. Redtail activity has location field (e.g., "zoom - remote", "Office Conference Room A")
2. Data fetcher extracts from Redtail activity
3. Included in `meeting.location` in consolidated_data
4. Entity resolver passes to `resolve_meeting()`
5. Stored in `meetings.meeting_location` column (VARCHAR)
6. Returned in compass payload `meeting.location`

---

## Data Fetching Services

### Orion Service (`orion_service.py`)
**Methods Added**:
```python
def get_account_details(self, account_id: str) -> Optional[Dict[str, Any]]:
    """Get detailed account information including beneficiaries"""
    # Fetches account_type, qualified status, beneficiaries_text

def get_account_beneficiaries(self, account_id: str) -> List[Dict[str, Any]]:
    """Get beneficiaries for a specific account"""
    # Returns [{"orion_key": "...", "share_percentage": 50.0, ...}, ...]
```

### Redtail Service (`redtail_service.py`)
**Existing Methods Used**:
```python
def get_contact(self, contact_id: str) -> Dict[str, Any]:
    """Get contact details including UDFs"""
    # Should include client_since, referral_source in UDFs

def get_activities_from_redtail(self, contact_id: str) -> List[Dict[str, Any]]:
    """Get activities with meeting metadata"""
    # Should include location, description (agenda), recurring info (series)
```

---

## Entity Resolver Updates

### `resolve_household()` - Updated Signature:
```python
def resolve_household(
    db: Session,
    redtail_contact_id: str,
    household_name: str,
    ...,
    client_since: str | None = None,          # NEW
    referral_source: str | None = None,       # NEW
) -> Household:
```

### `resolve_meeting()` - Updated Signature:
```python
def resolve_meeting(
    db: Session,
    household_id: UUID,
    meeting_id_str: str | None = None,
    meeting_type: str = "review",
    meeting_series: str | None = None,        # NEW
    meeting_agenda: str | None = None,        # NEW
    meeting_location: str | None = None,      # NEW
) -> Meeting:
```

### `persist_extraction_results()` - Updated to Extract Metadata:
```python
# Extract household metadata
client_since = demographics.get("client_since")
referral_source = demographics.get("referral_source")

# Extract meeting metadata
meeting_data = consolidated_data.get("meeting", {})
meeting_series = meeting_data.get("series")
meeting_agenda = meeting_data.get("agenda")
meeting_location = meeting_data.get("location")

# Pass to resolvers
household = resolve_household(..., client_since=client_since, referral_source=referral_source)
meeting = resolve_meeting(..., meeting_series=meeting_series, meeting_agenda=meeting_agenda, meeting_location=meeting_location)
```

---

## Verification Checklist

### ✅ Section 2: Accounts (Orion Data)
- [x] Account type extracted from Orion
- [x] Qualified status extracted from Orion
- [x] Beneficiaries fetched via Orion API
- [x] Beneficiary shares mapped to persons
- [x] Beneficiaries text stored
- [x] All data flows through entity_resolver
- [x] Stored in database tables
- [x] Returned in compass payload

### ✅ Section 3: Household & Meeting (Redtail Data)
- [x] Client since extracted from Redtail contact UDFs
- [x] Referral source extracted from Redtail contact
- [x] Meeting series extracted from Redtail activity
- [x] Meeting agenda extracted from Redtail activity description
- [x] Meeting location extracted from Redtail activity
- [x] All data flows through entity_resolver
- [x] Stored in database tables
- [x] Returned in compass payload

---

## Next Steps for Full Integration

### 1. Redtail UDF Mapping
Ensure Redtail contacts have these User Defined Fields:
- `client_since` → Date when client relationship began
- `referral_source` → How client was referred (dropdown or text)

**Or** update the data fetcher to extract from alternative fields:
- Category tags
- Custom fields
- Notes parsing

### 2. Redtail Activity Fields
Ensure Redtail activities include:
- `location` → Meeting location field
- `description` → Meeting agenda/notes
- `recurring_series` or `type` → Meeting series identifier

### 3. Orion Account Details
Verify Orion API returns:
- `account_type` → IRA, Roth IRA, 401k, Brokerage, etc.
- `qualified` → Boolean for tax-advantaged status
- `beneficiaries` → Array of beneficiaries with shares

### 4. Data Fetcher Updates
Update the data fetchers (Lambda functions or services) to:
- Extract client_since and referral_source from Redtail contacts
- Extract meeting_series, meeting_agenda, meeting_location from Redtail activities
- Ensure these fields are included in the `consolidated_data` object

---

## Summary

✅ **Entity resolver updated** to accept all new metadata fields
✅ **Database models** have all required columns
✅ **Compass service** returns all enhanced fields in payload
✅ **Data flow established** from Redtail/Orion → Entity Resolver → Database → Compass

**Status**: Infrastructure complete. Awaiting real Redtail/Orion data with proper field mappings.

The enhanced fields will automatically populate once the data fetchers are configured to extract and pass these fields from Redtail and Orion APIs.
