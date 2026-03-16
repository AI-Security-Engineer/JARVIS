# End-to-End Encryption Pattern for SSN (Legal & SOC 2)

Mermaid diagrams illustrating the E2E encryption flow, API gateway controls, and SOC 2 evidence.

---

## 1. End-to-End Encryption Flow

```mermaid
sequenceDiagram
    participant FI as Financial Institution
    participant API as Your API (Transport)
    participant Target as Target System / Authorized Party

    Note over FI: FI holds RSA key pair
    FI->>FI: Encrypt SSN with RSA public key
    FI->>API: POST /api/consumer<br/>{"ssn_encrypted": "BASE64_BLOB"}
    API->>API: Validate authentication
    API->>API: Forward opaque blob (no decrypt)
    API->>API: Log: ssn_encrypted = [REDACTED]
    API->>Target: Forward encrypted payload
    Target->>Target: Decrypt with private key
    Note over Target: Only holder of private key sees SSN
```

![End-to-End Encryption Flow](mermaid_images/E2E-Encryption-Pattern-Diagram_diagram_0.png)

**Defense:** Your API never has the private key → cannot decrypt SSN → limits liability for disclosure.

---

## 2. API Gateway Configuration (Conceptual)

```mermaid
flowchart LR
    subgraph Client["FI / Client"]
        REQ[Request with ssn_encrypted]
    end

    subgraph Gateway["API Gateway"]
        AUTH[Client cert required]
        TLS[TLS 1.3 only]
        REDACT[PII redaction: ssn, ssn_encrypted]
        NOSTORE[Request/Response body: NO_STORAGE]
    end

    subgraph Backend["Your API"]
        VALID[Validate auth]
        FWD[Forward opaque blob]
    end

    REQ --> AUTH --> TLS --> REDACT --> NOSTORE --> VALID --> FWD
```

![API Gateway Configuration](mermaid_images/E2E-Encryption-Pattern-Diagram_diagram_1.png)

**Policy summary:**
- **Logging:** PII fields to redact: `ssn`, `ssn_encrypted`, `social_security_number`
- **Validation:** Require client certificate; min TLS 1.3
- **Data retention:** Request body and response body = NO_STORAGE

---

## 3. SOC 2 Control Testing Map

```mermaid
flowchart TB
    subgraph Controls["SOC 2 Controls"]
        CC66["CC6.6: API cannot decrypt SSN"]
        CC67["CC6.7: TLS 1.3 enforced"]
        CC72["CC7.2: Log redaction validated"]
    end

    subgraph Evidence["Evidence"]
        E1["Code review: no key access"]
        E2["SSL Labs scan report"]
        E3["Log sample: ssn_encrypted = [REDACTED]"]
    end

    CC66 --> E1
    CC67 --> E2
    CC72 --> E3
```

![SOC 2 Control Testing Map](mermaid_images/E2E-Encryption-Pattern-Diagram_diagram_2.png)

| Control | Test Procedure | Evidence |
|---------|----------------|----------|
| CC6.6 | Verify API cannot decrypt SSN | Code review showing no key access |
| CC6.7 | Test TLS 1.3 enforcement | SSL Labs scan report |
| CC7.2 | Validate log redaction | Log sample showing [REDACTED] |

---

## 4. Legal Protection Takeaways

```mermaid
mindmap
  root((E2E Encryption<br/>Legal Protection))
    Architecture
      Cannot decrypt SSN
      No key access = limited liability
    Contractual
      FI bears regulatory burden
      You provide secure transport only
    SOC 2 Type II
      Proof of controls for FI auditors
      Legal defense
    FTC Safeguards
      FI primary regulated entity
      You: safeguards as service provider §314.4(f)
    Breach notification
      Your transport fails → you report
      FI encryption weak → FI responsibility
```

![Legal Protection Takeaways](mermaid_images/E2E-Encryption-Pattern-Diagram_diagram_3.png)

---

## Key Takeaways (Summary)

1. **Architecture is your best defense:** If you cannot decrypt the SSN, you cannot be liable for its disclosure.
2. **Contractual allocation:** The FI bears the regulatory burden; you provide a secure transport utility.
3. **SOC 2 Type II:** Proof of controls for FI auditors and your legal defense.
4. **FTC Safeguards Rule (§314.4(f)):** You must maintain safeguards as their service provider.
5. **Breach notification:** Transport layer failure = your report. FI’s weak encryption = FI’s responsibility.
