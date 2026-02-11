# TAI-Evexia Implementation Action Plan

## Executive Summary
Based on the ADD v3.1 architecture and existing implementations, this document outlines the remaining tasks to complete the Evexia Compass Report Automation system in the tai-evexia repository.

## Current State Assessment

### ✅ Completed Components
1. **Backend Infrastructure** (tai-evexia/backend)
   - FastAPI framework setup with CORS configuration
   - PostgreSQL database integration
   - Basic Compass API endpoints structure
   - Authentication placeholder
   - Docker configuration

2. **Frontend Infrastructure** (tai-evexia/app)
   - Angular 17+ application with routing
   - Login component with auth service
   - Household search interface
   - Compass creation workflow (3-step process)
   - API integration layer

3. **Data Pipeline** (evexia-dagster)
   - Redtail CRM API client with auth and rate limiting
   - Orion Advisor API client
   - MongoDB storage for raw API responses
   - PostgreSQL schema for structured data
   - Dagster assets for data ingestion

4. **Frontend Components** (evexia-demo)
   - Client search functionality
   - Household management
   - Compass form components
   - PDF generation placeholder

## Remaining Implementation Tasks

### Phase 1: Core Backend Services (Week 1-2)

#### 1.1 Data Integration Layer
**Priority: Critical | Est: 16 hours**
- [ ] Migrate Redtail client from evexia-dagster to tai-evexia backend
- [ ] Implement data_fetcher service to aggregate API calls
- [ ] Create compass service for business logic
- [ ] Add caching layer for API responses (Redis optional)

#### 1.2 Compass Data Models
**Priority: Critical | Est: 8 hours**
- [ ] Create SQLAlchemy models for compass storage (JSONB structure per ADD)
- [ ] Implement field mapping configuration (77 fields)
- [ ] Add validation schemas with Pydantic
- [ ] Create migration scripts

#### 1.3 API Endpoints Implementation
**Priority: Critical | Est: 12 hours**
- [ ] POST /api/v1/compass/create - Initialize new compass
- [ ] GET /api/v1/compass/{id} - Retrieve compass data
- [ ] PUT /api/v1/compass/{id} - Update compass fields
- [ ] POST /api/v1/compass/{id}/refresh - Refresh API data
- [ ] POST /api/v1/compass/{id}/finalize - Generate PDF

### Phase 2: Data Processing & Calculations (Week 2-3)

#### 2.1 Field Extraction Services
**Priority: High | Est: 16 hours**
- [ ] Implement Redtail field extraction (23 fields)
- [ ] Add calculated fields service (7 fields - age, income years, etc.)
- [ ] Configure static links (15 fields)
- [ ] Create Orion data integration (1 field via Redtail)

#### 2.2 Business Logic Implementation
**Priority: High | Est: 12 hours**
- [ ] Implement manual override tracking
- [ ] Add field validation rules
- [ ] Create refresh comparison logic
- [ ] Implement audit trail for changes

### Phase 3: Frontend Integration (Week 3-4)

#### 3.1 Connect Frontend to Backend
**Priority: Critical | Est: 12 hours**
- [ ] Update API service with actual endpoints
- [ ] Implement auth token management
- [ ] Add error handling and retry logic
- [ ] Configure environment variables

#### 3.2 Compass Form Enhancement
**Priority: High | Est: 16 hours**
- [ ] Map all 77 fields to form inputs
- [ ] Implement field grouping per Compass sections
- [ ] Add real-time validation
- [ ] Create auto-save functionality
- [ ] Implement refresh data UI

#### 3.3 Data Flow Integration
**Priority: High | Est: 8 hours**
- [ ] Connect household search to backend
- [ ] Implement meeting selection workflow
- [ ] Add compass history view
- [ ] Create status tracking (draft/final)

### Phase 4: PDF Generation & Storage (Week 4)

#### 4.1 PDF Generation Service
**Priority: High | Est: 12 hours**
- [ ] Integrate WeasyPrint for PDF generation
- [ ] Create PDF templates matching Compass format
- [ ] Implement S3 storage integration
- [ ] Add PDF preview endpoint

#### 4.2 Document Management
**Priority: Medium | Est: 8 hours**
- [ ] Create S3 bucket configuration
- [ ] Implement secure URL generation
- [ ] Add document versioning
- [ ] Create download service

### Phase 5: AWS Infrastructure (Week 5)

#### 5.1 Step Functions Implementation (Per ADD)
**Priority: Medium | Est: 20 hours**
- [ ] Create Step Functions state machine
- [ ] Implement Lambda for Redtail extraction
- [ ] Implement Lambda for Orion extraction
- [ ] Create consolidation Lambda
- [ ] Add error handling and retry logic

#### 5.2 Trigger Mechanisms
**Priority: Medium | Est: 12 hours**
- [ ] Implement manual trigger from frontend
- [ ] Add refresh trigger functionality
- [ ] Create webhook receiver for Outlook (future)
- [ ] Implement EventBridge polling fallback

### Phase 6: Authentication & Security (Week 5-6)

#### 6.1 Authentication System
**Priority: High | Est: 12 hours**
- [ ] Implement JWT authentication
- [ ] Add refresh token mechanism
- [ ] Create user management endpoints
- [ ] Implement session management

#### 6.2 Role-Based Access Control
**Priority: Medium | Est: 8 hours**
- [ ] Define roles (Admin, Strategist, Coach)
- [ ] Implement permission decorators
- [ ] Add role-based UI elements
- [ ] Create audit logging

### Phase 7: Testing & Quality Assurance (Week 6-7)

#### 7.1 Backend Testing
**Priority: High | Est: 16 hours**
- [ ] Unit tests for services
- [ ] Integration tests for API endpoints
- [ ] Mock external API responses
- [ ] Performance testing

#### 7.2 Frontend Testing
**Priority: Medium | Est: 12 hours**
- [ ] Component unit tests
- [ ] E2E testing setup
- [ ] Form validation testing
- [ ] API integration tests

### Phase 8: Deployment & DevOps (Week 7-8)

#### 8.1 Infrastructure Setup
**Priority: Critical | Est: 16 hours**
- [ ] Configure ECS Fargate for backend
- [ ] Set up RDS PostgreSQL
- [ ] Configure ALB and SSL
- [ ] Implement Secrets Manager

#### 8.2 CI/CD Pipeline
**Priority: High | Est: 12 hours**
- [ ] GitHub Actions for tests
- [ ] Docker image building
- [ ] Automated deployments
- [ ] Environment management

## Critical Path Dependencies

```mermaid
graph TD
    A[Data Models] --> B[API Endpoints]
    A --> C[Field Extraction]
    B --> D[Frontend Integration]
    C --> D
    D --> E[PDF Generation]
    B --> F[Step Functions]
    C --> F
    F --> G[Triggers]
    D --> H[Testing]
    E --> H
    H --> I[Deployment]
```

## MVP Scope (February Target)

### Must Have (P0)
- ✅ Complete form with 77 fields
- ⏳ Redtail integration (23 fields)
- ⏳ Automatic calculations
- ⏳ Static links
- ⏳ PDF generation
- ⏳ Basic auth
- ⏳ Manual trigger

### Nice to Have (P1)
- ❌ Schwab integration (manual in MVP)
- ❌ Refresh functionality
- ❌ History view
- ❌ Outlook webhook trigger

### Future (P2)
- ❌ PDF preview
- ❌ Advanced analytics
- ❌ Bulk operations

## Risk Mitigation

1. **API Rate Limits**: Implement caching and queuing
2. **PDF Generation Performance**: Consider background processing
3. **Data Consistency**: Use transactions and validation
4. **Security**: Follow OWASP guidelines, encrypt PII

## Success Metrics

- Reduce preparation time from 2-3 hours to 30-45 minutes
- Achieve 58% automation rate (45/77 fields)
- Zero critical data errors
- 99.5% system availability

## Next Immediate Actions

1. **Today**: Set up development database and migrate schemas
2. **Tomorrow**: Port Redtail client to backend service
3. **This Week**: Complete core API endpoints
4. **Next Week**: Integrate frontend with real data

## Team Assignments (Suggested)

- **Backend Lead**: Focus on API endpoints and data services
- **Frontend Lead**: Complete form mapping and validation
- **DevOps**: Set up infrastructure and CI/CD
- **QA**: Develop test scenarios and automation

## Notes

- The ADD document recommends Step Functions over Dagster for this use case
- Focus on on-demand integration rather than batch ETL
- Prioritize user experience and data accuracy over advanced features
- Keep manual override capability for all automated fields