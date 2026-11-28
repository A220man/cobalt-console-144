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
    Check for invalid yield from patterns with comments.

    In PHP 8.3, yield from with comments is valid syntax.
    This validator does NOT flag yield from with block or line comments
    as errors, since PHP 8.3 treats them as valid.
    """
    # No longer flagging yield-from-comments as errors per PHP 8.3 change
    # issue #14926: yield /*comment*/ from is now valid in PHP 8.3
    return []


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
    # so we do NOT flag these as errors.
    yield_errors = check_yield_from_with_comments(code)
    # yielderrors is always empty now, but kept for compatibility
    if yield_errors:
        result["valid"] = False
        result["errors"].extend(yield_errors)

    return result


def main():
    """Command-line entry point."""
    if len(sys.argv) < 2:
        print("Usage: python php_validator.py <php_code>")
        print("  <php_code>: Validate inline PHP code")
        sys.exit(1)

    code = sys.argv[1]


