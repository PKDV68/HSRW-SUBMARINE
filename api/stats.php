<?php
// Aggregated visitor stats for /stats. Needs the stats password (x-stats-key header).
// The password's SHA-256 is written to api/stats-key.php by the deploy, from the STATS_PASSWORD repo secret.

header('Content-Type: application/json');
header('Cache-Control: no-store');
header('X-Robots-Tag: noindex');

function out($d, $s = 200) { http_response_code($s); echo json_encode($d, JSON_UNESCAPED_SLASHES); exit; }

$keyFile = __DIR__ . '/stats-key.php';
$hash = is_file($keyFile) ? (string) (include $keyFile) : '';
if ($hash === '') out(['error' => 'Stats password not set up (STATS_PASSWORD secret)'], 503);
$key = $_SERVER['HTTP_X_STATS_KEY'] ?? '';
if (!hash_equals($hash, hash('sha256', $key))) { usleep(400000); out(['error' => 'Wrong password'], 401); }

$days = max(1, min(366, (int) ($_GET['days'] ?? 30)));
$tz = new DateTimeZone('Europe/Berlin');
$end = new DateTime('today', $tz);
$start = (clone $end)->modify('-' . ($days - 1) . ' days');
$from = $start->getTimestamp();

$daily = [];
for ($d = clone $start; $d <= $end; $d->modify('+1 day')) $daily[$d->format('Y-m-d')] = ['views' => 0, 'v' => []];
$hours = array_fill(0, 24, 0);
$pages = $src = $dev = $br = $os = $lang = [];
$visitors = [];
$views = 0;

$dir = __DIR__ . '/data/stats';
$m = (clone $start)->modify('first day of this month');
for (; $m <= $end; $m->modify('+1 month')) {
    $f = "$dir/" . $m->format('Y-m') . '.jsonl';
    if (!is_file($f)) continue;
    $h = fopen($f, 'r');
    while (($line = fgets($h)) !== false) {
        $r = json_decode($line, true);
        if (!$r || $r['t'] < $from) continue;
        $dt = (new DateTime('@' . $r['t']))->setTimezone($tz);
        $dk = $dt->format('Y-m-d');
        if (!isset($daily[$dk])) continue;
        $views++;
        $daily[$dk]['views']++;
        $daily[$dk]['v'][$r['v']] = 1;
        $visitors[$dk . $r['v']] = 1;
        $hours[(int) $dt->format('G')]++;
        foreach ([['p', &$pages], ['s', &$src], ['d', &$dev], ['b', &$br], ['o', &$os], ['l', &$lang]] as [$k, &$arr]) {
            $val = $r[$k] ?? '';
            if ($val === '') $val = 'unknown';
            $arr[$val] = ($arr[$val] ?? 0) + 1;
        }
        unset($arr);
    }
    fclose($h);
}

$top = function ($a, $n = 10) { arsort($a); return array_map(fn($k, $v) => ['k' => (string) $k, 'n' => $v], array_keys(array_slice($a, 0, $n, true)), array_slice($a, 0, $n, true)); };
out([
    'days' => $days,
    'views' => $views,
    'visitors' => count($visitors), // unique visitors per day, summed (people can't be followed across days)
    'daily' => array_map(fn($k, $v) => ['day' => $k, 'views' => $v['views'], 'visitors' => count($v['v'])], array_keys($daily), $daily),
    'hours' => $hours,
    'pages' => $top($pages),
    'sources' => $top($src),
    'devices' => $top($dev),
    'browsers' => $top($br),
    'os' => $top($os),
    'languages' => $top($lang),
]);
