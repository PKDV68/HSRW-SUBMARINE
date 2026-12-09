<?php
// Password gate for /videos (The maths of Isurus) and /werft. Apache sends every request for those folders here (.htaccess).
// A login page asks for the team password (same as /stats, STATS_PASSWORD secret) and sets a 30-day cookie that this file
// checks itself; a Basic password also works for scripts. When allowed in, it serves the file with video seeking (Range).

header('X-Robots-Tag: noindex');
header('Cache-Control: private, no-store');

$keyFile = __DIR__ . '/stats-key.php';
$hash = is_file($keyFile) ? (string) (include $keyFile) : '';

if ($hash === '') { http_response_code(503); echo 'Password not set up yet.'; exit; }

$url = rawurldecode((string) parse_url((string) ($_SERVER['REQUEST_URI'] ?? '/'), PHP_URL_PATH));
if (!preg_match('#^/(videos|werft)(/|$)#', $url)) { http_response_code(404); exit; }
$token = hash('sha256', $hash . '|gate');

function login_page($url, $err) {
    $name = strpos($url, '/werft') === 0 ? 'SUB WERFT' : 'The maths of Isurus';
    http_response_code(401);
    ?><!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow"><title>Team only · HSRW Submarine</title>
<link rel="icon" href="/favicon.ico" sizes="any"><link rel="stylesheet" href="/fonts/fonts.css">
<style>
:root{--bg:#030f1c;--card:#061a2e;--line:#0f2a42;--text:#fff;--dim:#9db2c6;--accent:#4fd1e8}
*{box-sizing:border-box}
body{margin:0;min-height:100vh;display:grid;place-items:center;padding:20px;color:var(--text);font:15px/1.5 'Inter',system-ui,sans-serif;
 background:radial-gradient(900px 500px at 50% -10%,rgba(74,154,240,.18),transparent 70%),radial-gradient(700px 500px at 90% 110%,rgba(79,209,232,.10),transparent 70%),var(--bg)}
.card{width:min(380px,100%);background:var(--card);border:1px solid var(--line);border-radius:14px;padding:30px 28px;box-shadow:0 20px 60px rgba(0,0,0,.45)}
.eye{font:600 12px/1 'Inter',sans-serif;letter-spacing:.2em;text-transform:uppercase;color:var(--accent);margin:0 0 12px}
h1{font:600 32px/1.1 'Barlow Condensed',sans-serif;letter-spacing:.03em;text-transform:uppercase;margin:0 0 6px}
p{color:var(--dim);margin:0 0 20px}
.f{position:relative}
input{width:100%;background:var(--bg);border:1px solid var(--line);color:var(--text);font:inherit;padding:12px 44px 12px 14px;border-radius:9px;outline:0}
input:focus{border-color:#4a9af0;box-shadow:0 0 0 3px rgba(74,154,240,.18)}
.eyeb{position:absolute;right:6px;top:50%;transform:translateY(-50%);background:none;border:0;color:var(--dim);cursor:pointer;padding:8px;font-size:12px}
.go{width:100%;margin-top:14px;background:#1e6fd9;color:#fff;border:0;border-radius:9px;padding:12px;font:600 15px 'Inter',sans-serif;cursor:pointer}
.go:hover{background:#2a7fe8}
.err{color:#ff8a6b;margin:12px 0 0;min-height:1.4em;font-size:14px}
.back{display:block;text-align:center;margin-top:18px;color:var(--dim);font-size:13px;text-decoration:none}
.back:hover{color:var(--text)}
</style></head><body>
<form class="card" method="post" action="<?= htmlspecialchars($url, ENT_QUOTES) ?>">
  <div class="eye">HSRW Submarine Team</div>
  <h1><?= htmlspecialchars($name) ?></h1>
  <p>This page is for the team. Enter the team password to open it.</p>
  <div class="f">
    <input type="password" name="pw" id="pw" placeholder="Team password" autocomplete="current-password" autofocus required>
    <button type="button" class="eyeb" onclick="var i=document.getElementById('pw');i.type=i.type==='password'?'text':'password';this.textContent=i.type==='password'?'Show':'Hide'">Show</button>
  </div>
  <button class="go" type="submit">Open</button>
  <div class="err"><?= htmlspecialchars($err) ?></div>
  <a class="back" href="/">&larr; hsrwsubmarine.de</a>
</form></body></html><?php
    exit;
}

// Who is allowed in: the login cookie, or (for scripts) a Basic password
$ok = isset($_COOKIE['hsrw_gate']) && hash_equals($token, (string) $_COOKIE['hsrw_gate']);
if (!$ok) {
    $pw = $_SERVER['PHP_AUTH_PW'] ?? null;
    if ($pw === null) {
        // IONOS hides the header from PHP; mod_rewrite hands it over as (REDIRECT_)*HTTP_AUTHORIZATION
        $h = '';
        foreach ($_SERVER as $k => $v) if (is_string($v) && $v !== '' && preg_match('/HTTP_AUTHORIZATION$/', $k)) { $h = $v; break; }
        if (stripos($h, 'basic ') === 0) {
            $d = base64_decode(substr($h, 6), true);
            if ($d !== false && strpos($d, ':') !== false) $pw = substr($d, strpos($d, ':') + 1);
        }
    }
    if ($pw === null && $_SERVER['REQUEST_METHOD'] === 'POST') $pw = (string) ($_POST['pw'] ?? '');
    if ($pw !== null) {
        if (hash_equals($hash, hash('sha256', $pw))) {
            if ($_SERVER['REQUEST_METHOD'] === 'POST') {
                setcookie('hsrw_gate', $token, ['expires' => time() + 30 * 86400, 'path' => '/', 'secure' => true, 'httponly' => true, 'samesite' => 'Lax']);
                header('Location: ' . $url, true, 303);
                exit;
            }
            $ok = true;
        } else {
            usleep(500000);
            login_page($url, 'Wrong password, try again.');
        }
    }
}
if (!$ok) login_page($url, '');

// ---- serve the file ----
$root = realpath(__DIR__ . '/..');
$file = realpath($root . $url);
if ($file !== false && is_dir($file)) {
    if (substr($url, -1) !== '/') { header('Location: ' . $url . '/', true, 301); exit; }
    $file = realpath($file . '/index.html');
}
$fileOk = $file !== false && is_file($file) && strpos($file, $root . DIRECTORY_SEPARATOR) === 0
   && preg_match('#^' . preg_quote($root, '#') . '[\\\\/](videos|werft)[\\\\/]#', $file);
if (!$fileOk) { http_response_code(404); header('Content-Type: text/plain'); echo 'Not found'; exit; }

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
