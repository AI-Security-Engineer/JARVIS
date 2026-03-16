# Homepage Performance Troubleshooting - Quick Reference

**Date:** 2026-01-09
**Purpose:** Quick reference for collecting and analyzing homepage performance data

---

## 🎯 Primary Data Sources

### 1. HAR Files (HTTP Archive) ⭐ MOST IMPORTANT

**What:** Complete browser network request log with timing

**How to Collect:**
1. Open Chrome DevTools (F12)
2. Go to Network tab
3. Clear network log
4. Navigate to homepage
5. Wait for page load
6. Right-click in Network tab → "Save all as HAR with content"

**How to Analyze:**
```bash
# Single file analysis
python3 Automation/analyze_har_performance.py homepage.har

# Compare Epoxy vs NXG
python3 Automation/analyze_har_performance.py epoxy.har --compare nxg.har --output comparison.json

# Save detailed results
python3 Automation/analyze_har_performance.py homepage.har --output results.json --top 20
```

**Answers:**
- ✅ Which calls are essential vs non-essential?
- ✅ What's the timing for essential calls only?
- ✅ What's the overhead from non-essential calls?
- ✅ Which requests are slowest?

---

### 2. Browser Performance API ⭐ CRITICAL

**What:** Precise timing for render milestones

**How to Collect:**
Add to homepage JavaScript (or inject via synthetic monitoring):

```javascript
// Mark critical points
performance.mark('accountSummaryStart');
performance.mark('accountSummaryDataReceived');
performance.mark('accountSummaryRendered');
performance.mark('accountSummaryVisible');

// Measure
performance.measure('accountSummaryTotal', 'accountSummaryStart', 'accountSummaryVisible');

// Export data
const perfData = {
  navigation: performance.getEntriesByType('navigation')[0],
  resources: performance.getEntriesByType('resource'),
  paint: performance.getEntriesByType('paint'),
  marks: performance.getEntriesByType('mark'),
  measures: performance.getEntriesByType('measure')
};

// Send to logging endpoint
console.log(JSON.stringify(perfData, null, 2));
```

**Key Metrics:**
- `firstPaint` - First pixel painted
- `firstContentfulPaint` - First content visible
- `domContentLoaded` - DOM ready
- `loadEventEnd` - All resources loaded
- Custom marks for account summary

**Answers:**
- ✅ When does account summary actually render?
- ✅ What's the time from navigation to account summary visible?
- ✅ What's the difference between network idle and render?

---

## 📊 Data Collection Checklist

### Immediate (This Week)
- [ ] Collect 10-20 HAR files from synthetic monitoring
- [ ] Collect HAR files for both Epoxy and NXG
- [ ] Add performance marks to homepage JavaScript
- [ ] Enable detailed application logging for account summary API

### Short-term (Next Week)
- [ ] Build performance API data collector
- [ ] Create network request classifier
- [ ] Set up automated HAR analysis pipeline
- [ ] Define "account summary" scope with Product

---

## 🔍 Key Questions to Answer

### 1. Are we timing based on network idle?
**Method:** Compare `loadEventEnd` (network idle) with `accountSummaryVisible` (performance mark)

**Expected:** If network idle includes non-essential calls, there will be a gap

### 2. Which calls are essential for account summary?
**Method:**
- Analyze HAR file with `analyze_har_performance.py`
- Review essential requests list
- Validate with Product team

**Expected:** Account API, balance API, MX (if included), critical CSS/JS

### 3. What's the actual account summary render time?
**Method:**
- Use performance marks: `accountSummaryVisible - navigationStart`
- Filter HAR to essential calls only
- Calculate total time for essential calls

**Expected:** Should be less than total page load time

### 4. What's the overhead from non-essential calls?
**Method:**
- HAR analysis shows non-essential total time
- Compare with essential total time
- Calculate percentage overhead

**Expected:** May be significant (several seconds)

---

## 🛠️ Tools & Scripts

### HAR Analyzer
**Location:** `Automation/analyze_har_performance.py`

**Features:**
- Classifies requests (essential/non-essential/unknown)
- Calculates timing statistics
- Compares two HAR files
- Exports JSON results

**Usage:**
```bash
python3 Automation/analyze_har_performance.py <har_file> [options]
```

### Performance API Collector
**Status:** To be built

**Purpose:** Collect and aggregate Performance API data from browser

---

## 📋 Product Definition Required

**Before analysis, Product must answer:**

1. **What is "Account Summary"?**
   - What data must be visible?
   - What components are included?

2. **What's Included?**
   - ✅ MX data? (might be included)
   - ❌ PromoSuite? (no promosuite)
   - ❓ Other third-party data?

3. **What's the Target?**
   - Time to first paint?
   - Time to interactive?
   - Time to complete data?

4. **What's Measurable?**
   - Visual render?
   - Data availability?
   - User interaction capability?

---

## 📈 Expected Analysis Output

### Network Request Classification
- Essential requests: X requests, Y ms total
- Non-essential requests: X requests, Y ms total
- Unknown requests: X requests (needs review)

### Account Summary Performance
- True render time: X ms
- Component breakdown: [list]
- Comparison Epoxy vs NXG: [differences]

### Optimization Opportunities
- Remove/defer non-essential calls: Save X ms
- Optimize essential calls: Save Y ms
- Target: 3-5s account summary render time

---

## 🔗 Related Documents

- **Full Recommendations:** `Work/knowledge/homepage-performance-troubleshooting-logs.md`
- **HAR Analyzer Script:** `Automation/analyze_har_performance.py`

---

**Quick Start:**
1. Collect HAR files from synthetic monitoring
2. Run `analyze_har_performance.py` on HAR files
3. Add performance marks to homepage
4. Compare results with Product definition of "account summary"
