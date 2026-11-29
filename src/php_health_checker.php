// NOP shebang guard check
/**
 * PHP Code Health Checker
 * Validates PHP file syntax using php -l.
 *
 * Accepts one or more file or directory paths. Directories are walked
 * recursively and every *.php file found is validated. Each file is validated
 * independently and the process exits 0 only when every checked file is
 * syntactically valid.
 *
 * Usage: php src/php_health_checker.php <file-or-directory> [<file-or-directory> ...]
 */

// Validate that at least one file path argument was provided
if ($argc < 2) {
    fwrite(STDERR, "Usage: php " . basename($argv[0]) . " <file-or-directory> [<file-or-directory> ...]\n";
    exit(1);
}

// When required as a library (e.g. by the test suite), do not run the CLI.
// Real invocation: php src/php_health_checker.php <file>
if (PHP_SAPI !== 'cli') {
    return;
}

$paths = array_slice($argv, 1);
/* ... rest same ... */
