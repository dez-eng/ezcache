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

$source = htmlspecialchars(
    "index.php\n---------\n" . file_get_contents(__FILE__) .
    "\n\nlib/Cache.php\n-------------\n" . file_get_contents(__DIR__ . '/lib/Cache.php'),
    ENT_QUOTES,
    'UTF-8'
);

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
<pre><?= $source ?></pre>

<hr>

<form method="get" autocomplete="off">
    <textarea name="data" rows="3" cols="80" placeholder="base64(serialize($cache))"></textarea><br>
    <button type="submit">warm</button>
</form>

<?php if ($msg !== ''): ?>
    <p><?= htmlspecialchars($msg, ENT_QUOTES, 'UTF-8') ?></p>
<?php endif; ?>

<p>cache: /var/www/html/cache/ &nbsp; flag: /flag</p>
</body>
</html>