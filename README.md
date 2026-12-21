# personal-direct

仅编辑 personal-direct.yaml 的 payload。每行一条 DOMAIN-SUFFIX 或 IP-CIDR，保持顺序，禁止写入订阅、节点、凭据、内部系统资料或日志。main 上的 Git 提交号标识版本。服务器每五分钟读取 main，仅接受格式正确、无重复的非空列表，失败继续使用上一版。回滚用 git revert <提交号> 后推送 main。客户端每小时更新，可在规则集页面手动刷新。

## 新设备

管理员为设备单独签发 Basic 凭据。将 merge.example.yaml 的提供器合并到 Clash Verge 全局扩展覆写配置，替换占位符为设备专属的 Base64(用户名:随机密码)。凭据等同密码，仅保存在设备本地。不要覆盖已有提供器。将下面两行放到全局扩展脚本 main 返回配置之前，已存在则跳过。

```js
const directRule = "RULE-SET,personal-direct,DIRECT,no-resolve";
config.rules = [directRule].concat((config.rules || []).filter(r => r !== directRule));
```

独立 Mihomo 在 rules 首行加入同一条规则即可。首次联网更新成功后确认内容和排序，保留 ruleset/personal-direct.yaml 缓存。离线首次安装可从私库复制同名文件到该缓存路径。恢复离线配置时将提供器换为 type: inline、behavior: classical 和最后可用的 payload，保留原规则引用。
