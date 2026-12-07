# 部署到 GZCTF

目标平台：`http://192.168.31.246/admin/games`
镜像：`ghcr.io/dez-eng/ezcache:v3`（公开，可匿名 pull）

## 已部署状态（2026-12-07 实测）

赛事 **#1 网络安全“技能比武”** 里的题目 **#13 `EzCache`**：

| 字段 | 值 |
| --- | --- |
| Type / Category | `DynamicContainer` / `Web`，Is Enabled ✅ |
| Container Image | `ghcr.io/dez-eng/ezcache:v3`（简化版：源码直接打印在页面顶部，单类 gadget 直接写 shell。**别用 `latest`**：宿主机有本地缓存时不会重新 pull） |
| Expose Port | `80` |
| Memory / CPU / Storage | `128` MB / `5`（0.5 核）/ `64` MB |
| Network Mode | `Open` |
| Flag Template | `flag{[TEAM_HASH]}` |
| Original Score / Rate / Difficulty | `200` / `1`（固定分）/ `2.0` |
| Hints | 两条（见下表） |

验证：`POST /api/edit/games/1/challenges/13/Container` 起测试容器
→ `entry=192.168.31.246:32812`，`python exploit/solve.py --url http://192.168.31.246:32812`
打印 `flag{TestTeamHash}`（平台按模板生成的测试 flag），随后 `DELETE` 同路径销毁。

一键复现同状态：

```bash
python deploy/apply_gzctf.py --password '<管理员密码>'   # 登录 + PUT game 1 / challenge 13
```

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
| Hints | 「整个项目只有 Cache 一个类，__destruct 会自动执行。」/「key 和 value 都是 public，拼出来的路径落在文档根目录里。」 |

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
| `PUT .../challenges/{id}` 返回 400 `The model field is required.` | 请求体反序列化失败。`hints` 必须是**字符串数组**（`["提示一","提示二"]`），写成 `[{content:...}]` 会让整个 model 变成 null |
| PowerShell 里 `curl.exe --data-binary '{"title":...}'` 报 `'t' is an invalid start of a property name` | PowerShell 会吞掉内层双引号；改用 `python deploy/apply_gzctf.py`（urllib 直发 UTF-8 JSON），或把 body 写进文件再 `--data-binary @file` |
| 启动实例失败，日志 `pull access denied` | 镜像私有或宿主机网络拉不到 → 见第 0 节，或给 GZCTF 配 registry 凭据 |
| 启动实例失败，日志 `TLS handshake timeout`（`pkg-containers.githubusercontent.com`） | GZCTF 宿主机到 GHCR blob 存储抖动，**重试即可**（实测第 3 次成功）；持续失败就 `docker load` 离线兜底 |
| 启动实例失败，日志 `server gave HTTP response to HTTPS client` | 指向了明文 LAN registry（如 `192.168.31.171:5000/...`）。平台 docker 默认只讲 HTTPS，要么给宿主机加 `insecure-registries`，要么换 GHCR |
| 页面 500 / 空白 | 容器内 `/var/www/html/cache` 不存在或不可写（entrypoint 会重建；若被覆盖请检查 chown） |
| `cat /flag` 显示 `flag{TestTeamHash}` | 该实例是管理员测试容器，用的是测试 flag；队员实例才是队伍 flag |
| exp 写入成功但访问 `shell.php` 404 | `ExposePort` 不是 80，或题目没重启（改配置后需要重开实例） |
| 队伍 flag 与预期格式不符 | `Flag Template` 必须是 `flag{[TEAM_HASH]}` 这类含占位符的模板；空模板会生成 `flag{GUID}` |

## 5. 运维小抄（管理员 cookie 可直接复用）

```bash
# 登录（拿 cookie jar）
curl.exe -s -c %TEMP%\ez_ck.txt -X POST http://192.168.31.246/api/account/login \
  -H "Content-Type: application/json" --data-binary "@lg.json"

# 起 / 停测试容器
curl.exe -s -b %TEMP%\ez_ck.txt -X POST   http://192.168.31.246/api/edit/games/1/challenges/13/Container
curl.exe -s -b %TEMP%\ez_ck.txt -X DELETE http://192.168.31.246/api/edit/games/1/challenges/13/Container

# 看平台日志（拉镜像失败、容器创建失败都在这里）
curl.exe -s -b %TEMP%\ez_ck.txt "http://192.168.31.246/api/admin/Logs?count=20&skip=0"
```

> 日志接口返回的 JSON 里 `time` 是毫秒时间戳，`msg` 是中文；在 PowerShell 里直接看会乱码，
> 用 `python -c` 写进 UTF-8 文件再读，或直接用 `deploy/apply_gzctf.py` 同款 urllib。