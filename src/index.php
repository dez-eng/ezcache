<?php
declare(strict_types=1);

/**
 * ezcache v0.1 - cache warmer front end.
 *
 * The cache backend speaks PHP serialization. Warming an entry is just:
 *     $cache = unserialize(base64_decode($_GET['data']));
 */
define('CACHE_DIR', getenv('CACHE_DIR') ?: '/var/www/html/cache/');
require __DIR__ . '/lib/Cache.php';

$notice = null;

if (isset($_GET['data'])) {
    $raw = base64_decode((string)$_GET['data'], true);

    if ($raw === false || strlen($raw) > 2048) {
        $notice = ['bad', 'Payload rejected: not valid base64, or larger than 2 KiB.'];
    } else {
        $cache = @unserialize($raw);

        if ($cache instanceof Cache) {
            $notice = ['ok', 'Cache warmed. The entry is written when the request ends.'];
        } else {
            $notice = ['bad', 'Payload decoded, but it is not a Cache instance.'];
        }
    }
}
?>
<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>ezcache - cache warmer</title>
    <link rel="stylesheet" href="static/style.css">
</head>
<body>
<main>
    <h1>ezcache <span class="ver">v0.1</span></h1>
    <p class="muted">
        A throw-away cache service. Warm an entry by handing the backend a
        base64 encoded, PHP serialized <code>Cache</code> object.
    </p>

    <form method="get" autocomplete="off">
        <input type="text" name="data" placeholder="base64(serialize($cache))" spellcheck="false">
        <button type="submit">Warm</button>
    </form>

    <?php if ($notice !== null): ?>
        <p class="notice <?= htmlspecialchars($notice[0], ENT_QUOTES, 'UTF-8') ?>">
            <?= htmlspecialchars($notice[1], ENT_QUOTES, 'UTF-8') ?>
        </p>
    <?php endif; ?>

    <section class="snippet">
        <h2>backend</h2>
<pre><code>$cache = unserialize(base64_decode($_GET['data']));</code></pre>
    </section>

    <p class="muted small">
        Entries are stored under <code>/var/www/html/cache/</code>.
        The flag lives in <code>/flag</code>.
    </p>
</main>
</body>
</html>