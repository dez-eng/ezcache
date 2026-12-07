# EzCache

一个很小的 PHP 缓存服务，页面顶部就是 `index.php` 的全部源码。

入口只有一行：

```php
$cache = unserialize(base64_decode($_GET['data']));
```

- 缓存条目写在 `/var/www/html/cache/` 下
- `flag` 在 `/flag`

> 提示：被 `require` 进来的 `lib/Cache.php` 也可以直接访问，它会原样返回源码。