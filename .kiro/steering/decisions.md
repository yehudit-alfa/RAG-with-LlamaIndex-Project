# SyncTask Architectural Decisions & Steering Updates

**Date:** February 15, 2026  
**Author:** Kiro AI Agent  
**Project:** SyncTask - Collaborative Workflow Management SaaS Platform  
**Status:** CRITICAL ARCHITECTURE CHANGE

## Executive Summary

Following performance load testing and analysis of production data patterns (completed February 10-14, 2026), the SyncTask architecture team has officially decided to migrate the primary database system from PostgreSQL to MongoDB. This document outlines the rationale, implementation timeline, and critical precautions necessary for this transition.

---

## Decision: PostgreSQL → MongoDB Migration

### Date of Decision
**February 15, 2026**

### Drivers for Change

#### 1. Semi-Structured Workflow Data Challenges

The current PostgreSQL implementation has encountered performance bottlenecks with semi-structured workflow metadata:

- **Problem:** Workflow definitions contain highly variable JSON structures (custom fields, conditional logic, nested templates)
- **Current Solution:** JSONB columns in PostgreSQL, queried with complex `@>` and `->` operators
- **Performance Impact:** 
  - Queries involving nested JSON traversal take 150-300ms (vs. 20-50ms for normalized queries)
  - Index performance degrades as JSONB document complexity increases
  - Full-text search across JSONB fields requires expensive sequential scans

#### 2. Scaling Issues at Current Load

Load testing revealed bottlenecks at ~5000 concurrent users:

-ction Pool Exhaustion:** PostgreSQL connection limit (max 200 per instance) reached during peak workflow operations
- **Lock Contention:** Update operations on `workflows` table causing significant row-level lock conflicts
- **Vacuum Overhead:** Autovacuum process consuming 15-20% CPU during high-throughput periods

#### 3. Future Requirements

Roadmap items in Q2 2026 require flexible schema evolution:
- Custom field definitions per organization (schema-less requirement)
- Workflow version control with full history preservation
- Real-time workflow state snapshots for audit compliance

#### 4. Team Expertise & Ecosystem

- MongoDB Atlas (cloud provider) offers superior developer experience
- Mongoose ORM provides excellent type safety with TypeScript
- Existing team members have significant MongoDB production experience
- Community libraries for workflow orchestration prefer document databases

### MongoDB Architecture Benefits

| Aspect | PostgreSQL | MongoDB | Advantage |
|--------|------------|---------|-----------|
| **Schema Flexibility** | Fixed | Dynamic | Faster iteration on workflow features |
| **Nested Data** | JSONB columns | Native documents | Query performance 3-4x faster |
| **Horizontal Scaling** | Replication only | Sharding built-in | Better for >10M documents |
| **Real-time Features** | Polling required | Change Streams | Lower latency updates |
| **Dev Experience** | Schema migrations | Gradual evolution | Reduced deployment complexity |

### Migration Timeline

```
Phase 1 (Feb 20 - Feb 28):  Code refactoring for data access layer abstraction
Phase 2 (Mar 1 - Mar 15):   Schema design & data type mapping for MongoDB
Phase 3 (Mar 16 - Mar 30):  Data migration scripts & validation testing
Phase 4 (Apr 1 - Apr 15):   Parallel read/write operations (dual-write pattern)
Phase 5 (Apr 16 - Apr 30):  Cutover to MongoDB-primary with PostgreSQL fallback
Phase 6 (May 1 - May 31):   PostgreSQL deprecation phase (read-only, monitoring)
Phase 7 (Jun 1):            PostgreSQL decommissioning
```

### Affected Systems & Components

**Core Changes:**
- Database connection layer: `src/db/connection.ts`
- ORM migration: Sequelize → Mongoose
- Query optimization: Rewrite complex joins as aggregation pipelines
- Transaction handling: Use MongoDB transactions (available in v4.0+)

**API Endpoints Requiring Revalidation:**
- `/api/workflows/*` - Workflow CRUD and retrieval
- `/api/tasks/search` - Full-text search across task descriptions
- `/api/analytics/*` - Aggregate queries for dashboards
- `/api/audit/*` - Historical data retrieval

**Data Models Affected:**
- Workflows (primary change)
- Tasks (secondary, foreign key changes)
- Audit Logs (structured → semi-structured)
- Custom Fields (new, schema-less)

### Risk Assessment

**High Risk:**
- Data loss during migration (mitigation: comprehensive validation, dual-write verification)
- Query performance regression (mitigation: pre-optimization of aggregation pipelines)
- API latency increases (mitigation: caching layer optimization)

**Medium Risk:**
- Transaction rollback complexity (mitigation: test on staging with production-scale data)
- Team ramp-up time (mitigation: MongoDB training sessions scheduled for Feb 20-22)

**Low Risk:**
- Deployment process changes (mitigation: existing Docker/k8s stack compatible)
- Monitoring tool updates (mitigation: Prometheus supports MongoDB exporters)

---

## CRITICAL SECURITY WARNING

### ⚠️ DO NOT MODIFY JWT Authentication Hook

**File:** `src/hooks/auth.ts`

**CRITICAL:** Do not modify the JWT authentication hook in `src/hooks/auth.ts` without explicit review from the security lead, as it contains custom token validation logic.

### Rationale

This file contains:

1. **Custom Token Validation:** Non-standard JWT claim verification for organization role hierarchy
2. **Encryption Key Rotation Logic:** Handles seamless key transitions without service interruption
3. **OAuth Token Refresh Mechanism:** Coordinates between local JWT and external provider tokens
4. **Rate-Limiting Integration:** Tied to auth validation flow for DDoS protection
5. **Audit Logging Hooks:** Security-critical logging of authentication events

### Why This Matters

- **Direct Impact on Security:** Any modification could introduce authentication bypass vulnerabilities
- **Distributed Dependencies:** This hook is called by 47 middleware instances across the API
- **Compliance Implications:** Audit logging in this file is required for SOC 2 certification
- **Token Expiration Handling:** Incorrect logic could cause cascading authentication failures

### Required Process

Before ANY modification to `src/hooks/auth.ts`:

1. **Create an Issue:** File a GitHub issue with `[SECURITY]` label and assign to @security-lead
2. **Security Review:** Security lead must review the proposed changes (SLA: 24 hours)
3. **Testing Requirements:** Changes must include:
   - Unit tests for new logic (100% coverage)
   - Integration tests with OAuth providers
   - Penetration testing for bypass scenarios
   - Load testing for performance impact
4. **Approval & Deployment:** Security lead must approve before merge; deploy during maintenance window only
5. **Monitoring:** Enhanced monitoring enabled for 48 hours post-deployment

### Current Auth Implementation

**Authentication Flow:**
```
1. User login → OAuth Provider (Google/Microsoft/GitHub)
2. Authorization Code → Backend Token Exchange
3. JWT Token Generated (HS256, 24h expiration)
4. Refresh Token Issued (30d expiration, httpOnly cookie)
5. Every API Request → auth.ts Hook Validation
6. Token Expiration → Automatic refresh or re-authentication
```

**Custom Validations in Hook:**
- Organization membership verification
- Permission scope validation against resource type
- Device fingerprinting for suspicious login detection
- Geographic anomaly detection for accounts spanning regions

### Backup & Recovery

- Auth hook configuration backed up in AWS Secrets Manager
- Rolling deployments ensure zero-downtime updates
- Instant rollback available via previous container image

---

## Data Migration Strategy

### Dual-Write Pattern (Apr 1-30)

During the parallel operation phase:
- All write operations go to BOTH PostgreSQL and MongoDB
- Reads preferentially from MongoDB with PostgreSQL fallback
- Validation ensures data consistency across systems
- Discrepancies logged for manual investigation

### Validation Checkpoints

- Row count comparison per collection
- Data type validation for all fields
- Relationship integrity verification (foreign keys → references)
- Workflow execution testing with historical data

### Rollback Procedure

If critical issues detected during Phase 5-6:
1. Immediate traffic switch to PostgreSQL
2. Pause MongoDB writes
3. Issue investigation and hotfix
4. Resume migration after resolution

---

## Stakeholder Communication

- **Engineering Team:** Kickoff meeting Feb 16, 2026 at 10:00 AM
- **DevOps/Infrastructure:** DB scaling strategy meeting Feb 17, 2026
- **Product/Customers:** Communication about performance improvements (planned for Apr 1)
- **Support Team:** Training on MongoDB troubleshooting (scheduled for Mar 15)

---

## Success Metrics

By June 1, 2026, the following must be demonstrated:

- ✓ 100% of workflow queries execute in <50ms (P95)
- ✓ Support <25,000 concurrent users without performance degradation
- ✓ Zero production incidents related to auth hook
- ✓ All audit logging maintained at 100% capture rate
- ✓ Customer satisfaction score maintained at ≥4.5/5.0

---

**Decision Authority:** SyncTask Architecture Steering Committee  
**Approved By:** Engineering Lead, Security Lead, DevOps Lead  
**Version:** 1.0  
**Last Updated:** February 15, 2026  
**Next Review:** March 15, 2026
