"""Unit tests for the PHP code validator."""

import sys
sys.path.insert(0, "/var/lib/alan-portfolio/workspaces/ryan/cobalt-console-144")

from php_validator import check_php_syntax, check_yield_from_with_comments
import pytest

class TestPHPValidator:
    """Test cases for PHP code validation."""
    def test_valid_php_syntax(self):
        """Valid PHP code should pass validation."""
        code = "<?php\n$x = 1;\nreturn $x;\n"
        result = check_php_syntax(code)
        assert result["valid"] is True, f"Expected valid, got: {result}"
    def test_invalid_yield_from_with_comment(self):
        """yield /* comment */ from should NOT be flagged as error (PHP 8.3 allows it)."""
        code = "function gen() { yield /* comment */ from gen2(); }"
        result = check_php_syntax(code)
        assert result["valid"] is True, f"Expected valid for yield from with comment (PHP 8.3), got: {result}"
    def test_valid_yield_from_no_comment(self):
        """yield from without comment should be valid."""
        code = "function gen() { yield from gen2(); }"
        result = check_php_syntax(code)
        assert result["valid"] is True, f"Expected valid for clean yield from, got: {result}"
    def test_yield_with_single_line_comment(self):
        """yield // comment from IS a parse error in PHP 8.3."""
        code = "function gen() { yield // comment from gen2(); }"
        result = check_php_syntax(code)
        assert result["valid"] is False, f"Expected invalid (PHP 8.3 parse error), got: {result}"
    def test_basic_structural_check(self):
        """Validator should not flag yield-from-block-comment patterns as errors (PHP 8.3)."""
        code = "function gen() { yield /* comment */ from gen2(); }"
        result = check_php_syntax(code)
        assert result["valid"] is True, f"Expected valid (PHP 8.3), got: {result}"
    def test_simple_assignment(self):
        """Simple valid assignment."""
        code = "$x = 42;"
        result = check_php_syntax(code)
        assert result["valid"] is True, f"Expected valid, got: {result}"
    def test_multiple_yield_from_patterns(self):
        """Multiple yield from patterns - block comment valid, line comment error (PHP 8.3)."""
        code = """
function g1() { yield from gen1(); }
function g2() { yield /* comment */ from gen2(); }
function g3() { yield from gen3(); }
        """
        result = check_php_syntax(code)
        # g2 has block comment - valid; g1 and g3 have no comments - valid
        # g3 with line comment would be invalid but it doesn't have one
        comment_errors = [e for e in result["errors"] if "comment" in e.lower()]
        # Only line-comment yield-from should be errors; block comments are warnings
        assert len(comment_errors) == 0, f"Expected 0 comment errors (PHP 8.3 block comments valid), got: {result}"
    def test_main_with_valid_code(self):
        """Test that main() outputs correctly for valid code."""
        import subprocess
        result = subprocess.run([
            "python3", "cli_entry.py", "<?php $x = 1;"],
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0
        assert "The code is valid." in result.stdout
    def test_main_with_yield_from_block_comment(self):
        """Test that main() reports warning for yield from with block comment."""
        import subprocess
        result = subprocess.run([
            "python3", "cli_entry.py", "function gen() { yield /* comment */ from gen2(); }"],
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0
        assert "WARNINGS:" in result.stdout
        assert "yield from with block comment" in result.stdout
    def test_main_with_yield_from_line_comment(self):
        """Test that main() reports error for yield from with line comment (PHP 8.3 rejects it)."""
        import subprocess
        result = subprocess.run([
            "python3", "cli_entry.py", "function gen() { yield // comment from gen2(); }"],
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0
        assert "ERRORS:" in result.stdout
        assert "yield from with line comment" in result.stdout

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
