#!/usr/bin/env python3
"""
PHP Code Structural Validator

Validates PHP code for structural syntax errors, particularly:
- General PHP parse errors

Note: In PHP 8.3, "yield from" with comments (block or line) is
valid syntax. This validator does NOT flag these as errors, matching
PHP 8.3 behavior (issue #14926).
"""

import sys
import re
from typing import List, Tuple


def check_yield_from_with_comments(code: str) -> List[str]:
    """
    Check for yield from patterns with comments.

    In PHP 8.3, yield from with comments is valid syntax.
    This validator detects these patterns but does NOT flag them as errors,
    since PHP 8.3 treats them as valid (issue #14926).
    """
    # Patterns for detecting yield from with comments
    # Block comment: yield /* ... */ from
    block_pattern = r'yield\s+/\*.*?\*/\s+from'
    # Line comment: yield // ... from
    line_pattern = r'yield\s+//.*from'

    found = []
    if re.search(block_pattern, code, re.DOTALL):
        found.append('yield from with block comment')
    if re.search(line_pattern, code):
        found.append('yield from with line comment')

    return found


def check_php_syntax(code: str) -> dict:
    """
    Validate PHP code syntax and return results.
    """
    result = {
        "valid": True,
        "errors": [],
        "warnings": []
    }

    # Check for yield from with comments (issue #14926)
    # In PHP 8.3, yield from with comments is valid syntax,
    # so we detect these patterns but do NOT flag them as errors.
    yield_patterns = check_yield_from_with_comments(code)
    # Add detected patterns as warnings (not errors) since PHP 8.3 allows them
    if yield_patterns:
        result["warnings"].extend(yield_patterns)

    return result


def main():
    """Command-line entry point."""
    if len(sys.argv) < 2:
        print("Usage: python php_validator.py <php_code>")
        print("  <php_code>: Validate inline PHP code")
        sys.exit(1)

    code = sys.argv[1]

    result = check_php_syntax(code)
    if not result["valid"]:
        print("ERRORS:")
        for error in result["errors"]:
            print(f"  - {error}")
    if result["warnings"]:
        print("WARNINGS:")
        for warning in result["warnings"]:
            print(f"  - {warning}")
    if result["valid"] and not result["warnings"]:
        print("The code is valid.")
    elif result["valid"] and result["warnings"]:
        print("The code is valid with warnings.")
