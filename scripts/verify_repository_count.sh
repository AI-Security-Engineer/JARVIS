#!/bin/bash
# Quick repository count verification using GitHub CLI

echo "🔍 Verifying current repository count..."
echo "   Previous scan: December 30, 2025 (9,018 repositories)"
echo "   Current date: $(date -Iseconds)"
echo ""

# Check if gh CLI is available
if ! command -v gh &> /dev/null; then
    echo "❌ Error: GitHub CLI (gh) not found"
    exit 1
fi

# Check authentication
if ! gh auth status &> /dev/null; then
    echo "❌ Error: Not authenticated with GitHub CLI"
    echo "   Run: gh auth login"
    exit 1
fi

echo "📊 Checking repository counts per organization..."
echo ""

# List of organizations from the inventory
orgs=(
    "candescent-mulesoft"
    "dfh-corp-it"
    "dfh-digital-insight"
    "dfh-swt-banking-DRYRUN"
    "dfh-swt-sre-DRYRUN"
    "dfh-it-cio"
    "dfh-swt-ett"
    "dfh-swt-appsec"
    "dfh-swt-sit"
    "dfh-swt-banking-CLEAN-DRYRUN"
    "dfh-swt-banking-CLEAN-RUN"
    "dfh-swt-sre-dryrun2"
    "dfh-swt-sre-dryrun3"
    "dfh-swt-banking"
    "dfh-swt-sre"
    "dfh-ciso2"
    "dfh-candescent-ui"
    "dfh-swt-banking-misc"
    "IT-Infrastructure-and-InfoSec"
    "dfh-sre"
    "dfh-ps-banking"
    "dfh-ps-automation"
    "dfh-admin-experience"
    "dfh-sales-onboarding"
    "dfh-itce"
    "dfh-itai"
)

total_repos=0
org_counts=()

for org in "${orgs[@]}"; do
    # Get repository count for organization
    count=$(gh api "orgs/${org}/repos?type=all&per_page=1" --jq 'length' 2>/dev/null || echo "0")

    # If that doesn't work, try getting total count from pagination
    if [ "$count" = "0" ] || [ "$count" = "null" ]; then
        # Try alternative method
        count=$(gh api "orgs/${org}/repos?type=all" --paginate --jq 'length' 2>/dev/null || echo "0")
    fi

    if [ "$count" != "0" ] && [ "$count" != "null" ]; then
        echo "   ✅ ${org}: ${count} repositories"
        total_repos=$((total_repos + count))
        org_counts+=("${org}:${count}")
    else
        echo "   ⚠️  ${org}: Unable to get count (may not exist or no access)"
    fi
done

echo ""
echo "📊 Summary:"
echo "   Current Total: ${total_repos} repositories"
echo "   Previous Count: 9,018 repositories"
difference=$((total_repos - 9018))

if [ $difference -gt 0 ]; then
    echo "   Difference: +${difference} (new repositories detected)"
    echo ""
    echo "⚠️  WARNING: Repository count has increased!"
    echo "   ${difference} new repositories have been added since December 30, 2025"
elif [ $difference -lt 0 ]; then
    echo "   Difference: ${difference} (repositories removed/archived)"
    echo ""
    echo "⚠️  WARNING: Repository count has decreased!"
    echo "   $((difference * -1)) repositories have been removed or archived"
else
    echo "   Difference: 0"
    echo ""
    echo "✅ Repository count matches previous scan"
fi

echo ""
echo "💡 Note: This is a quick count check. For full details, run:"
echo "   python3 Projects/GitHub-Organization-Security/scripts/discover-all-repositories-enterprise.py"
