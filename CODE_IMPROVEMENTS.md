# Code Improvements Needed

This document tracks code issues discovered during GCP deployment that should be fixed for production.

---

## 🐛 Issue 1: boto3 Client Initialization at Module Import

**Severity**: Medium
**Impact**: Forces boto3 dependency even when AWS services aren't used

### Current Behavior
```python
# In step-functions/functions/*/handler.py
import boto3

# This runs at MODULE IMPORT TIME - before any function is called!
secrets_client = boto3.client('secretsmanager')
sfn_client = boto3.client('stepfunctions')
s3_client = boto3.client('s3')
```

**Problem**:
- boto3 clients are created when the module is imported, not when they're used
- This requires AWS credentials to be set even if the endpoint is never called
- Causes errors in non-AWS environments (like GCP) even when AWS features aren't being used

### Recommended Fix

**Option 1: Lazy Initialization (Recommended)**
```python
import boto3
from typing import Optional

_secrets_client: Optional[Any] = None

def get_secrets_client():
    """Lazy load secrets client only when needed."""
    global _secrets_client
    if _secrets_client is None:
        try:
            _secrets_client = boto3.client('secretsmanager')
        except Exception as e:
            logger.warning(f"Failed to initialize AWS Secrets Manager: {e}")
            _secrets_client = None
    return _secrets_client

# Usage:
client = get_secrets_client()
if client:
    # Use client
else:
    # Fallback or error
```

**Option 2: Conditional Imports**
```python
import os

if os.getenv('USE_AWS_SERVICES', 'false').lower() == 'true':
    import boto3
    secrets_client = boto3.client('secretsmanager')
else:
    secrets_client = None
```

**Option 3: Factory Pattern**
```python
class AWSClientFactory:
    def __init__(self):
        self._clients = {}

    def get_client(self, service_name: str):
        if service_name not in self._clients:
            try:
                self._clients[service_name] = boto3.client(service_name)
            except Exception as e:
                logger.error(f"Failed to create {service_name} client: {e}")
                return None
        return self._clients[service_name]

aws_factory = AWSClientFactory()

# Usage:
secrets_client = aws_factory.get_client('secretsmanager')
```

### Files Affected
- `backend/step-functions/functions/api_trigger/handler.py` (sfn_client)
- `backend/step-functions/functions/extract_redtail/handler.py` (secrets_client)
- `backend/step-functions/functions/extract_orion/handler.py` (secrets_client)
- `backend/step-functions/functions/store_data/handler.py` (s3_client)

### Current Workaround (GCP Demo)
Added dummy AWS environment variables to allow boto3 initialization:
```bash
AWS_DEFAULT_REGION=us-east-1
AWS_ACCESS_KEY_ID=test-key-for-boto3-init
AWS_SECRET_ACCESS_KEY=test-secret-for-boto3-init
```

This is a **hack** - the real fix is lazy initialization.

---

## 🐛 Issue 2: Hardcoded API URLs in Frontend Environment Files

**Severity**: High
**Impact**: Required manual code changes for deployment

### Current Behavior
Frontend environment files have hardcoded URLs:
```typescript
// environment.dev.ts
api: "http://localhost:8000/api/v1/"

// environment.prod.ts
api: "https://prod-evexia-backend.onteammateai.com"
```

**Problem**:
- Every deployment to a different environment requires code changes
- Can't use environment variables at build time
- Easy to deploy wrong configuration

### Recommended Fix

**Option 1: Build-time Environment Variables**
```typescript
// environment.ts
export const environment = {
  api: process.env['API_URL'] || 'http://localhost:8000/api/v1/',
  production: process.env['NODE_ENV'] === 'production'
};
```

**Option 2: Runtime Configuration**
```typescript
// Create a config.json that's fetched at runtime
export class ConfigService {
  private config: any;

  async loadConfig() {
    this.config = await fetch('/assets/config.json').then(r => r.json());
  }

  get apiUrl() {
    return this.config.apiUrl;
  }
}
```

**Option 3: Docker Environment Injection**
Use nginx template to inject env vars at container start:
```nginx
# nginx.conf.template
location /config.js {
  return 200 'window.ENV = { API_URL: "${API_URL}" };';
  add_header Content-Type application/javascript;
}
```

### Current Workaround (GCP Demo)
Manually edited `environment.dev.ts` before each deployment to change the API URL.

---

## 🐛 Issue 3: Mixed AWS and Direct API Patterns

**Severity**: Medium
**Impact**: Confusing architecture, harder to maintain

### Current Behavior
The application has two parallel systems for compass generation:
1. AWS Step Functions path (`/compass-local`)
2. Direct API path (`/compass-generate`)

**Problem**:
- Unclear which path to use
- Duplicate functionality
- Frontend might call the wrong endpoint
- AWS dependencies even when using direct path

### Recommended Fix

**Option 1: Feature Flags**
```python
@router.post("/compass")
async def create_compass(request: CompassRequest):
    if os.getenv('USE_STEP_FUNCTIONS', 'false').lower() == 'true':
        return await create_compass_with_step_functions(request)
    else:
        return await create_compass_direct(request)
```

**Option 2: Separate Modules**
```
backend/
  compass/
    aws_implementation/  # AWS Step Functions
    gcp_implementation/  # Cloud Run direct
    interface.py         # Common interface
```

**Option 3: Plugin Architecture**
```python
class CompassGeneratorPlugin(ABC):
    @abstractmethod
    async def generate(self, request): pass

# Load plugin based on environment
if os.getenv('CLOUD_PROVIDER') == 'aws':
    generator = AWSStepFunctionsGenerator()
elif os.getenv('CLOUD_PROVIDER') == 'gcp':
    generator = GCPDirectGenerator()
```

---

## 🐛 Issue 4: Database Tier Assumptions

**Severity**: Low
**Impact**: Deployment script needed multiple fixes

### Current Behavior
Deployment script assumed `db-f1-micro` tier was available:
```bash
gcloud sql instances create --tier=db-f1-micro
```

**Problem**:
- Google deprecated db-f1-micro tier
- Script failed on first run
- Had to manually discover correct tier

### Recommended Fix

**Check available tiers before creating:**
```bash
# Get available tiers
AVAILABLE_TIERS=$(gcloud sql tiers list --format="value(tier)")

# Use smallest available
if echo "$AVAILABLE_TIERS" | grep -q "db-f1-micro"; then
    TIER="db-f1-micro"
elif echo "$AVAILABLE_TIERS" | grep -q "db-g1-small"; then
    TIER="db-g1-small"
else
    TIER="db-custom-1-3840"  # Custom tier
fi

gcloud sql instances create --tier=$TIER
```

---

## 🐛 Issue 5: PORT Environment Variable Conflict

**Severity**: Low
**Impact**: Deployment failed once

### Current Behavior
Tried to set PORT environment variable in Cloud Run deployment.

**Problem**:
- Cloud Run reserves the PORT environment variable
- Deployment failed with "reserved env names" error

### Recommended Fix

**Document reserved Cloud Run variables:**
```markdown
# RESERVED_ENV_VARS.md

## Cloud Run Reserved Variables
These are set automatically by Cloud Run and CANNOT be overridden:

- PORT - The port the container should listen on
- K_SERVICE - Name of the Cloud Run service
- K_REVISION - Name of the current revision
- K_CONFIGURATION - Name of the configuration

Do NOT set these in deployment scripts!
```

---

## 🎯 Priority Fixes

1. **High Priority**: Issue #2 (Frontend environment URLs) - Makes deployments fragile
2. **Medium Priority**: Issue #1 (boto3 initialization) - Causes confusing errors
3. **Medium Priority**: Issue #3 (Mixed patterns) - Makes codebase confusing
4. **Low Priority**: Issue #4 (Database tiers) - One-time deployment issue
5. **Low Priority**: Issue #5 (PORT variable) - Easy to avoid

---

## 📝 Notes

These issues were discovered during the GCP deployment on 2026-02-09. All are documented with workarounds that allowed the demo to proceed, but should be addressed before production deployment.

**Lesson**: Infrastructure-specific code (AWS, GCP) should be abstracted behind interfaces to allow easy switching between cloud providers.
