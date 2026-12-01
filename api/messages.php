<?php
// Messages from the contact form, for the Messages tab on /stats. Needs the stats password.
header('Content-Type: application/json');
header('Cache-Control: no-store');
header('X-Robots-Tag: noindex');
function out($d, $s = 200) { http_response_code($s); echo json_encode($d, JSON_UNESCAPED_UNICODE); exit; }

$keyFile = __DIR__ . '/stats-key.php';
$hash = is_file($keyFile) ? (string) (include $keyFile) : '';
if ($hash === '') out(['error' => 'Stats password not set up (STATS_PASSWORD secret)'], 503);
if (!hash_equals($hash, hash('sha256', $_SERVER['HTTP_X_STATS_KEY'] ?? ''))) { usleep(400000); out(['error' => 'Wrong password'], 401); }

$rows = [];
foreach (glob(__DIR__ . '/data/messages/*.jsonl') ?: [] as $f) {
    foreach (file($f, FILE_IGNORE_NEW_LINES | FILE_SKIP_EMPTY_LINES) ?: [] as $line) {
        $r = json_decode($line, true);
        if ($r) $rows[] = $r;
    }
}
usort($rows, fn($a, $b) => strcmp($b['time'], $a['time']));
out(array_slice($rows, 0, 500));
