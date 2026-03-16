#!/usr/bin/env python3
"""
Validate and Enhance Confluence Pages

This script:
1. Validates generated Confluence pages
2. Adds vendor/application hyperlinks
3. Extracts names that need email lookup
4. Prepares pages for publication

Uses existing JARVIS tools:
- ConfluenceSyncEngine for content generation
- jarvis_slack_get_user_info for email lookup (via MCP)

Author: JARVIS Framework
Date: 2026-01-15
Compliance: NIST CSF 2.0, FFIEC
"""

import json
import logging
import re
from pathlib import Path
from typing import Dict, List, Set, Tuple
from datetime import datetime

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Paths
JARVIS_ROOT = Path(__file__).parent.parent
PAGES_DIR = JARVIS_ROOT / "data" / "confluence_pages"
OUTPUT_DIR = JARVIS_ROOT / "data" / "confluence_pages_enhanced"

# Vendor/Application Hyperlinks
VENDOR_LINKS = {
    # Development Platforms
    "GitHub": "https://github.com",
    "GitLab": "https://gitlab.com",
    "Azure DevOps": "https://dev.azure.com",
    "GCP": "https://cloud.google.com",
    "Google Cloud Platform": "https://cloud.google.com",
    "BitBucket": "https://bitbucket.org",
    "Terafina": "https://bitbucket.org/terafina/workspace/overview/",

    # Security Tools
    "Contrast Security": "https://www.contrastsecurity.com",
    "Contrast": "https://www.contrastsecurity.com",
    "Mend": "https://www.mend.io",
    "BlackDuck": "https://www.blackduck.com",
    "JFrog": "https://jfrog.com",
    "SonarQube": "https://www.sonarsource.com/products/sonarqube/",
    "IriusRisk": "https://www.iriusrisk.com",

    # AI Tools
    "Cursor AI": "https://cursor.com",
    "Cursor": "https://cursor.com",
    "GitHub Copilot": "https://github.com/features/copilot",

    # Cloud Providers
    "AWS": "https://aws.amazon.com",
    "Azure": "https://azure.microsoft.com",

    # Other Tools
    "Terraform": "https://www.terraform.io",
    "CloudFormation": "https://aws.amazon.com/cloudformation/",
    "Ansible": "https://www.ansible.com",
    "Docker": "https://www.docker.com",
    "Kubernetes": "https://kubernetes.io",
    "Vault": "https://www.vaultproject.io",
    "Trivy": "https://trivy.dev",
    "Checkov": "https://www.checkov.io",

    # Frameworks
    "NIST CSF": "https://www.nist.gov/cyberframework",
    "NIST AI RMF": "https://www.nist.gov/itl/ai-risk-management-framework",
    "PCI DSS": "https://www.pcisecuritystandards.org",
    "OWASP": "https://owasp.org",
    "FFIEC": "https://www.ffiec.gov",
}


def extract_names_from_page(content: str) -> Set[str]:
    """
    Extract role/position names that need email lookup.

    Returns names like "CISO", "Security Manager", etc. that are marked as TBD.
    """
    names = set()

    # Pattern 1: "Role: TBD" format
    role_pattern = r'\*\s*([A-Z][A-Za-z\s]+):\*\s*TBD'
    matches = re.findall(role_pattern, content)
    names.update(matches)

    # Pattern 2: Table cells with TBD
    table_pattern = r'\|\s*([A-Z][A-Za-z\s]+)\s*\|\s*TBD'
    matches = re.findall(table_pattern, content)
    names.update(matches)

    # Pattern 3: "Contact: TBD" format
    contact_pattern = r'([A-Z][A-Za-z\s]+)\s+Contact:\s*TBD'
    matches = re.findall(contact_pattern, content)
    names.update(matches)

    # Clean up names
    cleaned_names = set()
    for name in names:
        name = name.strip()
        if name and len(name) > 2:  # Filter out short strings
            cleaned_names.add(name)

    return cleaned_names


def add_hyperlinks_to_content(content: str) -> Tuple[str, List[str]]:
    """
    Add hyperlinks to vendor/application names in Confluence content.

    Returns:
        Tuple of (enhanced_content, list_of_added_links)
    """
    enhanced_content = content
    added_links = []

    for vendor, url in VENDOR_LINKS.items():
        # Create Confluence link format: [Vendor Name|URL]
        # But only if the vendor name is not already a link

        # Pattern: Match vendor name not already in a link
        # Avoid matching if already in [text|url] or [text] format
        pattern = r'(?<!\[)(?<!\|)\b' + re.escape(vendor) + r'\b(?!\])'

        # Check if pattern exists in content
        if re.search(pattern, enhanced_content):
            # Replace with Confluence link format
            confluence_link = f'[{vendor}|{url}]'
            enhanced_content = re.sub(pattern, confluence_link, enhanced_content)
            added_links.append(f"{vendor} -> {url}")
            logger.info(f"  Added hyperlink: {vendor} -> {url}")

    return enhanced_content, added_links


def validate_page(page_data: Dict) -> List[str]:
    """
    Validate Confluence page content.

    Returns list of validation issues (empty if valid).
    """
    issues = []

    # Check required fields
    if "space_key" not in page_data:
        issues.append("Missing space_key")
    if "title" not in page_data:
        issues.append("Missing title")
    if "content" not in page_data:
        issues.append("Missing content")

    content = page_data.get("content", "")

    # Check for system of record declaration
    if "JARVIS is the system of record" not in content:
        issues.append("Missing system of record declaration")

    # Check for read-only references
    if "read-only" not in content.lower() and "read only" not in content.lower():
        issues.append("Missing read-only reference language")

    # Check for evidence storage warning
    if "evidence" in content.lower():
        if "NEVER stores evidence" not in content and "NOT storing evidence" not in content:
            logger.warning("  ⚠️ Page mentions evidence but may not have clear storage warning")

    return issues


def process_page(page_file: Path) -> Dict:
    """Process a single Confluence page."""
    logger.info(f"\n📄 Processing: {page_file.name}")

    # Load page
    with open(page_file, 'r', encoding='utf-8') as f:
        page_data = json.load(f)

    title = page_data.get("title", "Unknown")
    content = page_data.get("content", "")

    # Validate page
    logger.info(f"  Validating page: {title}")
    issues = validate_page(page_data)
    if issues:
        logger.warning("  ⚠️ Validation issues found:")
        for issue in issues:
            logger.warning(f"    - {issue}")
    else:
        logger.info("  ✅ Validation passed")

    # Extract names that need email lookup
    logger.info("  Extracting names for email lookup...")
    names = extract_names_from_page(content)
    if names:
        logger.info(f"  Found {len(names)} names that need email lookup:")
        for name in sorted(names):
            logger.info(f"    - {name}")
    else:
        logger.info("  No names requiring email lookup")

    # Add hyperlinks
    logger.info("  Adding vendor/application hyperlinks...")
    enhanced_content, added_links = add_hyperlinks_to_content(content)
    if added_links:
        logger.info(f"  Added {len(added_links)} hyperlinks")
    else:
        logger.info("  No hyperlinks added (may already exist)")

    # Create enhanced page data
    enhanced_page = page_data.copy()
    enhanced_page["content"] = enhanced_content
    enhanced_page["_metadata"] = {
        "validation_issues": issues,
        "names_for_lookup": list(names),
        "hyperlinks_added": added_links,
        "enhanced_at": datetime.utcnow().isoformat() + 'Z'
    }

    return enhanced_page


def main():
    """Main execution function."""
    logger.info("=" * 80)
    logger.info("Confluence Pages Validation & Enhancement")
    logger.info("=" * 80)

    # Create output directory
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # Get all page files
    page_files = list(PAGES_DIR.glob("*.json"))
    logger.info(f"\nFound {len(page_files)} pages to process")

    # Process each page
    enhanced_pages = []
    all_names_for_lookup = set()
    all_hyperlinks = []
    all_issues = []

    for page_file in sorted(page_files):
        enhanced_page = process_page(page_file)
        enhanced_pages.append(enhanced_page)

        # Collect names for lookup
        metadata = enhanced_page.get("_metadata", {})
        all_names_for_lookup.update(metadata.get("names_for_lookup", []))
        all_hyperlinks.extend(metadata.get("hyperlinks_added", []))
        all_issues.extend(metadata.get("validation_issues", []))

        # Save enhanced page
        output_file = OUTPUT_DIR / page_file.name
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(enhanced_page, f, indent=2, ensure_ascii=False)
        logger.info(f"  💾 Saved to: {output_file}")

    # Generate summary report
    logger.info("\n" + "=" * 80)
    logger.info("Enhancement Summary")
    logger.info("=" * 80)

    logger.info(f"\n📊 Pages Processed: {len(enhanced_pages)}")
    logger.info(f"📊 Total Hyperlinks Added: {len(set(all_hyperlinks))}")
    logger.info(f"📊 Names Requiring Email Lookup: {len(all_names_for_lookup)}")
    logger.info(f"📊 Validation Issues: {len(all_issues)}")

    # Names for email lookup
    if all_names_for_lookup:
        logger.info("\n📋 Names Requiring Email Lookup:")
        logger.info("   (Use jarvis_slack_get_user_info MCP tool to lookup emails)")
        for name in sorted(all_names_for_lookup):
            logger.info(f"   - {name}")

        # Save names to file
        names_file = OUTPUT_DIR / "names_for_email_lookup.txt"
        with open(names_file, 'w', encoding='utf-8') as f:
            f.write("Names Requiring Email Lookup\n")
            f.write("=" * 50 + "\n\n")
            f.write("Use jarvis_slack_get_user_info MCP tool to lookup emails:\n\n")
            for name in sorted(all_names_for_lookup):
                f.write(f"- {name}\n")
        logger.info(f"\n💾 Names saved to: {names_file}")

    # Validation issues
    if all_issues:
        logger.info("\n⚠️ Validation Issues Found:")
        for issue in set(all_issues):
            logger.info(f"   - {issue}")
    else:
        logger.info("\n✅ All pages passed validation!")

    # Hyperlinks summary
    if all_hyperlinks:
        logger.info("\n🔗 Hyperlinks Added:")
        for link in sorted(set(all_hyperlinks)):
            logger.info(f"   - {link}")

        # Save hyperlinks to file
        links_file = OUTPUT_DIR / "hyperlinks_added.txt"
        with open(links_file, 'w', encoding='utf-8') as f:
            f.write("Vendor/Application Hyperlinks Added\n")
            f.write("=" * 50 + "\n\n")
            for link in sorted(set(all_hyperlinks)):
                f.write(f"{link}\n")
        logger.info(f"\n💾 Hyperlinks saved to: {links_file}")

    # Generate summary JSON
    summary = {
        "timestamp": datetime.utcnow().isoformat() + 'Z',
        "pages_processed": len(enhanced_pages),
        "hyperlinks_added": len(set(all_hyperlinks)),
        "names_for_lookup": list(sorted(all_names_for_lookup)),
        "validation_issues": list(set(all_issues)),
        "enhanced_pages_directory": str(OUTPUT_DIR),
        "next_steps": [
            "1. Review enhanced pages in data/confluence_pages_enhanced/",
            "2. Use jarvis_slack_get_user_info to lookup emails for names in names_for_email_lookup.txt",
            "3. Update pages with email addresses",
            "4. Publish pages to Confluence using jarvis_confluence_create_page",
            "5. Verify system of record declarations are visible"
        ]
    }

    summary_file = OUTPUT_DIR / "enhancement_summary.json"
    with open(summary_file, 'w', encoding='utf-8') as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
    logger.info(f"\n💾 Summary saved to: {summary_file}")

    logger.info("\n" + "=" * 80)
    logger.info("✅ Enhancement Complete!")
    logger.info("=" * 80)
    logger.info("\n📋 Next Steps:")
    logger.info("1. Review enhanced pages in data/confluence_pages_enhanced/")
    logger.info("2. Use jarvis_slack_get_user_info to lookup emails")
    logger.info("3. Publish pages using jarvis_confluence_create_page")

    return 0


if __name__ == "__main__":
    exit(main())
