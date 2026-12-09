<?php
// Password gate for /videos (The maths of Isurus) and /werft. Apache sends every request to those folders here
// until the visitor has the gate cookie (see .htaccess). Same password as /stats (STATS_PASSWORD secret).
// The cookie holds a token only the server can work out, and Apache checks it, so the files themselves
// (videos with seeking, the game) are still served directly by Apache once you're in.

header('Cache-Control: no-store');
header('X-Robots-Tag: noindex');

$keyFile = __DIR__ . '/stats-key.php';
$hash = is_file($keyFile) ? (string) (include $keyFile) : '';
$path = (string) ($_SERVER['REDIRECT_URL'] ?? '/');
if (!preg_match('#^/(videos|werft)([A-Za-z0-9/._-]*)$#', $path)) $path = '/team/';

$err = '';
if ($hash === '') {
    http_response_code(503);
    $err = 'Password not set up yet (STATS_PASSWORD secret).';
} elseif ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $pw = (string) ($_POST['pw'] ?? '');
    if (hash_equals($hash, hash('sha256', $pw))) {
        setcookie('hsrw_gate', hash('sha256', $hash . '|gate'), [
            'expires' => time() + 30 * 86400, 'path' => '/', 'secure' => true, 'httponly' => true, 'samesite' => 'Lax',
        ]);
        header('Location: ' . $path, true, 303);
        exit;
    }
    usleep(500000);
    http_response_code(401);
    $err = 'Wrong password.';
} else {
    http_response_code(401);
}
?><!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow"><title>Password · HSRW Submarine Team</title>
<link rel="icon" href="/favicon.ico">
<style>
body{margin:0;min-height:100vh;display:grid;place-items:center;background:#02070e;color:#e8e8e8;font:16px/1.5 system-ui,sans-serif}
form{width:min(360px,90vw);background:#060d16;border:1px solid #1e2a38;border-radius:14px;padding:28px}
h1{font-weight:400;font-size:22px;margin:0 0 6px}p{color:#9fb0c0;margin:0 0 18px;font-size:14px}
input,button{width:100%;box-sizing:border-box;font:inherit;padding:11px 12px;border-radius:8px;border:1px solid #2a3a4c;background:#02070e;color:#fff}
button{margin-top:10px;background:#338ced;border-color:#338ced;color:#fff;cursor:pointer;font-weight:600}
.e{color:#ff8a6b;margin:10px 0 0;font-size:14px}
</style></head><body>
<form method="post" action="<?= htmlspecialchars($path, ENT_QUOTES) ?>">
<h1>Team only</h1><p>This page needs the team password.</p>
<input type="password" name="pw" placeholder="Password" autocomplete="current-password" autofocus required>
<button type="submit">Open</button>
<?php if ($err): ?><div class="e"><?= htmlspecialchars($err) ?></div><?php endif; ?>
</form></body></html>
