#!/usr/bin/env python3
"""
JARVIS Scripts and Tools Inventory
Comprehensive analysis of all scripts, tools, and functions to identify:
- One-off applications
- Duplicate functionality
- Consolidation opportunities
- Quality issues
"""

import os
import json
import re
from pathlib import Path
from typing import Dict, List, Any, Set
from collections import defaultdict
from datetime import datetime

JARVIS_ROOT = Path(__file__).parent.parent

class ScriptAnalyzer:
    def __init__(self, root_path: Path):
        self.root_path = root_path
        self.scripts = []
        self.tools = []
        self.categories = defaultdict(list)
        self.issues = []
        self.duplicates = defaultdict(list)

    def analyze_file(self, file_path: Path) -> Dict[str, Any]:
        """Analyze a single file and extract metadata"""
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
        except Exception as e:
            return {'error': str(e)}

        rel_path = str(file_path.relative_to(self.root_path))
        ext = file_path.suffix.lower()

        analysis = {
            'path': rel_path,
            'full_path': str(file_path),
            'extension': ext,
            'size': file_path.stat().st_size,
            'modified': datetime.fromtimestamp(file_path.stat().st_mtime).isoformat(),
            'lines': len(content.splitlines()),
        }

        # Extract metadata based on file type
        if ext == '.py':
            analysis.update(self._analyze_python(content, rel_path))
        elif ext == '.ts':
            analysis.update(self._analyze_typescript(content, rel_path))
        elif ext == '.sh':
            analysis.update(self._analyze_shell(content, rel_path))
        elif ext in ['.js', '.mjs']:
            analysis.update(self._analyze_javascript(content, rel_path))

        return analysis

    def _analyze_python(self, content: str, path: str) -> Dict[str, Any]:
        """Analyze Python script"""
        metadata = {
            'type': 'python_script',
            'has_main': '__main__' in content or 'if __name__' in content,
            'has_shebang': content.startswith('#!/'),
            'imports': self._extract_imports(content),
            'functions': self._extract_python_functions(content),
            'classes': self._extract_python_classes(content),
            'docstring': self._extract_docstring(content),
        }

        # Check for date-specific or one-off patterns
        metadata['is_one_off'] = self._is_one_off_python(content, path)
        metadata['category'] = self._categorize_python(path, content)

        return metadata

    def _analyze_typescript(self, content: str, path: str) -> Dict[str, Any]:
        """Analyze TypeScript file"""
        metadata = {
            'type': 'typescript',
            'exports': self._extract_typescript_exports(content),
            'functions': self._extract_typescript_functions(content),
            'is_tool': 'jarvis_' in content or 'mcp_' in content.lower(),
        }

        # Extract tool definitions
        if 'jarvis_' in content:
            metadata['tools'] = self._extract_tool_definitions(content)
            metadata['category'] = 'mcp_tool'
        else:
            metadata['category'] = self._categorize_typescript(path, content)

        return metadata

    def _analyze_shell(self, content: str, path: str) -> Dict[str, Any]:
        """Analyze shell script"""
        metadata = {
            'type': 'shell_script',
            'has_shebang': content.startswith('#!/'),
            'uses_sudo': 'sudo' in content,
            'functions': self._extract_shell_functions(content),
        }

        metadata['is_one_off'] = self._is_one_off_shell(content, path)
        metadata['category'] = self._categorize_shell(path, content)

        return metadata

    def _analyze_javascript(self, content: str, path: str) -> Dict[str, Any]:
        """Analyze JavaScript file"""
        metadata = {
            'type': 'javascript',
            'exports': self._extract_javascript_exports(content),
            'functions': self._extract_javascript_functions(content),
        }
        metadata['category'] = self._categorize_javascript(path, content)
        return metadata

    def _extract_imports(self, content: str) -> List[str]:
        """Extract Python imports"""
        imports = []
        for line in content.splitlines():
            if line.strip().startswith('import ') or line.strip().startswith('from '):
                imports.append(line.strip())
        return imports[:20]  # Limit to first 20

    def _extract_python_functions(self, content: str) -> List[str]:
        """Extract Python function definitions"""
        functions = []
        pattern = r'^def\s+(\w+)\s*\('
        for match in re.finditer(pattern, content, re.MULTILINE):
            functions.append(match.group(1))
        return functions

    def _extract_python_classes(self, content: str) -> List[str]:
        """Extract Python class definitions"""
        classes = []
        pattern = r'^class\s+(\w+)'
        for match in re.finditer(pattern, content, re.MULTILINE):
            classes.append(match.group(1))
        return classes

    def _extract_typescript_functions(self, content: str) -> List[str]:
        """Extract TypeScript function definitions"""
        functions = []
        # Match function, async function, export function, etc.
        pattern = r'(?:export\s+)?(?:async\s+)?function\s+(\w+)\s*\('
        for match in re.finditer(pattern, content):
            functions.append(match.group(1))
        return functions

    def _extract_typescript_exports(self, content: str) -> List[str]:
        """Extract TypeScript exports"""
        exports = []
        pattern = r'export\s+(?:async\s+)?function\s+(\w+)'
        for match in re.finditer(pattern, content):
            exports.append(match.group(1))
        return exports

    def _extract_shell_functions(self, content: str) -> List[str]:
        """Extract shell function definitions"""
        functions = []
        pattern = r'^\s*(\w+)\s*\(\)\s*\{'
        for match in re.finditer(pattern, content, re.MULTILINE):
            functions.append(match.group(1))
        return functions

    def _extract_javascript_functions(self, content: str) -> List[str]:
        """Extract JavaScript function definitions"""
        functions = []
        pattern = r'(?:export\s+)?(?:async\s+)?function\s+(\w+)\s*\('
        for match in re.finditer(pattern, content):
            functions.append(match.group(1))
        return functions

    def _extract_javascript_exports(self, content: str) -> List[str]:
        """Extract JavaScript exports"""
        exports = []
        pattern = r'export\s+(?:async\s+)?function\s+(\w+)'
        for match in re.finditer(pattern, content):
            exports.append(match.group(1))
        return exports

    def _extract_docstring(self, content: str) -> str:
        """Extract docstring from Python file"""
        # Try triple-quoted docstring
        match = re.search(r'"""(.*?)"""', content, re.DOTALL)
        if match:
            return match.group(1).strip()[:200]
        match = re.search(r"'''(.*?)'''", content, re.DOTALL)
        if match:
            return match.group(1).strip()[:200]
        return ""

    def _extract_tool_definitions(self, content: str) -> List[str]:
        """Extract JARVIS MCP tool names"""
        tools = []
        pattern = r'name:\s*["\'](jarvis_\w+)["\']'
        for match in re.finditer(pattern, content):
            tools.append(match.group(1))
        return tools

    def _is_one_off_python(self, content: str, path: str) -> bool:
        """Detect if Python script is a one-off"""
        indicators = [
            # Date-specific patterns
            r'\d{4}-\d{2}-\d{2}',  # Dates in filename or content
            r'november\s+\d{4}|december\s+\d{4}|january\s+\d{4}',
            r'202[0-9]',  # Year references
            # Test/debug patterns
            r'test_\w+\.py$',
            r'debug_\w+\.py$',
            r'check_\w+\.py$',
            # Temporary patterns
            r'temp|tmp|scratch',
        ]

        path_lower = path.lower()
        for pattern in indicators:
            if re.search(pattern, path_lower, re.IGNORECASE):
                return True

        # Check if it's a test file
        if 'test' in path_lower and 'test_' not in path_lower:
            return False  # Test files are OK

        return False

    def _is_one_off_shell(self, content: str, path: str) -> bool:
        """Detect if shell script is a one-off"""
        path_lower = path.lower()
        one_off_patterns = [
            r'test-', r'debug-', r'temp', r'setup-', r'backup-'
        ]
        for pattern in one_off_patterns:
            if re.search(pattern, path_lower):
                return True
        return False

    def _categorize_python(self, path: str, content: str) -> str:
        """Categorize Python script"""
        path_lower = path.lower()

        if 'report' in path_lower or 'generate' in path_lower:
            if 'november' in path_lower or 'december' in path_lower:
                return 'report_generator_one_off'
            return 'report_generator'
        elif 'convert' in path_lower:
            return 'document_converter'
        elif 'migrate' in path_lower:
            return 'migration_script'
        elif 'test' in path_lower:
            return 'test_script'
        elif 'analyze' in path_lower or 'check' in path_lower:
            return 'analysis_script'
        elif 'security' in path_lower:
            return 'security_tool'
        elif 'jira' in path_lower:
            return 'jira_integration'
        elif 'github' in path_lower:
            return 'github_integration'
        elif 'automation' in path_lower:
            return 'automation_script'
        else:
            return 'utility_script'

    def _categorize_typescript(self, path: str, content: str) -> str:
        """Categorize TypeScript file"""
        path_lower = path.lower()

        if 'tool' in path_lower or 'enhanced-tools' in path_lower:
            return 'mcp_tool_definition'
        elif 'wrapper' in path_lower:
            return 'wrapper_library'
        elif 'test' in path_lower:
            return 'test_file'
        elif 'utils' in path_lower:
            return 'utility_library'
        else:
            return 'typescript_module'

    def _categorize_shell(self, path: str, content: str) -> str:
        """Categorize shell script"""
        path_lower = path.lower()

        if 'setup' in path_lower or 'install' in path_lower:
            return 'setup_script'
        elif 'backup' in path_lower:
            return 'backup_script'
        elif 'test' in path_lower:
            return 'test_script'
        elif 'sync' in path_lower:
            return 'sync_script'
        else:
            return 'shell_utility'

    def _categorize_javascript(self, path: str, content: str) -> str:
        """Categorize JavaScript file"""
        return 'javascript_module'

    def scan_directory(self, directory: Path, exclude_dirs: Set[str] = None) -> None:
        """Scan directory for scripts and tools"""
        if exclude_dirs is None:
            exclude_dirs = {'.git', '__pycache__', 'node_modules', '.venv', 'venv', 'dist', 'build'}

        extensions = {'.py', '.ts', '.sh', '.js', '.mjs'}

        for root, dirs, files in os.walk(directory):
            # Skip excluded directories
            dirs[:] = [d for d in dirs if d not in exclude_dirs]

            root_path = Path(root)
            if any(excluded in str(root_path) for excluded in exclude_dirs):
                continue

            for file in files:
                file_path = root_path / file
                if file_path.suffix.lower() in extensions:
                    try:
                        analysis = self.analyze_file(file_path)
                        if 'error' not in analysis:
                            self.scripts.append(analysis)
                            category = analysis.get('category', 'uncategorized')
                            self.categories[category].append(analysis)
                    except Exception as e:
                        self.issues.append({
                            'file': str(file_path),
                            'error': str(e)
                        })

    def find_duplicates(self) -> None:
        """Find duplicate or similar scripts"""
        # Group by function names
        function_groups = defaultdict(list)
        for script in self.scripts:
            functions = script.get('functions', [])
            for func in functions:
                function_groups[func].append(script)

        # Find duplicates
        for func, scripts in function_groups.items():
            if len(scripts) > 1:
                self.duplicates[func] = [s['path'] for s in scripts]

        # Group by similar names
        name_groups = defaultdict(list)
        for script in self.scripts:
            name = Path(script['path']).stem
            # Normalize name (remove dates, variants)
            normalized = re.sub(r'_\d{8}|_\d{4}_\d{2}_\d{2}|_v\d+|_variant', '', name.lower())
            name_groups[normalized].append(script)

        for norm_name, scripts in name_groups.items():
            if len(scripts) > 1:
                paths = [s['path'] for s in scripts]
                if norm_name not in self.duplicates:
                    self.duplicates[f"similar_name_{norm_name}"] = paths

    def generate_report(self) -> Dict[str, Any]:
        """Generate comprehensive inventory report"""
        self.find_duplicates()

        # Identify one-offs
        one_offs = [s for s in self.scripts if s.get('is_one_off', False)]

        # Count by category
        category_counts = {cat: len(scripts) for cat, scripts in self.categories.items()}

        # Identify consolidation opportunities
        consolidation_ops = []

        # Report generators
        report_gens = [s for s in self.scripts if 'report' in s.get('category', '').lower()]
        if len(report_gens) > 1:
            consolidation_ops.append({
                'type': 'report_generators',
                'count': len(report_gens),
                'files': [s['path'] for s in report_gens],
                'recommendation': 'Consolidate into generic report generator'
            })

        # Converters
        converters = [s for s in self.scripts if 'convert' in s.get('category', '').lower()]
        if len(converters) > 1:
            consolidation_ops.append({
                'type': 'document_converters',
                'count': len(converters),
                'files': [s['path'] for s in converters],
                'recommendation': 'Consolidate into unified converter'
            })

        # Test scripts
        test_scripts = [s for s in self.scripts if 'test' in s.get('category', '').lower()]

        return {
            'generated': datetime.now().isoformat(),
            'summary': {
                'total_scripts': len(self.scripts),
                'by_type': {
                    'python': len([s for s in self.scripts if s.get('type') == 'python_script']),
                    'typescript': len([s for s in self.scripts if s.get('type') == 'typescript']),
                    'shell': len([s for s in self.scripts if s.get('type') == 'shell_script']),
                    'javascript': len([s for s in self.scripts if s.get('type') == 'javascript']),
                },
                'by_category': category_counts,
                'one_offs': len(one_offs),
                'duplicates_found': len(self.duplicates),
                'consolidation_opportunities': len(consolidation_ops),
            },
            'categories': {
                cat: [{'path': s['path'], 'size': s['size'], 'lines': s['lines']}
                      for s in scripts[:10]]  # Limit to 10 per category
                for cat, scripts in self.categories.items()
            },
            'one_off_scripts': [
                {'path': s['path'], 'category': s.get('category'), 'reason': 'Date-specific or test pattern'}
                for s in one_offs[:20]
            ],
            'duplicates': dict(list(self.duplicates.items())[:20]),
            'consolidation_opportunities': consolidation_ops,
            'test_scripts': [
                {'path': s['path'], 'functions': s.get('functions', [])}
                for s in test_scripts[:20]
            ],
            'issues': self.issues[:10],
        }

def main():
    """Main execution"""
    print("=" * 80)
    print("JARVIS Scripts and Tools Inventory")
    print("=" * 80)
    print()

    analyzer = ScriptAnalyzer(JARVIS_ROOT)

    # Key directories to scan
    directories = [
        JARVIS_ROOT / 'Automation',
        JARVIS_ROOT / 'scripts',
        JARVIS_ROOT / 'jarvis-mcp-server',
        JARVIS_ROOT / 'Projects' / 'GitHub-MCP-Server' / 'repository-inventory',
        JARVIS_ROOT / 'Integrations',
    ]

    print("Scanning directories...")
    for directory in directories:
        if directory.exists():
            print(f"  Scanning: {directory.relative_to(JARVIS_ROOT)}")
            analyzer.scan_directory(directory)
        else:
            print(f"  Skipping (not found): {directory.relative_to(JARVIS_ROOT)}")

    print(f"\nAnalyzed {len(analyzer.scripts)} files")
    print("Generating report...")

    report = analyzer.generate_report()

    # Save report
    output_file = JARVIS_ROOT / 'Shared-Outputs' / 'system' / 'scripts_and_tools_inventory.json'
    output_file.parent.mkdir(parents=True, exist_ok=True)

    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2, default=str)

    print(f"\n✅ Report saved to: {output_file}")

    # Print summary
    print("\n" + "=" * 80)
    print("SUMMARY")
    print("=" * 80)
    print(f"Total Scripts: {report['summary']['total_scripts']}")
    print(f"  Python: {report['summary']['by_type']['python']}")
    print(f"  TypeScript: {report['summary']['by_type']['typescript']}")
    print(f"  Shell: {report['summary']['by_type']['shell']}")
    print(f"  JavaScript: {report['summary']['by_type']['javascript']}")
    print(f"\nOne-off Scripts: {report['summary']['one_offs']}")
    print(f"Duplicates Found: {report['summary']['duplicates_found']}")
    print(f"Consolidation Opportunities: {report['summary']['consolidation_opportunities']}")

    print("\nTop Categories:")
    for cat, count in sorted(report['summary']['by_category'].items(),
                            key=lambda x: -x[1])[:10]:
        print(f"  {cat}: {count}")

    if report['consolidation_opportunities']:
        print("\n🔧 Consolidation Opportunities:")
        for opp in report['consolidation_opportunities']:
            print(f"  - {opp['type']}: {opp['count']} files")
            print(f"    Recommendation: {opp['recommendation']}")

if __name__ == '__main__':
    main()
