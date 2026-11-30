<?php
// Cookieless visit counter. Called by a small script on every page (navigator.sendBeacon).
// No cookies, no IP stored: a visitor is a hash of IP + browser + a random salt that changes every day,
// so the same person is only recognisable within one day and never across days.
// Data goes to api/data/stats/YYYY-MM.jsonl (blocked from the web, never touched by deploys).

header('Cache-Control: no-store');
if ($_SERVER['REQUEST_METHOD'] !== 'POST') { http_response_code(405); exit; }

$ua = $_SERVER['HTTP_USER_AGENT'] ?? '';
if ($ua === '' || preg_match('/bot|crawl|spider|slurp|preview|whatsapp|facebookexternalhit|headless|lighthouse|curl|wget|python/i', $ua)) {
    http_response_code(204); exit;
}

$in = json_decode((string) file_get_contents('php://input', false, null, 0, 2000), true);
if (!is_array($in)) { http_response_code(400); exit; }

$path = substr(preg_replace('#[^A-Za-z0-9/._-]#', '', (string) ($in['p'] ?? '/')), 0, 80) ?: '/';
$path = preg_replace('#/index\.html$#', '/', $path);

// Source: utm_source / ?ref= if given, else the referring site's host (own site = internal)
$src = strtolower(substr(preg_replace('/[^A-Za-z0-9._-]/', '', (string) ($in['s'] ?? '')), 0, 40));
if ($src === '') {
    $host = strtolower((string) parse_url((string) ($in['r'] ?? ''), PHP_URL_HOST));
    $host = preg_replace('/^(www\.|m\.|l\.|lm\.)/', '', $host);
    if ($host === '' ) $src = 'direct';
    elseif (str_ends_with($host, 'hsrwsubmarine.de')) $src = 'internal';
    elseif (str_contains($host, 'instagram')) $src = 'instagram';
    elseif (str_contains($host, 'whatsapp')) $src = 'whatsapp';
    elseif (str_contains($host, 'linkedin') || $host === 'lnkd.in') $src = 'linkedin';
    elseif (str_contains($host, 'facebook')) $src = 'facebook';
    elseif (preg_match('/(^|\.)google\./', $host)) $src = 'google';
    elseif (str_contains($host, 'bing.')) $src = 'bing';
    else $src = substr($host, 0, 60);
}

$dev = preg_match('/iPad|Tablet/i', $ua) ? 'tablet' : (preg_match('/Mobi|Android|iPhone/i', $ua) ? 'mobile' : 'desktop');
$br = preg_match('/Edg\//', $ua) ? 'Edge' : (preg_match('/OPR\/|Opera/', $ua) ? 'Opera' : (preg_match('/SamsungBrowser/', $ua) ? 'Samsung' :
      (preg_match('/Instagram/', $ua) ? 'Instagram app' : (preg_match('/Firefox\//', $ua) ? 'Firefox' :
      (preg_match('/Chrome\/|CriOS/', $ua) ? 'Chrome' : (preg_match('/Safari\//', $ua) ? 'Safari' : 'Other'))))));
$os = preg_match('/iPhone|iPad|iOS/', $ua) ? 'iOS' : (preg_match('/Android/', $ua) ? 'Android' : (preg_match('/Windows/', $ua) ? 'Windows' :
      (preg_match('/Mac OS X|Macintosh/', $ua) ? 'macOS' : (preg_match('/Linux|CrOS/', $ua) ? 'Linux' : 'Other'))));
$lang = strtolower(substr((string) ($_SERVER['HTTP_ACCEPT_LANGUAGE'] ?? ''), 0, 2));
$lang = preg_match('/^[a-z]{2}$/', $lang) ? $lang : '';

$dir = __DIR__ . '/data/stats';
if (!is_dir($dir)) @mkdir($dir, 0700, true);

$tz = new DateTimeZone('Europe/Berlin');
$now = new DateTime('now', $tz);
$day = $now->format('Y-m-d');
$saltFile = "$dir/salt-$day";
$salt = @file_get_contents($saltFile);
if (!$salt) {
    foreach (glob("$dir/salt-*") ?: [] as $old) @unlink($old); // forget yesterday's salt
    $keep = (clone $now)->modify('first day of this month')->modify('-24 months')->format('Y-m');
    foreach (glob("$dir/*.jsonl") ?: [] as $f) if (basename($f, '.jsonl') < $keep) @unlink($f); // keep at most 24 months
    $salt = bin2hex(random_bytes(16));
    @file_put_contents($saltFile, $salt, LOCK_EX);
    $salt = @file_get_contents($saltFile) ?: $salt;
}
$vid = substr(hash('sha256', $salt . ($_SERVER['REMOTE_ADDR'] ?? '') . $ua), 0, 12);

$w = (int) ($in['w'] ?? 0);
$row = ['t' => $now->getTimestamp(), 'p' => $path, 's' => $src, 'd' => $dev, 'b' => $br, 'o' => $os, 'l' => $lang, 'v' => $vid, 'w' => max(0, min($w, 10000))];
@file_put_contents("$dir/" . $now->format('Y-m') . '.jsonl', json_encode($row, JSON_UNESCAPED_SLASHES) . "\n", FILE_APPEND | LOCK_EX);
http_response_code(204);
