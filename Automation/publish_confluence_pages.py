#!/usr/bin/env python3
"""
Publish Confluence Pages

This script publishes the enhanced Confluence pages to the APPSEC space.
Uses existing JARVIS MCP tool: jarvis_confluence_create_page

Author: JARVIS Framework
Date: 2026-01-15
Compliance: NIST CSF 2.0, FFIEC
"""

import json
import logging
from pathlib import Path
from typing import Dict, List
from datetime import datetime

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Paths
JARVIS_ROOT = Path(__file__).parent.parent
ENHANCED_PAGES_DIR = JARVIS_ROOT / "data" / "confluence_pages_enhanced"
PUBLICATION_LOG = JARVIS_ROOT / "data" / "confluence_publication_log.json"


def load_page(page_file: Path) -> Dict:
    """Load enhanced page from JSON file."""
    with open(page_file, 'r', encoding='utf-8') as f:
        return json.load(f)


def generate_publication_plan() -> List[Dict]:
    """
    Generate publication plan for all pages.

    Returns list of pages in publication order (parent first, then children).
    """
    plan = []

    # Get all page files
    page_files = list(ENHANCED_PAGES_DIR.glob("*.json"))

    # Separate parent and child pages
    parent_page = None
    child_pages = []

    for page_file in page_files:
        if "parent_page" in page_file.name:
            page_data = load_page(page_file)
            parent_page = {
                "file": page_file,
                "data": page_data,
                "order": 0,
                "type": "parent"
            }
        elif "child_page" in page_file.name:
            page_data = load_page(page_file)
            # Extract page number from filename
            import re
            match = re.search(r'child_page_(\d+)', page_file.name)
            page_num = int(match.group(1)) if match else 99
            child_pages.append({
                "file": page_file,
                "data": page_data,
                "order": page_num,
                "type": "child"
            })

    # Sort child pages by order
    child_pages.sort(key=lambda x: x["order"])

    # Build publication plan: parent first, then children
    if parent_page:
        plan.append(parent_page)
    plan.extend(child_pages)

    return plan


def create_publication_instructions(plan: List[Dict]) -> Dict:
    """
    Create detailed publication instructions for manual or MCP execution.

    Returns instructions dict with MCP tool calls.
    """
    instructions = {
        "timestamp": datetime.utcnow().isoformat() + 'Z',
        "total_pages": len(plan),
        "publication_order": [],
        "mcp_tool_calls": [],
        "manual_instructions": []
    }

    for i, page in enumerate(plan, 1):
        page_data = page["data"]
        title = page_data.get("title", "Unknown")
        space_key = page_data.get("space_key", "APPSEC")
        content = page_data.get("content", "")
        parent_title = page_data.get("parent_title")

        # Add to publication order
        instructions["publication_order"].append({
            "step": i,
            "title": title,
            "type": page["type"],
            "file": str(page["file"].name)
        })

        # Create MCP tool call
        mcp_call = {
            "step": i,
            "tool": "jarvis_confluence_create_page",
            "parameters": {
                "space_key": space_key,
                "title": title,
                "content": content,
                "parent_id": parent_title if parent_title else None
            },
            "description": f"Create {'parent' if page['type'] == 'parent' else 'child'} page: {title}"
        }
        instructions["mcp_tool_calls"].append(mcp_call)

        # Create manual instruction
        manual_step = f"""
Step {i}: Create {'Parent' if page['type'] == 'parent' else 'Child'} Page - {title}
---------------------------------------------------------------------------
Space: {space_key}
Title: {title}
Parent: {parent_title if parent_title else 'None (this is the parent page)'}

Content: (See file: {page['file'].name})

MCP Tool Call:
jarvis_confluence_create_page({{
    space_key: "{space_key}",
    title: "{title}",
    content: "[content from {page['file'].name}]",
    parent_id: {"'" + parent_title + "'" if parent_title else "null"}
}})
"""
        instructions["manual_instructions"].append(manual_step)

    return instructions


def main():
    """Main execution function."""
    logger.info("=" * 80)
    logger.info("Confluence Pages Publication Plan")
    logger.info("=" * 80)

    # Generate publication plan
    logger.info("\n📋 Generating publication plan...")
    plan = generate_publication_plan()
    logger.info(f"✅ Found {len(plan)} pages to publish")

    # Display publication order
    logger.info("\n📊 Publication Order:")
    for i, page in enumerate(plan, 1):
        page_data = page["data"]
        title = page_data.get("title", "Unknown")
        page_type = page["type"]
        logger.info(f"  {i}. [{page_type.upper()}] {title}")

    # Create publication instructions
    logger.info("\n📝 Creating publication instructions...")
    instructions = create_publication_instructions(plan)

    # Save instructions to file
    instructions_file = ENHANCED_PAGES_DIR / "publication_instructions.json"
    with open(instructions_file, 'w', encoding='utf-8') as f:
        json.dump(instructions, f, indent=2, ensure_ascii=False)
    logger.info(f"✅ Instructions saved to: {instructions_file}")

    # Save manual instructions to text file
    manual_file = ENHANCED_PAGES_DIR / "publication_instructions.txt"
    with open(manual_file, 'w', encoding='utf-8') as f:
        f.write("Confluence Pages Publication Instructions\n")
        f.write("=" * 80 + "\n\n")
        f.write(f"Generated: {datetime.utcnow().isoformat()}Z\n")
        f.write(f"Total Pages: {len(plan)}\n\n")
        f.write("=" * 80 + "\n\n")
        for instruction in instructions["manual_instructions"]:
            f.write(instruction)
            f.write("\n")
    logger.info(f"✅ Manual instructions saved to: {manual_file}")

    # Display summary
    logger.info("\n" + "=" * 80)
    logger.info("Publication Plan Complete")
    logger.info("=" * 80)

    logger.info("\n📊 Summary:")
    logger.info(f"   Total Pages: {len(plan)}")
    logger.info(f"   Parent Pages: {sum(1 for p in plan if p['type'] == 'parent')}")
    logger.info(f"   Child Pages: {sum(1 for p in plan if p['type'] == 'child')}")

    logger.info("\n📋 Next Steps:")
    logger.info("1. Review publication instructions in:")
    logger.info(f"   - {instructions_file}")
    logger.info(f"   - {manual_file}")
    logger.info("\n2. Publish pages using one of these methods:")
    logger.info("   Method A: Use JARVIS MCP tool (recommended)")
    logger.info("     - Call jarvis_confluence_create_page for each page")
    logger.info("     - Follow the order in publication_instructions.json")
    logger.info("   Method B: Manual creation in Confluence")
    logger.info("     - Follow steps in publication_instructions.txt")
    logger.info("     - Copy content from enhanced JSON files")
    logger.info("\n3. After publication:")
    logger.info("   - Verify all pages are created")
    logger.info("   - Check parent-child relationships")
    logger.info("   - Verify hyperlinks are clickable")
    logger.info("   - Confirm system of record declarations are visible")

    logger.info("\n" + "=" * 80)
    logger.info("✅ Ready for Publication!")
    logger.info("=" * 80)

    # Display first MCP call as example
    if instructions["mcp_tool_calls"]:
        first_call = instructions["mcp_tool_calls"][0]
        logger.info("\n📝 Example MCP Tool Call (Step 1):")
        logger.info(f"   Tool: {first_call['tool']}")
        logger.info(f"   Title: {first_call['parameters']['title']}")
        logger.info(f"   Space: {first_call['parameters']['space_key']}")
        logger.info(f"   Parent: {first_call['parameters']['parent_id'] or 'None (parent page)'}")

    return 0


if __name__ == "__main__":
    exit(main())
