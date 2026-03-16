#!/usr/bin/env python3
"""
JARVIS Framework - GRC Mandate Mapping Spreadsheet Generator

Produces an Excel workbook that maps actions/controls to the latest versions of:
- NIST CSF 2.0
- FFIEC (CAT domains)
- PCI DSS 4.0
- SOC 2 (Trust Services Criteria)
- ISO 27001:2022 (Annex A)

Use case: Answer "what action or control maps to which GRC mandate?"

Usage:
    python3 Automation/generate_grc_mandate_mapping.py [--output path.xlsx]

Output: M365-compatible Excel with sheets "Control-to-Mandate" (main) and
        "Mandate-Reference" (per-framework mandate IDs and titles).
"""

import argparse
import sys
from pathlib import Path

# Add repo root for imports
REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

# Import existing JARVIS compliance mappings
from Automation.compliance_framework_mapper import (
    NIST_NAMES,
    PCI_NAMES,
    FFIEC_TO_NIST_CSF,
    FFIEC_DOMAIN_NAMES,
    OWASP_TO_NIST,
    OWASP_TO_PCI,
)

# FFIEC Information Security Booklet sections (in addition to CAT domains)
FFIEC_BOOKLET = {
    "II.C.3": "Control Types",
    "II.C.4": "Control Implementation",
    "II.C.9": "Network Controls",
    "II.C.10": "Change Management Within the IT Environment",
    "II.C.10(d)": "Patch Management",
    "II.C.12": "Malware Mitigation",
    "II.C.13": "Control of Information",
    "II.C.13(a)": "Storage",
    "II.C.13(b)": "Electronic Transmission of Information",
    "II.C.16": "Customer Remote Access to Financial Services",
    "II.C.17": "Application Security",
    "II.C.19": "Encryption",
    "II.C.20": "Oversight of Third-Party Service Providers",
    "III.D": "Incident Response",
    "II.C.21": "Business Continuity Considerations",
}

# SOC 2 Trust Services Criteria (latest) - common control IDs
SOC2_CONTROLS = {
    "CC1.1": "Control Environment - integrity and ethics",
    "CC1.2": "Board of directors - independence",
    "CC2.1": "Communication and Information - quality",
    "CC2.2": "Communication and Information - internal communication",
    "CC3.1": "Risk Assessment - specified objectives",
    "CC3.2": "Risk Assessment - fraud risk",
    "CC4.1": "Monitoring Activities - ongoing and separate evaluations",
    "CC5.1": "Control Activities - selection and development",
    "CC5.2": "Control Activities - technology controls",
    "CC6.1": "Logical and Physical Access Controls - security",
    "CC6.2": "Logical and Physical Access Controls - system operations",
    "CC6.3": "Logical and Physical Access Controls - change management",
    "CC6.4": "Logical and Physical Access Controls - risk mitigation",
    "CC6.6": "Logical and Physical Access Controls - access removal",
    "CC6.7": "Logical and Physical Access Controls - transmission",
    "CC7.1": "System Operations - detection of security events",
    "CC7.2": "System Operations - transmission of data",
    "CC7.3": "System Operations - system boundaries",
    "CC7.4": "System Operations - encryption",
    "CC7.5": "System Operations - transmission confidentiality",
}

# ISO 27001:2022 Annex A (93 controls) - abbreviated titles for mapping
# Structure: A.5 (Organizational), A.6 (People), A.7 (Physical), A.8 (Technological)
ISO27001_ANNEX_A = {
    "A.5.1": "Policies for information security",
    "A.5.2": "Information security roles and responsibilities",
    "A.5.3": "Segregation of duties",
    "A.5.4": "Management responsibilities",
    "A.5.5": "Contact with authorities",
    "A.5.6": "Contact with special interest groups",
    "A.5.7": "Threat intelligence",
    "A.5.8": "Project management",
    "A.5.9": "Inventory of information and assets",
    "A.5.10": "Acceptable use of information",
    "A.5.11": "Asset transfer",
    "A.5.12": "Classification of information",
    "A.5.13": "Information labelling",
    "A.5.14": "Information transfer",
    "A.5.15": "Access control",
    "A.5.16": "Identity management",
    "A.5.17": "Authentication information",
    "A.5.18": "Access rights",
    "A.5.19": "Supplier relationships",
    "A.5.20": "Addressing security in agreements",
    "A.5.21": "Managing ICT supply chain",
    "A.5.22": "Monitoring and change management",
    "A.5.23": "Information security for cloud services",
    "A.5.24": "Incident management planning",
    "A.5.25": "Assessment and decision on security events",
    "A.5.26": "Response to incidents",
    "A.5.27": "Learning from incidents",
    "A.5.28": "Collection of evidence",
    "A.5.29": "Disruption during crisis",
    "A.5.30": "ICT readiness for business continuity",
    "A.5.31": "Legal and regulatory requirements",
    "A.5.32": "Intellectual property rights",
    "A.5.33": "Protection of records",
    "A.5.34": "Privacy and PII",
    "A.5.35": "Independent review of security",
    "A.5.36": "Documented operating procedures",
    "A.5.37": "Capacity management",
    "A.6.1": "Screening",
    "A.6.2": "Terms and conditions of employment",
    "A.6.3": "Information security awareness and training",
    "A.6.4": "Disciplinary process",
    "A.6.5": "Responsibilities after termination",
    "A.6.6": "Confidentiality agreements",
    "A.6.7": "Remote working",
    "A.6.8": "Information security event reporting",
    "A.7.1": "Physical security perimeters",
    "A.7.2": "Physical entry",
    "A.7.3": "Offices and facilities",
    "A.7.4": "Security of storage",
    "A.7.5": "Supporting utilities",
    "A.7.6": "Cabling security",
    "A.7.7": "Equipment siting and protection",
    "A.7.8": "Equipment security off-premises",
    "A.7.9": "Secure disposal of equipment",
    "A.7.10": "Storage media",
    "A.7.11": "Supporting utilities (redundancy)",
    "A.7.12": "Documented operating procedures (physical)",
    "A.7.13": "Clear desk and clear screen",
    "A.7.14": "Equipment positioning",
    "A.8.1": "User endpoint devices",
    "A.8.2": "Privileged access rights",
    "A.8.3": "Information access restriction",
    "A.8.4": "Access to source code",
    "A.8.5": "Secure authentication",
    "A.8.6": "Capacity management (tech)",
    "A.8.7": "Protection against malware",
    "A.8.8": "Technical vulnerability management",
    "A.8.9": "Configuration management",
    "A.8.10": "Information deletion",
    "A.8.11": "Data masking",
    "A.8.12": "Data leakage prevention",
    "A.8.13": "Information backup",
    "A.8.14": "Information processing facilities redundancy",
    "A.8.15": "Logging",
    "A.8.16": "Monitoring activities",
    "A.8.17": "Clock synchronization",
    "A.8.18": "Use of privileged utility programs",
    "A.8.19": "Installation of software",
    "A.8.20": "Networks security",
    "A.8.21": "Security of network services",
    "A.8.22": "Segregation of networks",
    "A.8.23": "Web filtering",
    "A.8.24": "Use of cryptography",
    "A.8.25": "Secure development lifecycle",
    "A.8.26": "Application security requirements",
    "A.8.27": "Secure system architecture",
    "A.8.28": "Secure coding",
    "A.8.29": "Development and acceptance security",
    "A.8.30": "Change management (tech)",
    "A.8.31": "Test information",
    "A.8.32": "Audit tests during development",
    "A.8.33": "Separation of dev/test/prod",
    "A.8.34": "Change management (ICT)",
}

# Unified mapping: action/control theme -> (NIST, FFIEC, PCI, SOC2, ISO27001)
# Built from NIST spine + cross-references. Each row = one logical control/action.
CONTROL_TO_MANDATES = [
    # (Action/Control description, NIST IDs, FFIEC domains, PCI reqs, SOC2, ISO 27001)
    ("Identities and credentials managed", ["PR.AC-1"], ["D2.AC"], ["8.2.1", "8.3.1", "8.6.1"], ["CC6.1", "CC6.6"], ["A.5.15", "A.5.16", "A.5.17", "A.8.2", "A.8.5"]),
    ("Access permissions managed (least privilege)", ["PR.AC-4", "PR.PT-3"], ["D2.AC"], ["7.2.1", "7.2.2"], ["CC6.1"], ["A.5.15", "A.5.18", "A.8.2", "A.8.3"]),
    ("Users, devices, assets authenticated", ["PR.AC-7"], ["D2.AC"], ["8.2.1", "8.3.1"], ["CC6.1", "CC7.4"], ["A.5.16", "A.5.17", "A.8.5"]),
    ("Data-at-rest protected", ["PR.DS-1"], ["D2.DC"], ["3.5.1"], ["CC7.2", "CC7.4"], ["A.5.12", "A.8.24", "A.8.11"]),
    ("Data-in-transit protected", ["PR.DS-2"], ["D2.DC", "II.C.19"], ["4.2.1"], ["CC7.2", "CC7.4", "CC7.5"], ["A.5.14", "A.8.24"]),
    ("Protections against data leaks", ["PR.DS-5"], ["D2.DC"], ["6.2.4.a"], ["CC7.5"], ["A.5.14", "A.8.12"]),
    ("Integrity checking for software/information", ["PR.DS-6", "PR.DS-8"], ["D2.DC"], ["6.2.4.a", "6.3.2"], ["CC5.2", "CC6.3"], ["A.8.24", "A.8.25", "A.8.32"]),
    ("Baseline configuration maintained", ["PR.IP-1"], ["D2.DC", "D3.PC"], ["2.2.1", "6.3.2", "11.3.1"], ["CC6.2", "CC6.3"], ["A.5.36", "A.8.9", "A.8.30"]),
    ("System development lifecycle managed", ["PR.IP-2"], ["D1.RA", "D2.DC"], ["6.2.1", "6.2.2", "6.3.1"], ["CC5.1", "CC6.3"], ["A.8.25", "A.8.26", "A.8.27", "A.8.28"]),
    ("Configuration change control", ["PR.IP-3"], ["D3.CM", "D3.PC"], ["6.3.2", "11.3.1"], ["CC6.3"], ["A.8.9", "A.8.30", "A.8.34"]),
    ("Vulnerability management plan / scanning", ["PR.IP-12", "DE.CM-8"], ["D2.TS", "D3.CM"], ["6.3.1", "6.3.2", "11.3.1"], ["CC7.1", "CC6.4"], ["A.8.8", "A.5.7"]),
    ("Asset vulnerabilities identified and documented", ["ID.RA-1"], ["D1.RA"], ["6.3.1", "11.3.1"], ["CC3.1", "CC3.2"], ["A.5.7", "A.8.8"]),
    ("Software/platform inventory", ["ID.AM-2"], ["D2.DC"], ["6.3.2"], ["CC5.1"], ["A.5.9"]),
    ("Malicious code detected", ["DE.CM-4"], ["D2.TS"], ["5.1", "11.4"], ["CC7.1"], ["A.8.7"]),
    ("Network monitored for security events", ["DE.CM-1"], ["D2.TS"], ["10.2.1", "11.4"], ["CC7.1"], ["A.8.15", "A.8.16"]),
    ("Event data aggregated and correlated", ["DE.AE-3"], ["D2.TS", "D4.AN"], ["10.2.1", "10.2.2", "10.4.1"], ["CC4.1", "CC7.1"], ["A.8.15", "A.8.16"]),
    ("Monitoring for unauthorized activity", ["DE.CM-7"], ["D2.TS"], ["10.2.1", "10.4.1"], ["CC7.1", "CC6.1"], ["A.8.16"]),
    ("Incident response and mitigation", ["RS.RP-1", "RS.MI-1", "RS.MI-2", "RS.MI-3"], ["D4.IR", "D4.MI"], ["12.10.1"], ["CC4.1", "CC5.1"], ["A.5.24", "A.5.25", "A.5.26", "A.5.27"]),
    ("Recovery planning and improvement", ["RC.RP-1", "RC.IM-1", "RC.IM-2"], ["D5.CI", "D5.IM"], ["12.10.1"], ["CC4.1"], ["A.5.29", "A.5.30"]),
    ("Governance and risk management", ["ID.GV-1", "ID.GV-2", "ID.RA-1", "ID.RM-1"], ["D1.G", "D1.RM", "D1.RA"], ["12.1", "12.2"], ["CC1.1", "CC1.2", "CC3.1"], ["A.5.1", "A.5.2", "A.5.4", "A.5.7"]),
    ("Awareness and training", ["PR.AT-1", "PR.AT-2"], ["D2.AT"], ["12.6"], ["CC2.1", "CC2.2"], ["A.6.3", "A.6.8"]),
    ("Secure coding and code review", ["PR.IP-2", "PR.DS-6"], ["D2.DC"], ["6.2.4.a", "6.2.4.b", "6.5.1"], ["CC5.2", "CC6.3"], ["A.8.25", "A.8.28", "A.8.32"]),
    ("Audit logging and review", ["DE.AE-3", "DE.CM-1"], ["D2.TS"], ["10.2.1", "10.2.2", "10.4.1"], ["CC7.1", "CC4.1"], ["A.8.15", "A.8.16"]),
    ("Encryption and cryptographic controls", ["PR.DS-1", "PR.DS-2"], ["II.C.19", "D2.DC"], ["3.5.1", "4.2.1"], ["CC7.2", "CC7.4", "CC7.5"], ["A.8.24"]),
    ("Third-party and supply chain security", ["PR.IP-1", "PR.DS-8"], ["II.C.20", "D2.DC"], ["12.8"], ["CC5.1", "CC6.4"], ["A.5.19", "A.5.20", "A.5.21"]),
    ("Physical and environmental security", [], ["D3.PC"], ["9.1", "9.2"], ["CC6.1"], ["A.7.1", "A.7.2", "A.7.4", "A.7.7"]),
]


def _nist_descriptions(ids):
    return "; ".join(NIST_NAMES.get(i, i) for i in ids)


def _ffiec_descriptions(domains):
    return "; ".join(FFIEC_DOMAIN_NAMES.get(d, d) for d in domains)


def _pci_descriptions(ids):
    return "; ".join(PCI_NAMES.get(i, i) for i in ids)


def _soc2_descriptions(ids):
    return "; ".join(SOC2_CONTROLS.get(i, i) for i in ids)


def _iso_descriptions(ids):
    return "; ".join(ISO27001_ANNEX_A.get(i, i) for i in ids)


def build_mandate_reference_rows():
    """Build rows for Mandate-Reference sheet: one row per mandate ID across frameworks."""
    rows = []
    # NIST
    for cid, title in sorted(NIST_NAMES.items()):
        rows.append(("NIST CSF 2.0", cid, title, "", ""))
    # FFIEC (CAT domains + booklet sections)
    for dom, name in sorted(FFIEC_DOMAIN_NAMES.items()):
        rows.append(("FFIEC", dom, name, "CAT domain", ""))
    for sec, name in sorted(FFIEC_BOOKLET.items()):
        rows.append(("FFIEC", sec, name, "Information Security Booklet", ""))
    # PCI
    for cid, title in sorted(PCI_NAMES.items()):
        rows.append(("PCI DSS 4.0", cid, title, "", ""))
    # SOC 2
    for cid, title in sorted(SOC2_CONTROLS.items()):
        rows.append(("SOC 2", cid, title, "", ""))
    # ISO 27001
    for cid, title in sorted(ISO27001_ANNEX_A.items()):
        rows.append(("ISO 27001:2022", cid, title, "", ""))
    return rows


def write_excel(output_path: Path) -> None:
    wb = Workbook()
    header_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF", size=11)
    border = Border(
        left=Side(style="thin"), right=Side(style="thin"),
        top=Side(style="thin"), bottom=Side(style="thin"),
    )

    # --- Sheet 1: Control-to-Mandate (main) ---
    ws1 = wb.active
    ws1.title = "Control-to-Mandate"
    headers = [
        "Action / Control (Description)",
        "NIST CSF 2.0",
        "FFIEC",
        "PCI DSS 4.0",
        "SOC 2",
        "ISO 27001:2022",
    ]
    for col, h in enumerate(headers, 1):
        c = ws1.cell(row=1, column=col, value=h)
        c.fill = header_fill
        c.font = header_font
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = border

    for row_idx, (action, nist_list, ffiec_list, pci_list, soc2_list, iso_list) in enumerate(CONTROL_TO_MANDATES, start=2):
        ws1.cell(row=row_idx, column=1, value=action).border = border
        ws1.cell(row=row_idx, column=2, value="; ".join(nist_list) if nist_list else "").border = border
        ws1.cell(row=row_idx, column=3, value="; ".join(ffiec_list) if ffiec_list else "").border = border
        ws1.cell(row=row_idx, column=4, value="; ".join(pci_list) if pci_list else "").border = border
        ws1.cell(row=row_idx, column=5, value="; ".join(soc2_list) if soc2_list else "").border = border
        ws1.cell(row=row_idx, column=6, value="; ".join(iso_list) if iso_list else "").border = border

    for col in range(1, 7):
        ws1.column_dimensions[get_column_letter(col)].width = 28
    ws1.sheet_view.showGridLines = True

    # --- Sheet 2: Mandate-Reference ---
    ws2 = wb.create_sheet("Mandate-Reference", 1)
    ref_headers = ["Framework", "Mandate ID", "Mandate Title / Description", "Notes", "Related Actions"]
    for col, h in enumerate(ref_headers, 1):
        c = ws2.cell(row=1, column=col, value=h)
        c.fill = header_fill
        c.font = header_font
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = border

    for row_idx, row_data in enumerate(build_mandate_reference_rows(), start=2):
        for col, val in enumerate(row_data, 1):
            ws2.cell(row=row_idx, column=col, value=val).border = border

    ws2.column_dimensions["A"].width = 18
    ws2.column_dimensions["B"].width = 14
    ws2.column_dimensions["C"].width = 52
    ws2.column_dimensions["D"].width = 18
    ws2.column_dimensions["E"].width = 30

    # --- Sheet 3: Lookup by mandate (reverse) ---
    ws3 = wb.create_sheet("Lookup-By-Mandate", 2)
    ws3.cell(row=1, column=1, value="Framework").fill = header_fill
    ws3.cell(row=1, column=1).font = header_font
    ws3.cell(row=1, column=2, value="Mandate ID").fill = header_fill
    ws3.cell(row=1, column=2).font = header_font
    ws3.cell(row=1, column=3, value="Related Actions / Controls").fill = header_fill
    ws3.cell(row=1, column=3).font = header_font
    for c in range(1, 4):
        ws3.cell(row=1, column=c).border = border

    # Build reverse index: mandate_id -> list of action descriptions
    reverse = {}  # (framework, mandate_id) -> [actions]
    for action, nist_list, ffiec_list, pci_list, soc2_list, iso_list in CONTROL_TO_MANDATES:
        for i in nist_list:
            key = ("NIST CSF 2.0", i)
            reverse.setdefault(key, []).append(action)
        for i in ffiec_list:
            key = ("FFIEC", i)
            reverse.setdefault(key, []).append(action)
        for i in pci_list:
            key = ("PCI DSS 4.0", i)
            reverse.setdefault(key, []).append(action)
        for i in soc2_list:
            key = ("SOC 2", i)
            reverse.setdefault(key, []).append(action)
        for i in iso_list:
            key = ("ISO 27001:2022", i)
            reverse.setdefault(key, []).append(action)

    row = 2
    for (framework, mandate_id), actions in sorted(reverse.items()):
        ws3.cell(row=row, column=1, value=framework).border = border
        ws3.cell(row=row, column=2, value=mandate_id).border = border
        ws3.cell(row=row, column=3, value="; ".join(actions)).border = border
        row += 1

    ws3.column_dimensions["A"].width = 18
    ws3.column_dimensions["B"].width = 16
    ws3.column_dimensions["C"].width = 60

    output_path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(output_path)


def main():
    parser = argparse.ArgumentParser(description="Generate GRC mandate mapping spreadsheet")
    parser.add_argument(
        "--output", "-o",
        default=str(REPO_ROOT / "Shared-Outputs" / "GRC-Mandate-Mapping-NIST-FFIEC-PCI-SOC2-ISO27001.xlsx"),
        help="Output Excel path",
    )
    args = parser.parse_args()
    out = Path(args.output)
    write_excel(out)
    print(f"Created: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
