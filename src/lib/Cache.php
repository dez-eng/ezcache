<?php
/**
 * ezcache - a tiny file based cache.
 *
 * The demo app only ever warms entries through unserialize(), which keeps the
 * code short but means every property below is attacker controlled.
 */
if (!defined('CACHE_DIR')) {
    define('CACHE_DIR', '/var/www/html/cache/');
}

class Cache
{
    /** @var string absolute path of the cache entry */
    public $file = '';

    /** @var string raw bytes that should be stored */
    public $data = '';

    /** @var int time to live in seconds (not used by the demo) */
    public $ttl = 3600;

    /** @var string every entry has to live inside this directory */
    private $dir = CACHE_DIR;

    public function __destruct()
    {
        if ($this->file === '') {
            return;
        }

        // 1) entries may only be written inside the cache directory
        if (strpos($this->file, $this->dir) !== 0) {
            return;
        }

        // 2) stored bytes must never contain an opening PHP tag
        $data = preg_replace('/<\?php/i', '', (string)$this->data, 1);

        @file_put_contents($this->file, $data);
    }
}