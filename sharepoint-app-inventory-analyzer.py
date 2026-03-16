#!/usr/bin/env python3
"""
SharePoint Enterprise Application Inventory Analyzer
Extracts, categorizes, and identifies redundant tools in the application inventory.
"""

import json
import csv
from typing import Dict, List
from collections import defaultdict
from dataclasses import dataclass, field
from enum import Enum


class ApplicationCategory(Enum):
    """Application functional categories"""
    SAST = "SAST"  # Static Application Security Testing
    DAST = "DAST"  # Dynamic Application Security Testing
    IAST = "IAST"  # Interactive Application Security Testing
    RASP = "RASP"  # Runtime Application Self-Protection
    SCA = "SCA"  # Software Composition Analysis
    SECRET_SCANNING = "Secret Scanning"
    DEPENDENCY_SCANNING = "Dependency Scanning"
    ARTIFACT_REPOSITORY = "Artifact Repository"
    CODE_REPOSITORY = "Code Repository"
    CI_CD = "CI/CD"
    CONTAINER_SECURITY = "Container Security"
    INFRASTRUCTURE_AS_CODE = "Infrastructure as Code"
    SECRETS_MANAGEMENT = "Secrets Management"
    VULNERABILITY_MANAGEMENT = "Vulnerability Management"
    THREAT_INTELLIGENCE = "Threat Intelligence"
    SIEM = "SIEM"
    SOAR = "SOAR"
    IDENTITY_ACCESS = "Identity & Access Management"
    COMPLIANCE = "Compliance & Governance"
    CODE_QUALITY = "Code Quality"
    PERFORMANCE_MONITORING = "Performance Monitoring"
    LOG_MANAGEMENT = "Log Management"
    OTHER = "Other"


@dataclass
class Application:
    """Represents an enterprise application"""
    name: str
    vendor: str = ""
    description: str = ""
    categories: List[ApplicationCategory] = field(default_factory=list)
    primary_function: str = ""
    redundant_with: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict:
        return {
            "name": self.name,
            "vendor": self.vendor,
            "description": self.description,
            "categories": [c.value for c in self.categories],
            "primary_function": self.primary_function,
            "redundant_with": self.redundant_with
        }


class ApplicationInventoryAnalyzer:
    """Analyzes enterprise application inventory for categorization and redundancy"""

    # Keyword mappings for automatic categorization
    CATEGORY_KEYWORDS = {
        ApplicationCategory.SAST: [
            "sast", "static analysis", "static code analysis", "code scanning",
            "sonarqube", "checkmarx", "veracode", "fortify", "coverity",
            "semgrep", "codeql", "bandit", "brakeman"
        ],
        ApplicationCategory.DAST: [
            "dast", "dynamic analysis", "web application scanner", "penetration testing",
            "burp", "owasp zap", "acunetix", "appscan", "netsparker",
            "rapid7", "qualys", "tenable"
        ],
        ApplicationCategory.IAST: [
            "iast", "interactive", "contrast", "seeker", "hdiv"
        ],
        ApplicationCategory.RASP: [
            "rasp", "runtime", "self-protection", "contrast", "imperva"
        ],
        ApplicationCategory.SCA: [
            "sca", "software composition", "dependency", "open source",
            "snyk", "whitesource", "black duck", "fossa", "mend",
            "dependabot", "renovate"
        ],
        ApplicationCategory.SECRET_SCANNING: [
            "secret", "credential", "trufflehog", "gitguardian", "git-secrets",
            "detect-secrets", "gitleaks"
        ],
        ApplicationCategory.ARTIFACT_REPOSITORY: [
            "artifact", "repository", "nexus", "artifactory", "jfrog",
            "harbor", "docker registry", "container registry"
        ],
        ApplicationCategory.CODE_REPOSITORY: [
            "git", "repository", "github", "gitlab", "bitbucket", "azure devops",
            "source control", "version control", "svn", "mercurial"
        ],
        ApplicationCategory.CI_CD: [
            "ci/cd", "continuous integration", "continuous deployment",
            "jenkins", "gitlab ci", "github actions", "azure pipelines",
            "circleci", "travis", "bamboo", "teamcity", "gitlab runner"
        ],
        ApplicationCategory.CONTAINER_SECURITY: [
            "container security", "kubernetes", "k8s", "docker security",
            "twistlock", "aqua", "sysdig", "falco", "trivy"
        ],
        ApplicationCategory.INFRASTRUCTURE_AS_CODE: [
            "terraform", "ansible", "puppet", "chef", "cloudformation",
            "infrastructure as code", "iac"
        ],
        ApplicationCategory.SECRETS_MANAGEMENT: [
            "secrets", "vault", "hashi corp vault", "aws secrets manager",
            "azure key vault", "cyberark", "conjur"
        ],
        ApplicationCategory.VULNERABILITY_MANAGEMENT: [
            "vulnerability", "vuln", "qualys", "tenable", "rapid7",
            "nessus", "openvas", "nexpose"
        ],
        ApplicationCategory.SIEM: [
            "siem", "splunk", "qradar", "arcsight", "logrhythm",
            "sentinel", "elastic", "datadog"
        ],
        ApplicationCategory.SOAR: [
            "soar", "security orchestration", "phantom", "demisto",
            "xsoar", "swimlane"
        ],
        ApplicationCategory.IDENTITY_ACCESS: [
            "identity", "access management", "iam", "okta", "azure ad",
            "active directory", "sso", "single sign-on", "pam", "privileged"
        ],
        ApplicationCategory.COMPLIANCE: [
            "compliance", "governance", "audit", "risk", "grc"
        ],
        ApplicationCategory.CODE_QUALITY: [
            "code quality", "lint", "eslint", "pylint", "sonarqube"
        ],
        ApplicationCategory.PERFORMANCE_MONITORING: [
            "monitoring", "apm", "application performance", "new relic",
            "dynatrace", "appdynamics"
        ],
        ApplicationCategory.LOG_MANAGEMENT: [
            "log", "logging", "log aggregation", "elk", "fluentd"
        ]
    }

    def __init__(self):
        self.applications: List[Application] = []
        self.category_map: Dict[ApplicationCategory, List[Application]] = defaultdict(list)
        self.redundancy_groups: Dict[str, List[Application]] = defaultdict(list)

    def load_from_csv(self, csv_path: str):
        """Load applications from CSV file exported from SharePoint"""
        with open(csv_path, 'r', encoding='utf-8-sig') as f:
            lines = f.readlines()

            # Skip the first line if it's a ListSchema line
            start_idx = 0
            if lines and lines[0].startswith('ListSchema='):
                start_idx = 1

            # Find the header row (usually line 1 or 2)
            header_line = start_idx
            for i in range(start_idx, min(start_idx + 3, len(lines))):
                if 'Title' in lines[i] or 'Application Name' in lines[i]:
                    header_line = i
                    break

            # Read from header line
            reader = csv.DictReader(lines[header_line:])
            for row in reader:
                # Get application name - try multiple possible column names
                app_name = (row.get('Title') or row.get('Application Name') or
                           row.get('Application') or '').strip()

                # Skip empty rows or rows with just quotes
                if not app_name or app_name == '""' or app_name.startswith('{') or len(app_name) < 2:
                    continue

                # Clean up the name (remove quotes if present)
                if app_name.startswith('"') and app_name.endswith('"'):
                    app_name = app_name[1:-1]

                # Get vendor and description
                vendor = (row.get('Vendor') or row.get('Publisher') or
                         row.get('field_12') or '').strip()
                if vendor.startswith('"') and vendor.endswith('"'):
                    vendor = vendor[1:-1]

                description = (row.get('AppDescription') or
                              row.get('Description') or
                              row.get('field_1') or '').strip()
                if description.startswith('"') and description.endswith('"'):
                    description = description[1:-1]

                app = Application(
                    name=app_name,
                    vendor=vendor,
                    description=description
                )
                self.applications.append(app)
                self._categorize_application(app)

    def load_from_json(self, json_path: str):
        """Load applications from JSON file"""
        with open(json_path, 'r') as f:
            data = json.load(f)
            for item in data:
                app = Application(
                    name=item.get('name', ''),
                    vendor=item.get('vendor', ''),
                    description=item.get('description', '')
                )
                self.applications.append(app)
                self._categorize_application(app)

    def _categorize_application(self, app: Application):
        """Automatically categorize application based on name, vendor, and description"""
        text = f"{app.name} {app.vendor} {app.description}".lower()

        for category, keywords in self.CATEGORY_KEYWORDS.items():
            if any(keyword in text for keyword in keywords):
                app.categories.append(category)
                self.category_map[category].append(app)

        if not app.categories:
            app.categories.append(ApplicationCategory.OTHER)
            self.category_map[ApplicationCategory.OTHER].append(app)

        # Determine primary function
        if app.categories:
            app.primary_function = app.categories[0].value

    def identify_redundancies(self):
        """Identify redundant applications within each category"""
        for category, apps in self.category_map.items():
            if len(apps) > 1:
                # Group by similar functionality
                for app in apps:
                    key = f"{category.value}_{app.primary_function}"
                    self.redundancy_groups[key].append(app)

                # Mark redundancies
                for app in apps:
                    redundant = [a.name for a in apps if a.name != app.name]
                    app.redundant_with = redundant

    def generate_report(self) -> Dict:
        """Generate comprehensive analysis report"""
        self.identify_redundancies()

        report = {
            "summary": {
                "total_applications": len(self.applications),
                "categories_identified": len(self.category_map),
                "redundancy_groups": len([g for g in self.redundancy_groups.values() if len(g) > 1])
            },
            "by_category": {},
            "redundancies": {},
            "applications": [app.to_dict() for app in self.applications]
        }

        # Category breakdown
        for category, apps in self.category_map.items():
            report["by_category"][category.value] = {
                "count": len(apps),
                "applications": [app.name for app in apps]
            }

        # Redundancy analysis
        for group_key, apps in self.redundancy_groups.items():
            if len(apps) > 1:
                category = group_key.split('_')[0]
                report["redundancies"][category] = {
                    "count": len(apps),
                    "applications": [app.name for app in apps],
                    "recommendation": f"Consider consolidating {len(apps)} tools in {category}"
                }

        return report

    def export_report(self, output_path: str, format: str = "json"):
        """Export analysis report"""
        report = self.generate_report()

        if format == "json":
            with open(output_path, 'w') as f:
                json.dump(report, f, indent=2)
        elif format == "markdown":
            self._export_markdown(report, output_path)

    def _export_markdown(self, report: Dict, output_path: str):
        """Export report as Markdown"""
        with open(output_path, 'w') as f:
            f.write("# Enterprise Application Inventory Analysis\n\n")
            f.write(f"**Total Applications:** {report['summary']['total_applications']}\n")
            f.write(f"**Categories Identified:** {report['summary']['categories_identified']}\n")
            f.write(f"**Redundancy Groups:** {report['summary']['redundancy_groups']}\n\n")

            f.write("## Applications by Category\n\n")
            for category, data in sorted(report['by_category'].items()):
                f.write(f"### {category} ({data['count']} applications)\n")
                for app_name in data['applications']:
                    f.write(f"- {app_name}\n")
                f.write("\n")

            f.write("## Redundancy Analysis\n\n")
            for category, data in report['redundancies'].items():
                f.write(f"### {category}\n")
                f.write(f"**Count:** {data['count']}\n")
                f.write(f"**Applications:** {', '.join(data['applications'])}\n")
                f.write(f"**Recommendation:** {data['recommendation']}\n\n")


def main():
    """Main execution function"""
    import sys

    analyzer = ApplicationInventoryAnalyzer()

    if len(sys.argv) < 2:
        print("Usage: python sharepoint-app-inventory-analyzer.py <input_file> [output_file]")
        print("Input file can be CSV (exported from SharePoint) or JSON")
        sys.exit(1)

    input_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else "app-inventory-analysis.json"

    # Load data
    if input_file.endswith('.csv'):
        analyzer.load_from_csv(input_file)
    elif input_file.endswith('.json'):
        analyzer.load_from_json(input_file)
    else:
        print(f"Unsupported file format: {input_file}")
        sys.exit(1)

    # Generate and export report
    analyzer.export_report(output_file, format="json")
    analyzer.export_report(output_file.replace('.json', '.md'), format="markdown")

    print(f"Analysis complete! Report saved to {output_file}")
    print(f"Markdown report saved to {output_file.replace('.json', '.md')}")


if __name__ == "__main__":
    main()
