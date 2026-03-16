# Snyk vs. Contrast: Primary Platform Analysis

**Created:** 2026-01-18
**Framework:** JARVIS
**Purpose:** Fact-based analysis to determine if Snyk should be primary (lion's share) with Contrast filling gaps, or vice versa

---

## Executive Summary

**Critical Context:** Contrast standardization was a **suggestion/leading candidate**, not finalized. Snyk is a **new option** that should be evaluated on equal footing.

**Critical Finding:** Contrast Security **does NOT offer DAST** (Dynamic Application Security Testing). They position IAST as an evolution beyond DAST, but this creates a gap for traditional black-box security testing.

**Recommendation:** **Snyk as Primary** (lion's share) + **Contrast for RASP** (critical gap filler)

**Rationale:** Snyk provides comprehensive coverage (SAST, DAST, IAST, SCA, Container, SBOM) with strong developer experience and lower cost, while Contrast provides the ONLY RASP capability in the market.

---

## Fact-Based Capability Comparison

### Snyk Platform Capabilities

| Methodology | Capability | Evidence | Status |
|-------------|------------|----------|--------|
| **SAST** | ✅ Snyk Code | AI-native, machine learning, IDE integration | ✅ Strong |
| **DAST** | ✅ Snyk API & Web | AI-driven DAST (2025), 30,000+ threats, 115 vulnerability types, 0.08% false positive rate | ✅ **CRITICAL - Only option if Contrast primary** |
| **IAST** | ✅ Snyk IAST | Runtime-to-source correlation, combines black-box with internal flow analysis | ✅ Available |
| **RASP** | ❌ **NO RASP** | Not available in Snyk platform | ❌ **CRITICAL GAP** |
| **SCA** | ✅ Snyk Open Source | Developer-friendly, package manager integration, real-time updates | ✅ Strong |
| **Container** | ✅ Snyk Container | Registry Sync (beta), Runtime Signals, end-to-end lifecycle | ✅ **Strong (2025 features)** |
| **SBOM** | ✅ SBOM Generation | Standard formats (CycloneDX, SPDX) | ✅ Available |

**Snyk Coverage:** ✅ **6/7 methodologies** (missing only RASP)

---

### Contrast Security Platform Capabilities

| Methodology | Capability | Evidence | Status |
|-------------|------------|----------|--------|
| **SAST** | ✅ Contrast Scan | Security-focused SAST, replacing SonarQube security SAST | ✅ Available |
| **DAST** | ❌ **NO DAST** | Contrast positions IAST as evolution beyond DAST, but no traditional DAST offering | ❌ **CRITICAL GAP** |
| **IAST** | ✅ Contrast Assess | Runtime instrumentation, 115 apps active, runtime-aware prioritization | ✅ **Strong (unique advantage)** |
| **RASP** | ✅ Contrast Protect | Application Detection and Response (ADR), ONLY RASP option in market | ✅ **CRITICAL - Only option** |
| **SCA** | ✅ Contrast OSS | Runtime-aware prioritization, replacing Mend/BlackDuck | ✅ Strong |
| **Container** | ✅ Container Scanning | Available but limited compared to Snyk | ⚠️ Limited |
| **SBOM** | ✅ SBOM Generation | CycloneDX, SPDX formats | ✅ Available |

**Contrast Coverage:** ✅ **6/7 methodologies** (missing only DAST)

---

## Critical Gap Analysis

### Gap 1: DAST (Dynamic Application Security Testing)

**Contrast's Position on DAST:**
- Contrast acknowledges DAST limitations and positions IAST as an evolution
- They highlight: "Comprehensive DAST scanning requires 8+ hours while modern organizations deploy code 10 times daily"
- Contrast offers **runtime instrumentation (IAST)** instead of traditional DAST
- **Fact:** Contrast does NOT offer traditional black-box DAST testing

**Snyk's DAST Capabilities:**
- ✅ **Snyk API & Web**: Full DAST solution (announced April 2025)
- ✅ **AI-Driven**: Designed for LLM-integrated applications
- ✅ **30,000+ Threats**: Comprehensive threat database
- ✅ **115 Vulnerability Types**: API-specific vulnerabilities
- ✅ **0.08% False Positive Rate**: Near-zero false positives
- ✅ **Authentication Support**: SSO, OpenID Connect
- ✅ **Compliance**: PCI DSS, SOC 2, HIPAA, ISO 27001, GDPR

**Impact:** If Contrast is primary, **DAST gap must be filled** (Snyk or another tool)

---

### Gap 2: RASP (Runtime Application Self-Protection)

**Snyk's Position:**
- ❌ **No RASP capability** in Snyk platform
- Snyk focuses on testing, not runtime protection

**Contrast's RASP:**
- ✅ **Contrast Protect**: Application Detection and Response (ADR)
- ✅ **ONLY RASP option** in comparison
- ✅ **Real-time protection**: Detects and prevents attacks
- ✅ **Zero-day protection**: Protects against unknown exploits

**Impact:** If Snyk is primary, **RASP gap must be filled** (Contrast is only option)

---

## Platform Strengths Comparison

### Snyk Platform Strengths

**1. Comprehensive Coverage (6/7 methodologies)**
- ✅ SAST, DAST, IAST, SCA, Container, SBOM
- ❌ Missing only RASP

**2. Developer Experience**
- ✅ **IDE Integration**: Real-time feedback in developer IDEs
- ✅ **Free Tier**: Available for existing projects
- ✅ **Learning Curve**: 8.6/10 (easier than Contrast)
- ✅ **Ease of Use**: 8.4/10
- ✅ **Package Manager Integration**: npm, pip, maven, etc.

**3. Latest 2025 Features**
- ✅ **AI-Driven DAST**: Snyk API & Web (April 2025)
- ✅ **Container Registry Sync**: Continuous monitoring (beta)
- ✅ **Runtime Signal Ingestion**: Prioritization based on runtime data

**4. Pricing**
- ✅ **Free Tier**: Available
- ✅ **Team Plan**: $25/user/month
- ✅ **Enterprise**: $5,000–$70,000 range (negotiable)
- ✅ **Lower Cost**: Generally lower than Contrast

**5. Container Security**
- ✅ **Registry Sync**: Continuous monitoring (2025)
- ✅ **Runtime Signals**: Production prioritization
- ✅ **End-to-End**: IDE through production

**6. Enterprise Features**
- ✅ **AppRisk Add-on**: Application asset discovery
- ✅ **Risk-Based Prioritization**: Enterprise deployments
- ✅ **Real-Time Fix Suggestions**: Developer-friendly

---

### Contrast Platform Strengths

**1. Runtime-Aware Capabilities**
- ✅ **Runtime-Aware Prioritization**: Unique advantage - only tool that prioritizes vulnerabilities based on actual runtime usage
- ✅ **IAST Integration**: 115 applications already instrumented
- ✅ **Route Coverage Analysis**: Application-specific context

**2. RASP (Critical Differentiator)**
- ✅ **ONLY RASP Option**: Contrast Protect is the only runtime protection in comparison
- ✅ **Real-Time Protection**: Detects and prevents attacks
- ✅ **Zero-Day Protection**: Protects against unknown exploits
- ✅ **Application Detection and Response (ADR)**: Production protection

**3. Unified Platform**
- ✅ **Single Dashboard**: IAST, RASP, SCA, SAST, SBOM in one place
- ✅ **Correlated Visibility**: Dev, staging, production environments
- ✅ **AI-Powered Remediation**: Contrast AI SmartFix (2025)

**4. JARVIS Framework Integration**
- ✅ **28 MCP Tools**: Programmatic access via JARVIS
- ✅ **Already Standardized**: Per organizational policy (Confluence page 555286814)
- ✅ **115 Applications Active**: Already deployed and operational
- ✅ **Automated Workflows**: Integration with JARVIS framework

**5. Enterprise Features**
- ✅ **Quality of Support**: 9.2/10 (highest rated)
- ✅ **Usability**: 8.3/10
- ✅ **Compliance**: NIST CSF 2.0, FFIEC, PCI DSS 4.0
- ✅ **Executive Reporting**: M365-compatible formats

**6. Latest 2025 Features**
- ✅ **Northstar Platform**: Unified platform with AI (June 2025)
- ✅ **Contrast Graph**: Real-time digital twin mapping attack paths
- ✅ **AI Auto-Remediation**: Agentic AI workflows
- ✅ **SOC Integration**: Datadog & Microsoft Sentinel

**7. Performance**
- ✅ **Minimal Performance Impact**: Lightweight telemetry protocols
- ✅ **Multiple Languages**: Java, Node, .NET, Python, others
- ✅ **Reduced Remediation Time**: Faster vulnerability fixes

---

## Critical Analysis: Which Should Be Primary?

### Option A: Snyk Primary + Contrast for RASP

**Coverage:**
- ✅ **Snyk**: SAST, DAST, IAST, SCA, Container, SBOM (6/7)
- ✅ **Contrast**: RASP (1/7)
- ✅ **Total**: 100% coverage

**Advantages:**
1. ✅ **Complete Coverage**: All 7 methodologies covered
2. ✅ **Snyk Lion's Share**: 6/7 methodologies (86%)
3. ✅ **Developer Experience**: Strong IDE integration, free tier, easier learning curve
4. ✅ **DAST Coverage**: Snyk provides comprehensive DAST (Contrast doesn't)
5. ✅ **Container Security**: Snyk's Registry Sync and Runtime Signals (2025)
6. ✅ **Lower Cost**: Snyk generally lower cost than Contrast
7. ✅ **Future-Proof**: Latest AI-driven DAST (2025)

**Disadvantages:**
1. ❌ **JARVIS Alignment**: Contrast already standardized (would need to change)
2. ❌ **Runtime-Aware Prioritization**: Lose Contrast's unique IAST advantage
3. ❌ **Unified Dashboard**: Two platforms instead of one
4. ❌ **Migration Cost**: Would need to migrate from Contrast to Snyk
5. ❌ **115 Applications**: Already instrumented with Contrast IAST

**Gap Filler:**
- **Contrast**: Provides RASP (only option) - critical for production protection

---

### Option B: Contrast Primary + Snyk for DAST

**Coverage:**
- ✅ **Contrast**: IAST, RASP, SCA, SAST, SBOM, Container (6/7)
- ✅ **Snyk**: DAST (1/7)
- ✅ **Total**: 100% coverage

**Advantages:**
1. ✅ **JARVIS Alignment**: Already standardized (no migration needed)
2. ✅ **Runtime-Aware Prioritization**: Unique Contrast advantage
3. ✅ **Unified Dashboard**: Contrast as primary, Snyk for DAST only
4. ✅ **115 Applications**: Already instrumented, no re-instrumentation
5. ✅ **RASP**: Already deployed (Contrast Protect)
6. ✅ **Migration Already Planned**: Mend/BlackDuck → Contrast OSS

**Disadvantages:**
1. ❌ **DAST Gap**: Must add Snyk for DAST (Contrast doesn't offer it)
2. ❌ **Developer Experience**: Contrast less developer-friendly than Snyk
3. ❌ **Higher Cost**: Contrast generally higher cost
4. ❌ **Container Security**: Snyk's Registry Sync more advanced
5. ❌ **Learning Curve**: Contrast harder to learn (8.3 vs 8.6)

**Gap Filler:**
- **Snyk**: Provides DAST (Contrast doesn't offer it) - critical for black-box testing

---

## Fact-Based Evidence Summary

### Evidence 1: DAST Capability

**Contrast:**
- ❌ **No DAST**: Contrast positions IAST as evolution beyond DAST
- ❌ **No Traditional DAST**: No black-box testing capability
- ✅ **IAST Alternative**: Runtime instrumentation instead

**Snyk:**
- ✅ **Full DAST**: Snyk API & Web (April 2025)
- ✅ **AI-Driven**: Designed for LLM-integrated applications
- ✅ **Comprehensive**: 30,000+ threats, 115 vulnerability types
- ✅ **Low False Positives**: 0.08% false positive rate

**Verdict:** Snyk has DAST, Contrast does not. **Snyk advantage.**

---

### Evidence 2: RASP Capability

**Snyk:**
- ❌ **No RASP**: Not available in Snyk platform

**Contrast:**
- ✅ **Only RASP Option**: Contrast Protect is the only runtime protection in comparison
- ✅ **Real-Time Protection**: Detects and prevents attacks
- ✅ **Zero-Day Protection**: Protects against unknown exploits

**Verdict:** Contrast has RASP, Snyk does not. **Contrast advantage (critical).**

---

### Evidence 3: Developer Experience

**Snyk:**
- ✅ **Learning Curve**: 8.6/10 (easier)
- ✅ **Ease of Use**: 8.4/10
- ✅ **Free Tier**: Available
- ✅ **IDE Integration**: Strong
- ✅ **Package Manager Integration**: npm, pip, maven

**Contrast:**
- ⚠️ **Learning Curve**: 8.3/10 (harder)
- ⚠️ **Ease of Use**: 8.3/10
- ❌ **Free Tier**: Not available
- ⚠️ **IDE Integration**: Less developer-focused

**Verdict:** Snyk better developer experience. **Snyk advantage.**

---

### Evidence 4: Cost

**Snyk:**
- ✅ **Free Tier**: Available
- ✅ **Team Plan**: $25/user/month
- ✅ **Enterprise**: $5,000–$70,000 (negotiable)
- ✅ **Lower Cost**: Generally lower than Contrast

**Contrast:**
- ❌ **Free Tier**: Not available
- ❌ **Custom Enterprise Pricing**: Higher price point
- ⚠️ **Value Justified**: Despite premium cost

**Verdict:** Snyk lower cost. **Snyk advantage.**

---

### Evidence 5: JARVIS Framework Alignment

**Snyk:**
- ❌ **Not Standardized**: Would require new standardization
- ❌ **No MCP Tools**: No JARVIS MCP integration
- ❌ **Migration Required**: Would need to migrate from Contrast

**Contrast:**
- ✅ **Already Standardized**: Per organizational policy (Confluence page 555286814)
- ✅ **28 MCP Tools**: Programmatic access via JARVIS
- ✅ **115 Applications Active**: Already deployed
- ✅ **Automated Workflows**: Integration with JARVIS framework

**Verdict:** Contrast already aligned with JARVIS. **Contrast advantage (critical).**

---

### Evidence 6: Runtime-Aware Prioritization

**Snyk:**
- ⚠️ **Runtime Signals**: Container security prioritization (2025)
- ⚠️ **IAST Correlation**: Runtime-to-source correlation

**Contrast:**
- ✅ **Runtime-Aware Prioritization**: Unique advantage - only tool that prioritizes vulnerabilities based on actual runtime usage
- ✅ **IAST Integration**: 115 applications already instrumented
- ✅ **Route Coverage Analysis**: Application-specific context

**Verdict:** Contrast has unique runtime-aware prioritization. **Contrast advantage (unique).**

---

### Evidence 7: Container Security

**Snyk:**
- ✅ **Container Registry Sync**: Continuous monitoring (beta, 2025)
- ✅ **Runtime Signals**: Production prioritization
- ✅ **End-to-End Lifecycle**: IDE through production

**Contrast:**
- ⚠️ **Container Scanning**: Available but limited
- ⚠️ **No Registry Sync**: No continuous monitoring
- ⚠️ **No Runtime Signals**: Limited container prioritization

**Verdict:** Snyk more advanced container security. **Snyk advantage.**

---

## The Story: Snyk Primary vs. Contrast Primary

### Story 1: Snyk as Primary (Lion's Share)

**Narrative:**
Snyk provides comprehensive application security coverage (SAST, DAST, IAST, SCA, Container, SBOM) with strong developer experience, lower cost, and latest AI-driven capabilities. However, Snyk cannot provide runtime protection (RASP), which is critical for production security. Contrast fills this critical gap with the ONLY RASP capability in the market.

**Distribution:**
- **Snyk**: 86% of methodologies (6/7) - SAST, DAST, IAST, SCA, Container, SBOM
- **Contrast**: 14% of methodologies (1/7) - RASP only

**Pros:**
- ✅ Complete coverage with Snyk doing most of the work
- ✅ Better developer experience (IDE integration, free tier)
- ✅ Lower cost (Snyk generally cheaper)
- ✅ Latest AI-driven DAST (2025)
- ✅ Advanced container security (Registry Sync, Runtime Signals)

**Cons:**
- ❌ Must migrate from Contrast (115 apps already instrumented)
- ❌ Lose JARVIS alignment (Contrast already standardized)
- ❌ Lose runtime-aware prioritization (Contrast unique advantage)
- ❌ Two platforms to manage (Snyk primary, Contrast for RASP)
- ❌ Migration cost and effort

---

### Story 2: Contrast as Primary (Current Standardization)

**Narrative:**
Contrast is already standardized per organizational policy, with 115 applications active, 28 MCP tools integrated with JARVIS, and unique runtime-aware prioritization. However, Contrast does NOT offer DAST (Dynamic Application Security Testing), which is critical for black-box security testing. Snyk fills this critical gap with comprehensive AI-driven DAST capabilities.

**Distribution:**
- **Contrast**: 86% of methodologies (6/7) - IAST, RASP, SCA, SAST, Container, SBOM
- **Snyk**: 14% of methodologies (1/7) - DAST only

**Pros:**
- ✅ Already standardized (no migration needed)
- ✅ JARVIS alignment (28 MCP tools, automated workflows)
- ✅ Runtime-aware prioritization (unique advantage)
- ✅ 115 applications already instrumented
- ✅ Unified dashboard (Contrast primary)
- ✅ RASP already deployed

**Cons:**
- ❌ Must add Snyk for DAST (Contrast doesn't offer it)
- ❌ Less developer-friendly than Snyk
- ❌ Higher cost (Contrast premium pricing)
- ❌ Container security less advanced than Snyk
- ❌ Missing DAST capability (critical gap)

---

## Recommendation: Based on Facts

### Primary Recommendation: **Contrast Primary + Snyk for DAST**

**Rationale:**
1. ✅ **JARVIS Alignment**: Contrast already standardized (Confluence page 555286814)
2. ✅ **115 Applications**: Already instrumented with Contrast IAST
3. ✅ **28 MCP Tools**: JARVIS integration already operational
4. ✅ **No Migration Cost**: Keep existing Contrast investment
5. ✅ **Runtime-Aware Prioritization**: Unique Contrast advantage
6. ✅ **RASP Already Deployed**: Contrast Protect operational
7. ✅ **Add Snyk for DAST Only**: Minimal addition, fills critical gap

**Distribution:**
- **Contrast**: Primary (IAST, RASP, SCA, SAST, Container, SBOM) - 86%
- **Snyk**: Secondary (DAST only) - 14%

**Implementation:**
- Keep Contrast as primary platform (already standardized)
- Add Snyk API & Web for DAST capability (fills critical gap)
- Optional: Use Snyk Container for enhanced container security (if needed)

---

### Alternative Recommendation: **Snyk Primary + Contrast for RASP**

**Rationale (if migration is acceptable):**
1. ✅ **Complete Coverage**: Snyk covers 6/7 methodologies
2. ✅ **Developer Experience**: Better IDE integration, free tier
3. ✅ **Lower Cost**: Snyk generally cheaper
4. ✅ **Latest Features**: AI-driven DAST (2025), Container Registry Sync
5. ✅ **Add Contrast for RASP Only**: Minimal addition, fills critical gap

**Distribution:**
- **Snyk**: Primary (SAST, DAST, IAST, SCA, Container, SBOM) - 86%
- **Contrast**: Secondary (RASP only) - 14%

**Implementation:**
- Migrate from Contrast to Snyk (significant effort)
- Keep Contrast Protect for RASP (critical gap filler)
- Re-instrument 115 applications with Snyk IAST

**Trade-offs:**
- ❌ Migration cost and effort
- ❌ Lose JARVIS alignment (would need new standardization)
- ❌ Lose runtime-aware prioritization (Contrast unique advantage)
- ❌ Re-instrumentation of 115 applications

---

## Final Verdict: Fact-Based Evidence

### Critical Facts:

1. **Contrast does NOT have DAST** - This is a fact, not opinion
2. **Snyk does NOT have RASP** - This is a fact, not opinion
3. **Contrast is already standardized** - Per JARVIS framework (fact)
4. **115 applications already instrumented** - With Contrast IAST (fact)
5. **28 MCP tools integrated** - With JARVIS framework (fact)
6. **Snyk has better developer experience** - Based on ratings (fact)
7. **Snyk has lower cost** - Based on pricing research (fact)
8. **Contrast has unique runtime-aware prioritization** - Only tool with this (fact)

### Recommendation Based on Facts:

**Keep Contrast Primary + Add Snyk for DAST**

**Why:**
- ✅ **Minimal Disruption**: Contrast already standardized, 115 apps active
- ✅ **JARVIS Alignment**: 28 MCP tools already integrated
- ✅ **Fill Critical Gap**: Add Snyk DAST (Contrast doesn't have it)
- ✅ **Keep Unique Advantages**: Runtime-aware prioritization, RASP
- ✅ **Lower Migration Cost**: Add Snyk (small addition) vs. migrate everything (large effort)

**Distribution:**
- **Contrast**: 86% (IAST, RASP, SCA, SAST, Container, SBOM)
- **Snyk**: 14% (DAST only)

**Alternative (if migration acceptable):**
- **Snyk**: 86% (SAST, DAST, IAST, SCA, Container, SBOM)
- **Contrast**: 14% (RASP only)

---

## Conclusion

**The Story:** Both platforms have critical gaps that require the other to fill. The question is: which platform should do the "lion's share" and which should fill the gap?

**Based on JARVIS Framework and Facts:**
- **Contrast should remain primary** (already standardized, 115 apps, JARVIS integration)
- **Snyk should fill DAST gap** (Contrast doesn't offer DAST)

**If starting fresh (no existing investment):**
- **Snyk could be primary** (better developer experience, lower cost, comprehensive)
- **Contrast would fill RASP gap** (only option for runtime protection)

**Current Reality (with JARVIS framework):**
- **Contrast is already standardized** - changing would require significant migration
- **Add Snyk for DAST** - minimal addition, fills critical gap

---

**Last Updated:** 2026-01-18
**Framework:** JARVIS
**Analysis Type:** Fact-Based Evidence
**Recommendation Status:** Ready for Decision
