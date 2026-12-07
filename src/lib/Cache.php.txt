<?php
/**
 * ezcache - the cache object.
 *
 * index.php builds one of these from user input and lets the request end;
 * __destruct() then flushes the entry to disk.
 */
if (!defined('CACHE_DIR')) {
    define('CACHE_DIR', '/var/www/html/cache/');
}

class Cache
{
    /** @var string entry name, without extension */
    public $key = 'default';

    /** @var string bytes to store */
    public $value = '';

    public function __destruct()
    {
        $path = CACHE_DIR . $this->key . '.php';
        @file_put_contents($path, $this->value);
    }
}