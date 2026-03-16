#!/usr/bin/env python3
"""
Categorize and move remaining files in Shared-Outputs root.
"""
import shutil
from pathlib import Path

JARVIS_ROOT = Path(__file__).parent.parent
SHARED_OUTPUTS = JARVIS_ROOT / 'Shared-Outputs'

# Framework files (move to framework/)
FRAMEWORK_FILES = [
    'confluence-model-guidelines',
    'cursorrules-enhancement-prd',
    'harness-alignment-analysis',
    'long-running-session-guide',
    'jarvis-capability-assessment-documentation-alignment',
    'jarvis-critical-deployment-authorization',
    'mano-facts-deployment-authorization',
    'CHAT-HISTORY-TOOL-IMPLEMENTATION',
    'research-integration-legible-software-pattern',
    'research-paper-2508.14511v2',
    'web-application-federated-agents-architecture',
    'web-mobile-docs-alignment-analysis',
    'ai-product-integration-summary',
    'blitzy-standardization-strategy',
    'slack-post-anthropic-harness',
    'slack-update-ai-cursor',
    'ms-teams-response-cris',
    'STATUS-UPDATE-JT-KELVIN',
    'QUICK-START-ERNIE-SMITH',
    'QUICK-START-JONATHAN-AMAKOH',
    'QUICK-START-MARCHETTA-PARKER',
    'QUICK-START-MAYANK-ARYA',
    'DATE-CORRECTION-LOG',
    'SESSION-CONTEXT-2025-11-08',
]

def move_file(filename_base, dest_subdir):
    """Move file to destination subdirectory."""
    moved = 0
    for ext in ['.md', '.docx']:
        source = SHARED_OUTPUTS / (filename_base + ext)
        if source.exists():
            dest_dir = SHARED_OUTPUTS / dest_subdir
            dest_dir.mkdir(parents=True, exist_ok=True)
            dest = dest_dir / (filename_base + ext)
            if not dest.exists():
                shutil.move(str(source), str(dest))
                print(f"  ✓ {filename_base}{ext} → {dest_subdir}/")
                moved += 1
            else:
                print(f"  ⚠️  {filename_base}{ext} already exists in {dest_subdir}/, removing source")
                source.unlink()
                moved += 1
    return moved

def main():
    """Categorize and move remaining files."""
    print("Categorizing remaining files in Shared-Outputs root...")
    print("=" * 80)

    total_moved = 0

    # Move framework files
    print("\nMoving framework files...")
    for filename_base in FRAMEWORK_FILES:
        moved = move_file(filename_base, 'framework')
        total_moved += moved

    # Check for any remaining files
    remaining = list(SHARED_OUTPUTS.glob('*.md')) + list(SHARED_OUTPUTS.glob('*.docx'))
    remaining = [f for f in remaining if f.parent == SHARED_OUTPUTS]

    if remaining:
        print(f"\n⚠️  {len(remaining)} files still in Shared-Outputs root:")
        for f in remaining[:10]:
            print(f"  - {f.name}")
        if len(remaining) > 10:
            print(f"  ... and {len(remaining) - 10} more")
    else:
        print("\n✅ All files categorized")

    print("\n" + "=" * 80)
    print(f"Total files moved: {total_moved}")
    print("Done!")

if __name__ == '__main__':
    main()
