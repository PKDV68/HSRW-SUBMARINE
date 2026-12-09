<?php
header('Content-Type: text/plain'); header('Cache-Control: no-store');
$h=is_file(__DIR__.'/stats-key.php')?(string)(include __DIR__.'/stats-key.php'):'';
$ht=@file_get_contents(__DIR__.'/../.htaccess');
preg_match('/hsrw_gate=([^(\s]*)\(/',(string)$ht,$m);
echo 'htaccess token: ',substr($m[1]??'none',0,10),' len ',strlen($m[1]??''),"\n";
echo 'php token:      ',substr(hash('sha256',$h.'|gate'),0,10),"\n";
echo 'hash set: ',$h!==''?'yes':'no',"\n";
