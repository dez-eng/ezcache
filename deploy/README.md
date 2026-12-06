# 部署到 GZCTF

目标平台：`http://192.168.31.246/admin/games`
镜像：`ghcr.io/dez-eng/ezcache:latest`（公开，可匿名 pull）

## 0. 先确认镜像在 GZCTF 宿主机上拉得到

在 GZCTF 宿主机（不是你的开发机）执行：

```bash
docker pull ghcr.io/dez-eng/ezcache:latest
```

如果这台机器在国内且 ghcr 慢，给 dockerd 配镜像加速或先 `docker save` / `docker load`：

```bash
# 开发机
docker save ghcr.io/dez-eng/ezcache:latest | gzip > ezcache.tar.gz
# GZCTF 宿主机
gunzip -c ezcache.tar.gz | docker load
```

## 1. 网页操作（最快）

`/admin/games` → 选中赛事 → **Challenges** → **Add**：

| 字段 | 值 |
| --- | --- |
| Title | `ezcache` |
| Category | `Web` |
| Type | **DynamicContainer**（每队独立容器 + 动态 flag） |
| Container Image | `ghcr.io/dez-eng/ezcache:latest` |
| Expose Port | `80` |
| Memory Limit | `128` MB |
| CPU Count | `5`（GZCTF 单位是 0.1 核 → 0.5 核） |
| Storage Limit | `64` MB |
| Flag Template | `flag{[TEAM_HASH]}` |
| Original Score | `300` |
| Min Score Rate | `0.25` |
| Difficulty | `2.0` |
| Is Enabled | ✅ |
| Submission Limit | `0` |
| Content | `deploy/challenge.md` 的内容 |
| Hints | `路径检查只比较字符串前缀，没有解析真实路径。` / `过滤只执行了一次。` |

> Type 一旦创建不能改，所以先选对 **DynamicContainer**；只有它会把每队的动态 flag 通过环境变量 `GZCTF_FLAG` 传进容器。

## 2. 脚本操作（同样的效果）

```bash
python deploy/gzctf_add_challenge.py \
  --base http://192.168.31.246 \
  --user admin --password '你的管理员密码' \
  --game-id 1 \
  --image ghcr.io/dez-eng/ezcache:latest

# 只想看会提交什么：
python deploy/gzctf_add_challenge.py --base http://192.168.31.246 \
  --user admin --password x --game-id 1 --dry-run
```

脚本走的是 GZCTF 自带 API（先 `POST /api/account/login` 拿 cookie，再
`POST /api/edit/games/{id}/challenges` 建题、`PUT .../challenges/{cId}` 写配置）。
如果实例开启了 **API encryption**（登录返回 400 且提示 token validation failed），
用第 1 节的网页方式建题即可，字段完全一样。

## 3. 验证（务必做）

1. 在挑战页点 **Create Test Container**（测试容器），等状态变成 running。
2. 进容器确认 flag 已注入：

   ```bash
   docker ps --format '{{.Names}}' | grep -i ezcache
   docker exec <容器名> cat /flag
   ```

3. 用测试容器地址跑一遍 exp：

   ```bash
   python exploit/solve.py --url http://<测试容器地址>:<端口>
   ```

   应当打印 `flag{...}`。如果这里失败，先看 `docker logs <容器名>`（Apache/PHP 报错）。
4. 以普通队员身份开一次实例，确认 `cat /flag` 的值与队伍绑定（不同队伍不同）。

## 4. 常见坑

| 现象 | 原因 / 处理 |
| --- | --- |
| 启动实例失败，日志 `pull access denied` | 镜像私有或宿主机网络拉不到 → 见第 0 节，或给 GZCTF 配 registry 凭据 |
| 页面 500 / 空白 | 容器内 `/var/www/html/cache` 不存在或不可写（entrypoint 会重建；若被覆盖请检查 chown） |
| `cat /flag` 显示 `flag{GZCTF_dynamic_flag_test}` | 该实例是管理员测试容器，用的是测试 flag；队员实例才是队伍 flag |
| exp 写入成功但访问 `shell.php` 404 | `ExposePort` 不是 80，或题目没重启（改配置后需要重开实例） |
| 队伍 flag 与预期格式不符 | `Flag Template` 必须是 `flag{[TEAM_HASH]}` 这类含占位符的模板；空模板会生成 `flag{GUID}` |