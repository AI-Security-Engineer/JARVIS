# Homepage Performance Troubleshooting - Log Recommendations

**Date:** 2026-01-09
**Context:** Bank reporting latency issues - need to identify essential vs non-essential network calls for account summary rendering
**Status:** Recommendations

---

## Problem Statement

**Bank Claims:**
- Historical: 3-5s latency (unverified)
- Post-rollout: 20-45s load times
- After October improvements: 7-12s
- Target: Return to 3-5s / "equal to epoxy"

**Current Synthetic Monitoring Data:**
- P50: 15.3s → 10.2s (33% improvement)
- P75: 18.5s → 12.8s (30.8% improvement)
- Epoxy baseline: P50 7.2s, P75 8.2s
- NXG baseline: P50 6.9s, P75 10.2s

**Key Questions:**
1. Are we timing based on network idle (including non-essential calls)?
2. Which calls are essential for account summary rendering?
3. What is the actual time to render account summary vs total page load?
4. What should "account summary" include (MX? PromoSuite?)?

---

## Recommended Logs & Data Sources

### 1. **Browser DevTools Network Logs (HAR Files)** ⭐ PRIMARY

**What to Collect:**
- **HAR (HTTP Archive) files** from Chrome DevTools Network tab
- Export during synthetic monitoring runs
- Capture both Epoxy and NXG for comparison

**Why This is Critical:**
- Shows ALL network requests with precise timing
- Waterfall visualization shows blocking vs parallel requests
- Identifies which requests are render-blocking
- Shows request/response headers, payload sizes
- Can filter by request type (XHR, Fetch, Script, Image, etc.)

**Key Metrics to Extract:**
- `waitTime` (time to first byte)
- `receiveTime` (download time)
- `blockedTime` (DNS/connection setup)
- `sendTime` (request transmission)
- Request priority (High, Medium, Low)
- Initiator chain (what triggered each request)

**Analysis Questions Answered:**
- ✅ Which calls are blocking account summary render?
- ✅ Which calls happen after account summary is visible?
- ✅ What's the actual time to render account summary?
- ✅ Which calls are non-essential (SEO, promos, analytics)?

**How to Collect:**
```javascript
// In browser console during synthetic test:
// 1. Open DevTools → Network tab
// 2. Clear network log
// 3. Navigate to homepage
// 4. Wait for page load
// 5. Right-click in Network tab → "Save all as HAR with content"
```

---

### 2. **Browser Performance API Data** ⭐ PRIMARY

**What to Collect:**
- **Navigation Timing API** data
- **Resource Timing API** data
- **Paint Timing API** data
- **Performance Observer** data

**Why This is Critical:**
- Provides precise timing for render milestones
- Shows when account summary actually becomes visible
- Separates network time from render time
- Identifies layout shifts and paint events

**Key Metrics:**
```javascript
// Navigation Timing
- navigationStart
- domContentLoadedEventEnd
- loadEventEnd
- domInteractive

// Resource Timing (per resource)
- fetchStart
- responseStart
- responseEnd
- domContentLoadedEventStart

// Paint Timing
- firstPaint
- firstContentfulPaint
- firstMeaningfulPaint (if available)

// Custom Marks
- accountSummaryStart
- accountSummaryEnd
- accountSummaryVisible
```

**Analysis Questions Answered:**
- ✅ When does account summary actually render?
- ✅ What's the time from navigation start to account summary visible?
- ✅ Which resources block account summary rendering?
- ✅ What's the difference between network idle and account summary render?

**How to Collect:**
```javascript
// Add to homepage JavaScript (or inject via synthetic monitoring):
const perfData = {
  navigation: performance.getEntriesByType('navigation')[0],
  resources: performance.getEntriesByType('resource'),
  paint: performance.getEntriesByType('paint'),
  marks: performance.getEntriesByType('mark'),
  measures: performance.getEntriesByType('measure')
};

// Send to analytics/logging endpoint
```

---

### 3. **Application Performance Monitoring (APM) Logs**

**What to Collect:**
- Server-side request timing
- Database query timing
- API endpoint response times
- Backend processing time for account summary data

**Why This is Important:**
- Shows server-side bottlenecks
- Identifies slow database queries
- Shows API response times
- Correlates with browser-side timing

**Key Metrics:**
- Account summary API endpoint response time
- Database query execution time
- Cache hit/miss rates
- Server CPU/memory during request processing

**Analysis Questions Answered:**
- ✅ Is the delay in network or server processing?
- ✅ Which backend calls are slow?
- ✅ Are we hitting database or cache issues?

**Tools:**
- New Relic, Datadog, AppDynamics
- Custom application logs with timing
- Database slow query logs

---

### 4. **Real User Monitoring (RUM) Data**

**What to Collect:**
- Actual user session data (if available)
- Browser performance metrics from real users
- Geographic distribution of latency
- Device/browser-specific performance

**Why This is Valuable:**
- Validates synthetic monitoring accuracy
- Shows real-world performance
- Identifies user-specific issues
- Provides statistical distribution

**Analysis Questions Answered:**
- ✅ Do real users experience the same latency?
- ✅ Is synthetic monitoring representative?
- ✅ Are there geographic or device-specific issues?

---

### 5. **Web Server Access Logs**

**What to Collect:**
- Nginx/Apache access logs with timing
- Request/response headers
- Status codes
- Response sizes

**Why This Helps:**
- Shows server-side request patterns
- Identifies slow endpoints
- Shows error rates
- Correlates with browser timing

**Key Fields:**
```
$request_time (Nginx)
$upstream_response_time
$bytes_sent
$status
```

**Analysis Questions Answered:**
- ✅ Which endpoints are slow?
- ✅ Are there server-side errors?
- ✅ What's the server processing time?

---

### 6. **Application Logs (Structured JSON)**

**What to Collect:**
- Account summary API call logs
- Component render logs
- Data fetch logs
- Error logs

**Why This is Important:**
- Shows application-level timing
- Identifies component-level bottlenecks
- Shows data dependencies
- Tracks errors that might affect performance

**Key Log Fields:**
```json
{
  "timestamp": "2026-01-09T10:00:00Z",
  "component": "AccountSummary",
  "action": "fetchData",
  "duration_ms": 1234,
  "endpoint": "/api/account/summary",
  "cache_hit": false,
  "dependencies": ["MX", "AccountBalance", "RecentTransactions"]
}
```

**Analysis Questions Answered:**
- ✅ Which components are slow?
- ✅ What data dependencies exist?
- ✅ Are we hitting cache or making fresh calls?

---

### 7. **CDN/Edge Logs**

**What to Collect:**
- CDN cache hit/miss rates
- Edge server response times
- Geographic routing data
- Asset delivery timing

**Why This Matters:**
- Shows if static assets are slow
- Identifies CDN issues
- Shows cache effectiveness
- Geographic latency impact

**Analysis Questions Answered:**
- ✅ Are static assets slow?
- ✅ Is CDN caching working?
- ✅ Geographic latency impact?

---

## Data Collection Strategy

### Phase 1: Immediate Collection (This Week)

1. **HAR Files from Synthetic Monitoring**
   - Collect 10-20 HAR files from synthetic tests
   - Both Epoxy and NXG for comparison
   - During peak hours (3hr window)

2. **Performance API Data**
   - Add performance marks to homepage JavaScript
   - Mark account summary render start/end
   - Export performance data to logs

3. **Application Logs**
   - Enable detailed timing logs for account summary API
   - Log component render times
   - Track data dependencies

### Phase 2: Enhanced Instrumentation (Next Week)

1. **Custom Performance Marks**
   ```javascript
   // Mark critical render points
   performance.mark('accountSummaryStart');
   performance.mark('accountSummaryDataReceived');
   performance.mark('accountSummaryRendered');
   performance.mark('accountSummaryVisible');

   // Measure time between marks
   performance.measure('accountSummaryTotal', 'accountSummaryStart', 'accountSummaryVisible');
   ```

2. **Resource Classification**
   - Tag resources as "essential" vs "non-essential"
   - Mark account summary dependencies
   - Identify SEO, promo, analytics calls

3. **Backend Timing**
   - Add detailed timing to account summary API
   - Log database query times
   - Track cache performance

---

## Analysis Framework

### Step 1: Identify Essential vs Non-Essential Calls

**Essential Calls (Account Summary):**
- Account balance API
- Account summary API
- MX data (if included in account summary)
- Authentication/authorization calls
- Critical CSS/JavaScript for account summary

**Non-Essential Calls (Red Herrings):**
- SEO JavaScript
- PromoSuite/promotional content
- Analytics/tracking scripts
- Social media widgets
- Third-party advertising
- Non-critical images
- Lazy-loaded content

### Step 2: Calculate True Account Summary Render Time

**Method:**
1. Identify account summary render start (performance mark)
2. Identify account summary visible (paint timing)
3. Filter network requests to only essential calls
4. Calculate time from navigation start to account summary visible
5. Compare with total page load time

**Formula:**
```
Account Summary Render Time = accountSummaryVisible - navigationStart
Total Page Load Time = loadEventEnd - navigationStart
Overhead = Total Page Load Time - Account Summary Render Time
```

### Step 3: Compare Epoxy vs NXG

**Metrics to Compare:**
- Account summary render time (Epoxy vs NXG)
- Essential call count (Epoxy vs NXG)
- Essential call total time (Epoxy vs NXG)
- Non-essential call overhead (Epoxy vs NXG)

---

## Recommended Tools & Scripts

### 1. HAR Analyzer Script

**Purpose:** Parse HAR files and identify essential vs non-essential calls

**Features:**
- Filter requests by URL pattern
- Classify requests (essential, non-essential, unknown)
- Calculate timing for essential calls only
- Generate comparison reports (Epoxy vs NXG)

### 2. Performance API Collector

**Purpose:** Collect and aggregate Performance API data

**Features:**
- Extract navigation timing
- Extract resource timing
- Extract paint timing
- Calculate custom measures
- Export to structured logs

### 3. Network Request Classifier

**Purpose:** Automatically classify network requests

**Features:**
- Pattern matching for known services (MX, PromoSuite, SEO, etc.)
- Machine learning classification (optional)
- Manual override capability
- Export classification rules

---

## Product Definition Required

**Before analysis, Product must define:**

1. **What is "Account Summary"?**
   - What data must be visible?
   - What components are included?
   - What's the minimum viable render?

2. **What's Included?**
   - ✅ MX data? (user mentioned "might be included")
   - ❌ PromoSuite? (user mentioned "no promosuite")
   - ❓ Other third-party data?

3. **What's the User Experience Target?**
   - Time to first paint of account summary?
   - Time to interactive account summary?
   - Time to complete account summary data?

4. **What's Measurable?**
   - Visual render (paint timing)?
   - Data availability (API response)?
   - User interaction capability (interactive timing)?

---

## Expected Outcomes

### Questions Answered:

1. ✅ **Are we timing based on network idle?**
   - Yes/No with evidence from HAR files
   - Show difference between network idle and account summary render

2. ✅ **Which calls are essential for account summary?**
   - List of essential API calls
   - List of essential static resources
   - Classification of all network requests

3. ✅ **What's the actual account summary render time?**
   - Time from navigation start to account summary visible
   - Breakdown by component
   - Comparison with total page load

4. ✅ **What's the overhead from non-essential calls?**
   - Time spent on non-essential calls
   - Impact on total page load
   - Optimization opportunities

### Deliverables:

1. **Network Request Classification Report**
   - All requests categorized (essential/non-essential)
   - Timing breakdown
   - Recommendations for optimization

2. **Account Summary Performance Analysis**
   - True render time
   - Component-level breakdown
   - Comparison Epoxy vs NXG

3. **Optimization Recommendations**
   - Remove/defer non-essential calls
   - Optimize essential calls
   - Target: 3-5s account summary render time

---

## Next Steps

1. **Immediate (This Week):**
   - Collect HAR files from synthetic monitoring
   - Add performance marks to homepage
   - Enable detailed application logging

2. **Short-term (Next Week):**
   - Build HAR analyzer script
   - Build performance API collector
   - Create network request classifier

3. **Product Alignment:**
   - Define "account summary" scope
   - Define measurable user experience
   - Agree on optimization targets

4. **Analysis:**
   - Analyze collected data
   - Generate comparison reports
   - Provide optimization recommendations

---

## Notes

- **PCAP files** are overkill for this - HAR files provide better visibility into browser-level timing
- **JSON/YAML** are good for structured logging but not primary data sources
- **SAML** is authentication protocol, not relevant for performance analysis
- **Focus on HAR + Performance API** as primary data sources
- **Application logs** for server-side correlation
- **RUM data** for validation (if available)

---

**Document Status:** Recommendations Complete
**Next Action:** Collect HAR files and Performance API data from synthetic monitoring
