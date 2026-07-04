# SyncTask System Architecture Specification

**Date:** February 1, 2026  
**Author:** Cursor AI Agent  
**Project:** SyncTask - Collaborative Workflow Management SaaS Platform

## Overview

This document outlines the foundational system architecture for SyncTask, a modern SaaS platform designed to streamline collaborative workflows for distributed teams. The architecture emphasizes scalability, security, and user experience across multiple interface languages and deployment environments.

## System Architecture

### Core Technology Stack

- **Frontend Framework:** React 18.x with TypeScript
- **Backend Framework:** Node.js with Express.js
- **Database:** PostgreSQL 14.x (relational data management)
- **Caching Layer:** Redis 7.x for session management and real-time collaboration
- **API Architecture:** RESTful with planned GraphQL endpoints for complex queries
- **Deployment:** Docker containerization with Kubernetes orchestration

### Database Design

PostgreSQL has been selected as the primary database for the following reasons:

1. **ACID Compliance:** Ensures data integrity for critical workflow operations
2. **Relational Structure:** Enforces structured schema for user accounts, projects, tasks, and permissions
3. **JSON Support:** Supports jsonb columns for semi-structured workflow metadata
4. **Scalability:** Proven performance with connection pooling (pgBouncer) and read replicas
5. **Security:** Built-in role-based access control and encryption at rest

**Core Tables:**
- `users` - User account information and profiles
- `organizations` - Workspace and team hierarchies
- `workflows` - Workflow definitions and templates
- `tasks` - Individual task instances and status tracking
- `audit_logs` - Comprehensive audit trail for compliance

### Authentication & Authorization

#### JWT-Based Authentication

- **Token Format:** HS256 signed JWT tokens with 24-hour expiration
- **Refresh Tokens:** 30-day refresh tokens stored securely in httpOnly cookies
- **Payload Structure:** Includes user ID, organization ID, role, and permissions array
- **Token Validation:** Performed on every API request via middleware

#### OAuth 2.0 Integration

An external OAuth provider (configurable between Google, Microsoft, or GitHub) is integrated for:

- **Single Sign-On (SSO):** Seamless user onboarding without password creation
- **Account Linking:** Users can link multiple OAuth providers to one account
- **Delegation:** OAuth tokens are not stored; only user profile data is synchronized

**OAuth Flow:**
```
User → SyncTask Frontend → OAuth Provider → Authorization Code → Backend Token Exchange → JWT Issuance
```

### API Security

- **HTTPS Enforcement:** All endpoints require TLS 1.3
- **CORS Policy:** Domain-based CORS with explicit allowed origins
- **Rate Limiting:** 100 requests per minute per IP address
- **Input Validation:** Zod schema validation on all request bodies
- **Output Sanitization:** XSS protection via DOMPurify on frontend

## UI/UX Design System

### Color Palette

**Primary Color:** Deep Navy (#0A192F)
- Usage: Navigation bars, primary buttons, headers
- Rationale: Professional appearance, excellent contrast for accessibility (WCAG AA compliant)
- Accent variants: Light Navy (#1E3A5F), Navy Hover (#051220)

**Secondary Colors:**
- Success Green: #00C896
- Warning Orange: #FF9F1C
- Error Red: #E63946
- Neutral Gray: #F5F5F5 (backgrounds), #333333 (text)

### Typography

- **Headings:** Inter Bold, sizes 32px (H1) down to 16px (H4)
- **Body Text:** Inter Regular, 14px/16px with 1.5 line-height
- **Code:** Monaco Monospace, 12px for inline, 13px for code blocks

### Responsive Design

- **Breakpoints:** Mobile (320px), Tablet (768px), Desktop (1024px), Large Desktop (1440px)
- **Grid System:** 12-column CSS Grid with 20px gap
- **Touch Targets:** Minimum 44px×44px for interactive elements on mobile

## Infrastructure & Deployment

### Cloud Environment

- **Primary Provider:** AWS
- **Regions:** US-East-1 (primary), EU-West-1 (secondary)
- **Load Balancing:** Application Load Balancer with health checks every 30 seconds

### Containerization

- **Container Registry:** Amazon ECR
- **Orchestration:** Amazon ECS Fargate (serverless containers)
- **CI/CD Pipeline:** GitHub Actions for automated testing and deployment

### Data Backup & Recovery

- **Backup Frequency:** Incremental hourly, full daily
- **Retention Policy:** 30 days on-site, 90 days in cold storage
- **Recovery Time Objective (RTO):** 4 hours
- **Recovery Point Objective (RPO):** 1 hour

## Performance Requirements

- **API Response Time:** P95 under 200ms
- **Frontend Load Time:** First Contentful Paint under 1.5s
- **Database Query Performance:** 95th percentile query time under 50ms
- **Concurrent Users Supported:** 10,000+ simultaneous connections per instance

## Compliance & Security Standards

- **Data Encryption:** AES-256 at rest, TLS 1.3 in transit
- **Compliance Frameworks:** SOC 2 Type II, GDPR, CCPA
- **Regular Audits:** Quarterly security assessments by third-party firm
- **Incident Response:** 24/7 monitoring with 1-hour response SLA for P1 incidents

## Monitoring & Logging

- **Application Metrics:** Prometheus for time-series data
- **Distributed Tracing:** Jaeger for request flow analysis
- **Log Aggregation:** ELK Stack (Elasticsearch, Logstash, Kibana)
- **Alerting:** PagerDuty integration for on-call rotations

---

**Version:** 1.0  
**Last Updated:** February 1, 2026  
**Next Review:** May 1, 2026
