#!/usr/bin/env python3
"""
Pre-commit hook to block eval() and exec() usage for security reasons.
"""
import sys
import re
from pathlib import Path


def check_for_eval_exec(file_path: Path) -> bool:
    """Check if file contains eval() or exec() calls."""
    try:
        content = file_path.read_text(encoding='utf-8')
        # Check for eval( or exec( patterns
        if re.search(r'\beval\s*\(', content) or re.search(r'\bexec\s*\(', content):
            return True
    except Exception as e:
        print(f"Error reading {file_path}: {e}", file=sys.stderr)
    return False


def main():
    """Main function to check staged files."""
    # Get list of files from git diff --cached
    import subprocess
    try:
        result = subprocess.run(
            ['git', 'diff', '--cached', '--name-only', '--diff-filter=ACM'],
            capture_output=True,
            text=True,
            check=True
        )
        files = [line.strip() for line in result.stdout.splitlines() if line.strip()]
    except subprocess.CalledProcessError:
        # If git command fails, exit silently (might not be in a git repo)
        return 0
    except FileNotFoundError:
        # Git not found, skip check
        return 0
    
    violations = []
    for file_str in files:
        file_path = Path(file_str)
        # Only check Python files
        if file_path.suffix in ('.py', '.pyw'):
            if check_for_eval_exec(file_path):
                violations.append(str(file_path))
    
    if violations:
        print("ERROR: eval() or exec() usage detected. This is not allowed for security reasons.")
        print("Files with violations:")
        for v in violations:
            print(f"  - {v}")
        return 1
    
    return 0


if __name__ == '__main__':
    sys.exit(main())

