# EzCache

一个只有两个文件的 PHP 缓存服务，页面顶部就是它的全部源码。

入口只有一行：

```php
$cache = unserialize(base64_decode($_GET['data']));
```

- 缓存条目写在 `/var/www/html/cache/` 下
- `flag` 在 `/flag`

审计源码，构造一个序列化对象，把 flag 读出来。