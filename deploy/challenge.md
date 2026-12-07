# ezcache

一个很小的 PHP 缓存服务，warm 接口把请求参数直接丢给 `unserialize()`：

```php
$cache = unserialize(base64_decode($_GET['data']));
```

- 源码（在线只读）：`/lib/Cache.php.txt`
- 缓存条目写在 `/var/www/html/cache/` 下
- `flag` 在 `/flag`

> 提示：整个项目只有一个类 `Cache`，它的 `__destruct()` 会用两个 public 属性拼出一个路径并写文件。