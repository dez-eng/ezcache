# ezcache

一个只有几十行的 PHP 缓存服务，warming 接口直接把请求参数喂给了 `unserialize()`。

```php
$cache = unserialize(base64_decode($_GET['data']));
```

缓存条目写在 `/var/www/html/cache/`，服务以 `www-data` 运行。
`flag` 在 `/flag`。

> 提示：`Cache::__destruct()` 里有两道检查，两道都不太严。