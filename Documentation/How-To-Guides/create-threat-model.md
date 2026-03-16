# How-To: Create Threat Models with Fabric + Cursor

**Use Case**: Create STRIDE threat models for systems/applications
**Time**: 5-10 minutes
**Difficulty**: Intermediate

---

## Quick Start

```typescript
const result = await jarvis_execute_fabric_pattern_cursor({
  pattern_name: 'create_stride_threat_model',
  input_content: `
    System: Web Application
    Components: Frontend, API, Database, Auth Service
    Data Flow: User → Frontend → API → Database
  `
});
```

---

## Threat Modeling Patterns

| Pattern | Framework | Best For |
|---------|-----------|----------|
| `create_stride_threat_model` | STRIDE | General threat modeling |
| `t_threat_model_plans` | Custom | Planning threat models |
| `analyze_threat_report` | Analysis | Existing threats |
| `create_threat_scenarios` | Scenarios | Attack scenarios |

---

## STRIDE Framework

**S**poofing, **T**ampering, **R**epudiation, **I**nformation Disclosure, **D**enial of Service, **E**levation of Privilege

---

## Complete Example

### Input: E-Commerce Application

```markdown
# System Description
E-commerce web application

## Components
- React Frontend (public)
- Node.js API (internal)
- PostgreSQL Database (internal)
- Redis Cache (internal)
- Payment Gateway Integration (external)
- Auth Service (internal)

## Data Flow
1. User browses products (Frontend)
2. Frontend calls API for data
3. API queries Database
4. User adds to cart (stored in Redis)
5. User checks out
6. API calls Payment Gateway
7. Order stored in Database

## Trust Boundaries
- Internet → Frontend
- Frontend → API
- API → Database
- API → Payment Gateway

## Assets
- User credentials
- Payment information
- Order data
- Product inventory
- Session tokens
```

### Execution

```typescript
const result = await jarvis_fabric_pai_cursor_workflow({
  pattern_name: 'create_stride_threat_model',
  input_content: '[System description above]',
  agent_name: 'security-analyst',
  context_files: ['Work/domains/security/threat-modeling.md'],
  workflow_name: 'ecommerce-threat-model'
});
```

### Output

```markdown
# STRIDE Threat Model: E-Commerce Application

## Spoofing Threats

### S1: User Account Spoofing
**Threat**: Attacker impersonates legitimate user
**Attack Vector**: Stolen credentials, session hijacking
**Impact**: Unauthorized access to user account
**Mitigation**:
- Multi-factor authentication
- Strong password policy
- Session timeout
- IP-based anomaly detection

### S2: API Endpoint Spoofing
**Threat**: Attacker spoofs API responses
**Attack Vector**: Man-in-the-middle attack
**Impact**: Data manipulation
**Mitigation**:
- TLS/SSL encryption
- Certificate pinning
- API authentication tokens

## Tampering Threats

### T1: Order Data Tampering
**Threat**: Attacker modifies order data
**Attack Vector**: API parameter manipulation
**Impact**: Fraudulent orders, price manipulation
**Mitigation**:
- Input validation
- Server-side price calculation
- Order integrity checks
- Audit logging

### T2: Database Tampering
**Threat**: Unauthorized database modifications
**Attack Vector**: SQL injection, compromised credentials
**Impact**: Data corruption, fraud
**Mitigation**:
- Parameterized queries
- Least privilege access
- Database activity monitoring
- Regular backups

## Repudiation Threats

### R1: Transaction Repudiation
**Threat**: User denies making purchase
**Attack Vector**: Lack of audit trail
**Impact**: Disputes, chargebacks
**Mitigation**:
- Comprehensive audit logging
- Transaction receipts
- Email confirmations
- Digital signatures

## Information Disclosure Threats

### I1: Payment Data Exposure
**Threat**: Credit card data leaked
**Attack Vector**: Insecure storage, logs, errors
**Impact**: PCI-DSS violation, fraud
**Mitigation**:
- PCI-DSS compliance
- Encryption at rest
- Tokenization
- Secure key management

### I2: User Data Exposure
**Threat**: Personal information leaked
**Attack Vector**: SQL injection, API vulnerabilities
**Impact**: Privacy violation, GDPR breach
**Mitigation**:
- Access controls
- Data encryption
- API rate limiting
- Security testing

## Denial of Service Threats

### D1: Application DoS
**Threat**: Service unavailability
**Attack Vector**: DDoS, resource exhaustion
**Impact**: Revenue loss, reputation damage
**Mitigation**:
- Rate limiting
- CDN/WAF
- Auto-scaling
- DDoS protection

### D2: Database DoS
**Threat**: Database overload
**Attack Vector**: Expensive queries, connection exhaustion
**Impact**: Application failure
**Mitigation**:
- Query optimization
- Connection pooling
- Query timeout
- Caching layer

## Elevation of Privilege Threats

### E1: Admin Access Escalation
**Threat**: User gains admin privileges
**Attack Vector**: Authorization bypass, privilege escalation bugs
**Impact**: Full system compromise
**Mitigation**:
- Role-based access control
- Principle of least privilege
- Regular access reviews
- Security testing

## Risk Summary

| Threat ID | Severity | Priority |
|-----------|----------|----------|
| I1 | CRITICAL | 1 |
| T1 | HIGH | 2 |
| E1 | HIGH | 3 |
| S1 | HIGH | 4 |
| D1 | MEDIUM | 5 |

## Recommendations

1. Implement MFA immediately (S1)
2. Achieve PCI-DSS compliance (I1)
3. Add comprehensive audit logging (R1)
4. Implement rate limiting (D1)
5. Conduct penetration testing (E1)
```

---

## Tips for Better Threat Models

1. **Be specific** about system components
2. **Include data flows** and trust boundaries
3. **List all assets** to protect
4. **Add security context** for better results
5. **Use security-analyst agent** for expertise

---

**Created**: 2026-01-06
**Pattern**: create_stride_threat_model
**Framework**: STRIDE
