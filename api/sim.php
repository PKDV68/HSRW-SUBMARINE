<?php
// Shared storage for the performance simulator at /sim (same team code as /trim, separate folder).
// Each team code maps to its own private folder under api/data/ (blocked from the web by api/.htaccess),
// so the code works like a shared password: without it you can't list or change anything.

const MAX_BYTES = 500000;
const ID_RE = '/^[A-Za-z0-9_-]{8,64}$/';

header('Content-Type: application/json');
header('Cache-Control: no-store');

function out($data, $status = 200) {
    http_response_code($status);
    echo json_encode($data, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
    exit;
}

function now_iso() {
    return (new DateTime('now', new DateTimeZone('UTC')))->format('Y-m-d\TH:i:s.v\Z');
}

$code = $_SERVER['HTTP_X_TEAM_CODE'] ?? '';
$len = mb_strlen($code);
if ($len < 8 || $len > 80) out(['error' => 'Team code must be 8–80 characters'], 401);

$dir = __DIR__ . '/data/sim-' . substr(hash('sha256', 'hsrw-sim:' . $code), 0, 40);

try {
    $method = $_SERVER['REQUEST_METHOD'];

    if ($method === 'GET') {
        $rows = [];
        foreach (is_dir($dir) ? (glob($dir . '/*.json') ?: []) : [] as $f) {
            $row = json_decode((string) @file_get_contents($f));
            if ($row) $rows[] = $row;
        }
        out($rows);
    }

    if ($method === 'PUT') {
        $text = file_get_contents('php://input', false, null, 0, MAX_BYTES + 1);
        if (strlen($text) > MAX_BYTES) out(['error' => 'Configuration too large'], 413);
        $row = json_decode($text);
        if (!is_object($row)) out(['error' => 'Invalid JSON'], 400);
        $id = (string) ($row->id ?? '');
        if (!preg_match(ID_RE, $id)) out(['error' => 'Invalid id'], 400);
        $clean = [
            'id' => $id,
            'name' => mb_substr((string) ($row->name ?? '') ?: 'Untitled', 0, 120),
            'data' => (isset($row->data) && is_object($row->data)) ? $row->data : new stdClass(),
            'updated_by' => mb_substr((string) ($row->updated_by ?? ''), 0, 40),
            'updated_at' => now_iso(),
        ];
        if (!is_dir($dir) && !mkdir($dir, 0700, true) && !is_dir($dir)) throw new Exception('cannot create folder');
        $tmp = $dir . '/.' . $id . '.' . bin2hex(random_bytes(4));
        if (file_put_contents($tmp, json_encode($clean, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES)) === false
            || !rename($tmp, $dir . '/' . $id . '.json')) throw new Exception('cannot write');
        out(['ok' => true, 'updated_at' => $clean['updated_at']]);
    }

    if ($method === 'DELETE') {
        $id = (string) ($_GET['id'] ?? '');
        if (!preg_match(ID_RE, $id)) out(['error' => 'Invalid id'], 400);
        @unlink($dir . '/' . $id . '.json');
        out(['ok' => true]);
    }

    out(['error' => 'Method not allowed'], 405);
} catch (Throwable $e) {
    out(['error' => 'Storage error: ' . $e->getMessage()], 500);
}
