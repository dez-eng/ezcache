<?php
declare(strict_types=1);

/**
 * ezcache - a tiny file cache.
 *
 * Warming an entry is one line:
 *     $cache = unserialize(base64_decode($_GET['data']));
 * The Cache class lives in lib/Cache.php (also readable at lib/Cache.php.txt).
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
    <h1>ezcache</h1>
    <p>一个很小的 PHP 缓存服务。</p>

    <form method="get" autocomplete="off">
        <input type="text" name="data" size="64" placeholder="base64(serialize($cache))">
        <button type="submit">warm</button>
    </form>

    <?php if ($msg !== ''): ?>
        <p><?= htmlspecialchars($msg, ENT_QUOTES, 'UTF-8') ?></p>
    <?php endif; ?>

    <pre>$cache = unserialize(base64_decode($_GET['data']));</pre>

    <ul>
        <li>源码: <a href="lib/Cache.php.txt">lib/Cache.php.txt</a></li>
        <li>缓存目录: /var/www/html/cache/</li>
        <li>flag: /flag</li>
    </ul>
</body>
</html>