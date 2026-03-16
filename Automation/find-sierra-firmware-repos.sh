#!/usr/bin/env bash
# JARVIS: List GitHub repos that might host or link to Sierra EM7455/DW5811e generic firmware.
# Open the URLs and check Releases or README for firmware download links.
# See: Knowledge-Base/Sierra-Wireless-EM7455-DW5811e-Firmware-Flash.md

set -euo pipefail

echo "Searching GitHub for repos that may host or link to Sierra EM7455 / DW5811e generic firmware..."
echo ""

for q in "sierra+EM7455" "sierra+7455" "dw5811+firmware" "SWI9X30"; do
  echo "--- Query: ${q//+/ } ---"
  curl -sL --connect-timeout 10 "https://api.github.com/search/repositories?q=${q}&per_page=5" 2>/dev/null | \
    python3 -c "
import json, sys, urllib.parse
try:
    d = json.load(sys.stdin)
    for r in d.get('items', []):
        name = r.get('full_name', '')
        desc = (r.get('description') or '')[:70]
        url = r.get('html_url', '')
        print(f'  {name}')
        print(f'    {url}')
        if desc:
            print(f'    {desc}')
        print()
except Exception as e:
    print('  (search failed:', e, ')')
" 2>/dev/null || echo "  (request failed)"
  echo ""
done

echo "Open the repo URLs above and check:"
echo "  - Releases (right side) for .spk or firmware assets"
echo "  - README for links to generic firmware or Sierra Source"
echo ""
echo "If you get a direct download URL, run:"
echo "  SIERRA_FIRMWARE_URL='<url>' ./Automation/flash-sierra-modem.sh"
echo ""
