<?php
declare(strict_types=1);

/**
 * ezcache - a tiny file cache.
 *
 * Warming an entry is one line:
 *     $cache = unserialize(base64_decode($_GET['data']));
 */
define('CACHE_DIR', getenv('CACHE_DIR') ?: '/var/www/html/cache/');
require __DIR__ . '/lib/Cache.php';

$msg = '';
if (isset($_GET['data'])) {
    $raw = base64_decode((string)$_GET['data'], true);

    if ($raw === false || strlen($raw) > 2048) {
        $msg = 'invalid base64';
    } else {
        $cache = @unserialize($raw);
        $msg = $cache instanceof Cache ? 'cache warmed' : 'not a Cache object';
    }
}
?>
<!doctype html>
<html lang="zh">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>ezcache</title>
</head>
<body>
<pre><?= htmlspecialchars("index.php\n---------\n" . file_get_contents(__FILE__), ENT_QUOTES, 'UTF-8') ?></pre>

<form method="get" autocomplete="off">
    <input type="text" name="data" size="64" placeholder="base64(serialize($cache))">
    <button type="submit">warm</button>
</form>

<p><?= htmlspecialchars($msg, ENT_QUOTES, 'UTF-8') ?></p>

<pre>cache: /var/www/html/cache/    flag: /flag</pre>
</body>
</html>