#!/usr/bin/env python3
"""
Reorganize Shared-Outputs into framework/, coordination/, system/ subdirectories.
"""
import shutil
from pathlib import Path

JARVIS_ROOT = Path(__file__).parent.parent
SHARED_OUTPUTS = JARVIS_ROOT / 'Shared-Outputs'

# Framework files (move to framework/)
FRAMEWORK_FILES = [
    'multi-agent-prd.md', 'multi-agent-prd.docx',
    'qa-validation-framework.md', 'qa-validation-framework.docx',
    'jarvis-identity-update.md', 'jarvis-identity-update.docx',
    'time-awareness-guidelines.md', 'time-awareness-guidelines.docx',
    'model-selection-guidelines.md', 'model-selection-guidelines.docx',
    'interruptibility-guidelines.md', 'interruptibility-guidelines.docx',
    'jarvis-grc-mandates-report.md', 'jarvis-grc-mandates-report.docx',
    'JARVIS-COMPLETION-REPORT-2025-11-07.md', 'JARVIS-COMPLETION-REPORT-2025-11-07.docx',
    'JARVIS-FINAL-MISSION-REPORT.md', 'JARVIS-FINAL-MISSION-REPORT.docx',
    'JARVIS-MISSION-COMPLETE-100-PERCENT.md', 'JARVIS-MISSION-COMPLETE-100-PERCENT.docx',
    'JARVIS-PRODUCTION-CERTIFICATION.md', 'JARVIS-PRODUCTION-CERTIFICATION.docx',
    'JARVIS-PROMPT-ENHANCEMENT-CERTIFICATION.md', 'JARVIS-PROMPT-ENHANCEMENT-CERTIFICATION.docx',
    'JARVIS-V3-PORTABILITY-GUIDE.md', 'JARVIS-V3-PORTABILITY-GUIDE.docx',
    'JARVIS-V4-SYNCHRONIZATION-IMPLEMENTATION.md', 'JARVIS-V4-SYNCHRONIZATION-IMPLEMENTATION.docx',
    'jarvis-session-completion-status.md', 'jarvis-session-completion-status.docx',
]

# Coordination files (move to coordination/)
COORDINATION_FILES = [
    'weekly-status-report-2025-12-04.md', 'weekly-status-report-2025-12-04.docx',
    'work-status-table.md', 'work-status-table.docx', 'work-status-table.xlsx',
]

# System files (move to system/)
SYSTEM_FILES = [
    'AI-Model-Comparison-December-2025.md', 'AI-Model-Comparison-December-2025.docx',
    'benchmark-implementation-summary.md', 'benchmark-implementation-summary.docx',
    'benchmark-results.json',
    'model-benchmark-report.md', 'model-benchmark-report.docx',
    'model-comparison.md', 'model-comparison.docx',
]

def move_file(source, dest_dir, filename):
    """Move a file to destination directory."""
    source_path = SHARED_OUTPUTS / source
    dest_path = SHARED_OUTPUTS / dest_dir / filename

    if source_path.exists():
        if not dest_path.parent.exists():
            dest_path.parent.mkdir(parents=True, exist_ok=True)
        if dest_path.exists():
            print(f"  ⚠️  Warning: {dest_path} already exists, skipping")
            return False
        shutil.move(str(source_path), str(dest_path))
        return True
    return False

def main():
    """Reorganize Shared-Outputs."""
    print("Reorganizing Shared-Outputs...")
    print("=" * 80)

    moved = {'framework': 0, 'coordination': 0, 'system': 0}

    # Move framework files
    print("\nMoving framework files...")
    for filename in FRAMEWORK_FILES:
        if move_file(filename, 'framework', filename):
            moved['framework'] += 1
            print(f"  ✓ {filename}")

    # Move coordination files
    print("\nMoving coordination files...")
    for filename in COORDINATION_FILES:
        if move_file(filename, 'coordination', filename):
            moved['coordination'] += 1
            print(f"  ✓ {filename}")

    # Move system files
    print("\nMoving system files...")
    for filename in SYSTEM_FILES:
        if move_file(filename, 'system', filename):
            moved['system'] += 1
            print(f"  ✓ {filename}")

    # Move mermaid_images if they exist and are framework-related
    mermaid_dir = SHARED_OUTPUTS / 'mermaid_images'
    if mermaid_dir.exists():
        # Check if there are framework-related diagrams
        framework_diagrams = [
            'multi-agent-prd_diagram',
            'qa-validation-framework',
            'jarvis-identity',
        ]
        framework_mermaid = SHARED_OUTPUTS / 'framework' / 'mermaid_images'
        framework_mermaid.mkdir(parents=True, exist_ok=True)

        for diagram_file in mermaid_dir.iterdir():
            if any(pattern in diagram_file.name for pattern in framework_diagrams):
                dest = framework_mermaid / diagram_file.name
                if not dest.exists():
                    shutil.move(str(diagram_file), str(dest))
                    print(f"  ✓ mermaid_images/{diagram_file.name} → framework/mermaid_images/")

    print("\n" + "=" * 80)
    print("Summary:")
    print(f"  Framework files: {moved['framework']}")
    print(f"  Coordination files: {moved['coordination']}")
    print(f"  System files: {moved['system']}")
    print("Done!")

if __name__ == '__main__':
    main()
