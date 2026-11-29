#!/usr/bin/env php
<?php
/**
 * Test suite for PHP Code Health Checker
 *
 * The checker is invoked as a subprocess (it calls exit() by design).
 */

$passed = 0;
$failed = 0;

function test(string $name, callable $fn): void {
    global $passed, $failed;
    try {
        $fn();
        echo "PASS: {$name}\n";
        $passed++;
    } catch (\Throwable $e) {
        echo "FAIL: {$name} - " . $e->getMessage() . "\n";
        $failed++;
    }
}

function checkerPath(): string {
    return __DIR__ . '/../src/php_health_checker.php';
}

function validFixture(): string {
    return __DIR__ . '/php_health_checker_valid.php';
}

function invalidFixture(): string {
    return __DIR__ . '/php_health_checker_invalid.php';
}

function runChecker(array $args): array {
    $cmd = 'php ' . escapeshellarg(checkerPath());
    foreach ($args as $a) {
        $cmd .= ' ' . escapeshellarg($a);
    }
    $ret = 0;
    $out = [];
    exec($cmd . ' 2>&1', $out, $ret);
    return [$ret, implode("\n", $out)];
}

// Test 1: No arguments should cause exit with code 1
test('Exit code 1 when no arguments', function() {
    [$ret, $output] = runChecker([]);
    if ($ret !== 1) {
        throw new \Exception("Expected exit code 1, got {$ret}");
    }
    if (strpos($output, 'Usage') === false) {
        throw new \Exception("Expected usage message, got: " . var_export($output, true));
    }
});

// Test 2: Non-existent file should exit with code 1
test('Exit code 1 for non-existent file', function() {
    [$ret, $output] = runChecker(['/nonexistent/file.php']);
    if ($ret !== 1) {
        throw new \Exception("Expected exit code 1, got {$ret}");
    }
    if (strpos($output, 'not found') === false) {
        throw new \Exception("Expected not found message, got: " . var_export($output, true));
    }
});

// Test 3: Valid PHP file should exit with code 0
test('Exit code 0 for valid PHP file', function() {
    [$ret, $output] = runChecker([validFixture()]);
    if ($ret !== 0) {
        throw new \Exception("Expected exit code 0, got {$ret}");
    }
    if (strpos($output, 'No syntax errors') === false) {
        throw new \Exception("Expected success message, got: " . $output);
    }
});

// Test 4: Invalid PHP file should produce error output and exit code 1
test('Invalid PHP file produces error output and exit code 1', function() {
    [$ret, $output] = runChecker([invalidFixture()]);
    if ($ret !== 1) {
        throw new \Exception("Expected exit code 1, got {$ret}");
    }
    if (strpos($output, 'error') === false && strpos($output, 'Error') === false) {
        throw new \Exception("Expected error output, got: " . $output);
    }
});

// Test 5: Multiple valid files all pass and exit 0
test('Multiple valid files all pass, exit 0', function() {
    [$ret, $output] = runChecker([validFixture(), validFixture()]);
    if ($ret !== 0) {
        throw new \Exception("Expected exit code 0, got {$ret}. Output: " . $output);
    }
    $okCount = substr_count($output, '[OK]');
    if ($okCount !== 2) {
        throw new \Exception("Expected 2 [OK] lines, got {$okCount}. Output: " . $output);
    }
    if (strpos($output, 'All 2 file(s) passed') === false) {
        throw new \Exception("Expected summary line, got: " . $output);
    }
});

// Test 6: Mixed valid/invalid/missing files: valid still reported, exit 1
test('Mixed valid, invalid, and missing files reports each and exits 1', function() {
    [$ret, $output] = runChecker([validFixture(), invalidFixture(), '/nonexistent/file.php']);
    if ($ret !== 1) {
        throw new \Exception("Expected exit code 1, got {$ret}. Output: " . $output);
    }
    if (strpos($output, '[OK]') === false) {
        throw new \Exception("Expected at least one [OK] line. Output: " . $output);
    }
    $failCount = substr_count($output, '[FAIL]');
    if ($failCount !== 2) {
        throw new \Exception("Expected 2 [FAIL] lines, got {$failCount}. Output: " . $output);
    }
    if (strpos($output, 'not found') === false) {
        throw new \Exception("Expected 'not found' for missing file. Output: " . $output);
    }
});

// Test 7: Unreadable file is reported without aborting the rest of the run
test('Unreadable file among several does not abort remaining checks', function() {
    $unreadable = tempnam(sys_get_temp_dir(), 'chk_unreadable_');
    if ($unreadable === false) {
        throw new \Exception('Could not create temp file for unreadable test');
    }
    file_put_contents($unreadable, "<?php echo 1;\n");
    chmod($unreadable, 0000);
    if (is_readable($unreadable)) {
        // Cannot simulate unreadable as root; skip this scenario honestly.
        chmod($unreadable, 0644);
        unlink($unreadable);
        echo "SKIP: unreadable-file scenario cannot be simulated under current user\n";
        return;
    }
    [$ret, $output] = runChecker([$unreadable, validFixture()]);
    chmod($unreadable, 0644);
    unlink($unreadable);
    if ($ret !== 1) {
        throw new \Exception("Expected exit code 1, got {$ret}. Output: " . $output);
    }
    if (strpos($output, '[FAIL]') === false) {
        throw new \Exception("Expected a [FAIL] line for the unreadable file. Output: " . $output);
    }
    if (strpos($output, '[OK]') === false) {
        throw new \Exception("Expected the valid file to still be checked. Output: " . $output);
    }
});

// Test 8: A directory argument recurses and checks every *.php file inside it
test('Directory argument recurses and checks every PHP file', function() {
    $dir = __DIR__ . '/fixtures_dir';
    [$ret, $output] = runChecker([$dir]);
    // fixtures_dir holds a_valid.php (ok), b_invalid.php (bad), sub/c_valid.php (ok)
    // and notes.txt (ignored). Expect 1 failure overall.
    if ($ret !== 1) {
        throw new \Exception("Expected exit code 1, got {$ret}. Output: " . $output);
    }
    $okCount = substr_count($output, '[OK]');
    $failCount = substr_count($output, '[FAIL]');
    if ($okCount !== 2) {
        throw new \Exception("Expected 2 [OK] lines, got {$okCount}. Output: " . $output);
    }
    if ($failCount !== 1) {
        throw new \Exception("Expected 1 [FAIL] line, got {$failCount}. Output: " . $output);
    }
    if (strpos($output, 'notes.txt') !== false) {
        throw new \Exception("Non-PHP file should be ignored. Output: " . $output);
    }
    if (strpos($output, 'c_valid.php') === false) {
        throw new \Exception("Nested PHP file should be checked. Output: " . $output);
    }
});

// Test 9: Directory argument with only valid PHP files exits 0
test('Directory argument with only valid PHP files exits 0', function() {
    $dir = __DIR__ . '/fixtures_dir/sub';
    [$ret, $output] = runChecker([$dir]);
    if ($ret !== 0) {
        throw new \Exception("Expected exit code 0, got {$ret}. Output: " . $output);
    }
    if (strpos($output, 'c_valid.php') === false) {
        throw new \Exception("Expected nested file to be reported. Output: " . $output);
    }
});

echo "\n{$passed} passed, {$failed} failed\n";
exit($failed > 0 ? 1 : 0);
