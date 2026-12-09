<?php
// Password gate for /videos (The maths of Isurus) and /werft. Apache sends every request for those folders here (.htaccess).
// The browser asks for a password (any user name), checked against the same password as /stats (STATS_PASSWORD secret).
// If it's right, this file serves the requested file itself, with video seeking (Range) support.

header('X-Robots-Tag: noindex');
header('Cache-Control: private, no-store');

$keyFile = __DIR__ . '/stats-key.php';
$hash = is_file($keyFile) ? (string) (include $keyFile) : '';

function deny($why, $msg) {
    header('X-Gate: ' . $why);
    header('X-Gate-Seen: ' . implode(',', array_keys(function_exists('getallheaders') ? getallheaders() : [])) . ' | env:' . implode(',', array_filter(array_keys($_SERVER), fn($k) => stripos($k, 'auth') !== false)));
    header('WWW-Authenticate: Basic realm="HSRW Submarine Team (any user name)", charset="UTF-8"');
    http_response_code(401);
    echo '<!DOCTYPE html><meta charset="utf-8"><meta name="robots" content="noindex"><title>Team only</title>'
       . '<body style="font:16px system-ui;background:#02070e;color:#e8e8e8;display:grid;place-items:center;min-height:100vh;margin:0">'
       . '<p>' . htmlspecialchars($msg) . '</p>';
    exit;
}

if ($hash === '') { http_response_code(503); echo 'Password not set up yet.'; exit; }

$pw = $_SERVER['PHP_AUTH_PW'] ?? null;
if ($pw === null) {
    $h = $_SERVER['HTTP_AUTHORIZATION'] ?? $_SERVER['REDIRECT_HTTP_AUTHORIZATION'] ?? '';
    if (stripos($h, 'basic ') === 0) {
        $d = base64_decode(substr($h, 6), true);
        if ($d !== false && strpos($d, ':') !== false) $pw = substr($d, strpos($d, ':') + 1);
    }
}
if ($pw === null) deny('no-credentials', 'This page is for the team. Enter the team password (any user name).');
if (!hash_equals($hash, hash('sha256', $pw))) { usleep(500000); deny('bad-password', 'Wrong password.'); }

// ---- serve the file ----
$root = realpath(__DIR__ . '/..');
$url = rawurldecode((string) parse_url((string) ($_SERVER['REDIRECT_URL'] ?? $_SERVER['REQUEST_URI'] ?? '/'), PHP_URL_PATH));
if (!preg_match('#^/(videos|werft)(/|$)#', $url)) { http_response_code(404); exit; }
$file = realpath($root . $url);
if ($file !== false && is_dir($file)) {
    if (substr($url, -1) !== '/') { header('Location: ' . $url . '/', true, 301); exit; }
    $file = realpath($file . '/index.html');
}
$ok = $file !== false && is_file($file) && strpos($file, $root . DIRECTORY_SEPARATOR) === 0
   && preg_match('#^' . preg_quote($root, '#') . '[\\\\/](videos|werft)[\\\\/]#', $file);
if (!$ok) { http_response_code(404); header('Content-Type: text/plain'); echo 'Not found'; exit; }

$types = ['html' => 'text/html; charset=utf-8', 'css' => 'text/css', 'js' => 'text/javascript', 'json' => 'application/json',
  'mp4' => 'video/mp4', 'webm' => 'video/webm', 'webp' => 'image/webp', 'png' => 'image/png', 'jpg' => 'image/jpeg',
  'jpeg' => 'image/jpeg', 'svg' => 'image/svg+xml', 'gif' => 'image/gif', 'ico' => 'image/x-icon', 'woff2' => 'font/woff2',
  'txt' => 'text/plain; charset=utf-8', 'vtt' => 'text/vtt', 'md' => 'text/plain; charset=utf-8'];
$ext = strtolower(pathinfo($file, PATHINFO_EXTENSION));
header('Content-Type: ' . ($types[$ext] ?? 'application/octet-stream'));
header('Accept-Ranges: bytes');

$size = filesize($file); $start = 0; $end = $size - 1;
if (isset($_SERVER['HTTP_RANGE']) && preg_match('/bytes=(\d*)-(\d*)/', $_SERVER['HTTP_RANGE'], $m) && ($m[1] !== '' || $m[2] !== '')) {
    if ($m[1] === '') { $start = max(0, $size - (int) $m[2]); }
    else { $start = (int) $m[1]; if ($m[2] !== '') $end = min($end, (int) $m[2]); }
    if ($start > $end || $start >= $size) { header('Content-Range: bytes */' . $size); http_response_code(416); exit; }
    http_response_code(206);
    header("Content-Range: bytes $start-$end/$size");
}
header('Content-Length: ' . ($end - $start + 1));
if ($_SERVER['REQUEST_METHOD'] === 'HEAD') exit;
$fh = fopen($file, 'rb'); fseek($fh, $start); $left = $end - $start + 1;
while ($left > 0 && !feof($fh)) { $buf = fread($fh, min(65536, $left)); echo $buf; $left -= strlen($buf); flush(); }
fclose($fh);
