<?php
// Contact / join form on the home page. Saves each message on the server (api/data/messages/,
// blocked from the web) and emails it to the team address. Read them on /stats (Messages tab).
// Spam protection without third parties: a hidden trap field, a minimum fill-in time and a rate limit.

const TO = 'submarine-team@hsrw.org';
const FROM = 'HSRW Submarine Website <noreply@hsrwsubmarine.de>';
const TOPICS = ['sponsor' => 'Sponsoring', 'join' => 'Joining the team', 'press' => 'Press / media', 'other' => 'Other'];

header('Content-Type: application/json');
header('Cache-Control: no-store');
function out($d, $s = 200) { http_response_code($s); echo json_encode($d, JSON_UNESCAPED_UNICODE); exit; }
if ($_SERVER['REQUEST_METHOD'] !== 'POST') out(['error' => 'Method not allowed'], 405);

$in = json_decode((string) file_get_contents('php://input', false, null, 0, 20000), true);
if (!is_array($in)) out(['error' => 'Invalid request'], 400);
$f = fn($k, $max) => trim(mb_substr(str_replace(["\r", "\0"], '', (string) ($in[$k] ?? '')), 0, $max));

// Bots fill the hidden field or submit within seconds of loading the page: pretend it worked.
if ($f('website', 200) !== '' || (time() * 1000 - (int) ($in['t'] ?? 0)) < 3000) out(['ok' => true]);

$topic = array_key_exists($in['topic'] ?? '', TOPICS) ? $in['topic'] : 'other';
$name = $f('name', 100); $email = $f('email', 200); $org = $f('org', 150); $study = $f('study', 150); $msg = $f('message', 5000);
if ($name === '' || !filter_var($email, FILTER_VALIDATE_EMAIL) || mb_strlen($msg) < 10) out(['error' => 'invalid'], 422);
if (empty($in['consent'])) out(['error' => 'consent'], 422);
$email = str_replace(["\n", ','], '', $email);

$dir = __DIR__ . '/data/messages';
if (!is_dir($dir)) @mkdir($dir, 0700, true);

// Rate limit: at most 5 messages per hour from one visitor (IP only kept as a hash, for one hour)
$rlFile = "$dir/ratelimit.json";
$rl = json_decode((string) @file_get_contents($rlFile), true) ?: [];
$now = time(); $who = hash('sha256', ($_SERVER['REMOTE_ADDR'] ?? '') . date('Y-m-d-H'));
$rl = array_filter($rl, fn($t) => $t > $now - 3600);
$recent = count(array_filter(array_keys($rl), fn($k) => strpos($k, $who) === 0));
if ($recent >= 5) out(['error' => 'rate'], 429);
$rl[$who . '-' . $now . '-' . bin2hex(random_bytes(2))] = $now;
@file_put_contents($rlFile, json_encode($rl), LOCK_EX);

$tz = new DateTimeZone('Europe/Berlin');
$dt = new DateTime('now', $tz);
$row = ['id' => bin2hex(random_bytes(6)), 'time' => $dt->format('c'), 'topic' => $topic, 'name' => $name, 'email' => $email,
        'org' => $org, 'study' => $study, 'message' => $msg, 'lang' => ($in['lang'] ?? '') === 'de' ? 'de' : 'en'];

// Keep messages for at most 12 months
$keep = (clone $dt)->modify('first day of this month')->modify('-12 months')->format('Y-m');
foreach (glob("$dir/*.jsonl") ?: [] as $old) if (basename($old, '.jsonl') < $keep) @unlink($old);

$saved = @file_put_contents("$dir/" . $dt->format('Y-m') . '.jsonl', json_encode($row, JSON_UNESCAPED_UNICODE) . "\n", FILE_APPEND | LOCK_EX) !== false;

$subject = '[Website] ' . TOPICS[$topic] . ' – ' . $name;
$body = "New message from hsrwsubmarine.de\n\n"
      . "Topic: " . TOPICS[$topic] . "\nName: $name\nEmail: $email\n"
      . ($org !== '' ? "Company / organisation: $org\n" : '')
      . ($study !== '' ? "Study programme: $study\n" : '')
      . "Sent: " . $dt->format('d.m.Y H:i') . "\n\n$msg\n\n-- \nReply to this email to answer $name directly.\n";
$headers = "From: " . FROM . "\r\nReply-To: $email\r\nContent-Type: text/plain; charset=UTF-8\r\nMIME-Version: 1.0";
$mailed = @mail(TO, '=?UTF-8?B?' . base64_encode($subject) . '?=', $body, $headers);

if (!$saved && !$mailed) out(['error' => 'server'], 500);
out(['ok' => true]);
