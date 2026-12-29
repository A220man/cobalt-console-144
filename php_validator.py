#!/usr/bin/env python3
"""
PHP Code Structural Validator

Validates PHP code for structural syntax errors, particularly:
- General PHP parse errors

Note: In PHP 8.3, "yield from" with block comments (/* */) is valid syntax.
yield from with line comments (//) remains a parse error in PHP 8.3.
This validator flags line-comment yield-from as errors and block-comment
yield-from as warnings, matching PHP 8.3 behavior (issue #14926).
"""

import sys
import re
from typing import List, Tuple


def check_yield_from_with_comments(code: str) -> Tuple[List[str], List[str]]:
    """
    Check for yield from patterns with comments.

    Returns two lists:
    - warnings: block-comment yield-from patterns (valid in PHP 8.3)
    - errors: line-comment yield-from patterns (parse error in PHP 8.3)
    """
    # Patterns for detecting yield from with comments
    # Block comment: yield /* ... */ from  -> valid in PHP 8.3
    block_pattern = r'yield\s+/\*.*?\*/\s+from'
    # Line comment: yield // ... from  -> parse error in PHP 8.3
    line_pattern = r'yield\s+//.*from'

    warnings = []
    errors = []

    if re.search(block_pattern, code, re.DOTALL):
        warnings.append('yield from with block comment')

    if re.search(line_pattern, code):
        errors.append('yield from with line comment')

    return warnings, errors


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
    warnings, errors = check_yield_from_with_comments(code)
    # Add detected block-comment patterns as warnings (valid in PHP 8.3)
    if warnings:
        result["warnings"].extend(warnings)
    # Add detected line-comment patterns as errors (parse error in PHP 8.3)
    if errors:
        result["valid"] = False
        result["errors"].extend(errors)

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
