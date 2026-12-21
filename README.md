# Clash 个人直连规则

在 [personal-direct.yaml](https://github.com/ifzc/clash-rules/blob/main/personal-direct.yaml) 的 payload 中维护规则。每行一条 DOMAIN-SUFFIX 或 IP-CIDR，保留顺序，不要添加订阅、节点、凭据或日志。

## 手动更新

配置完成后，在 Clash Verge 的「规则」中打开规则集列表，找到 personal-direct，点击旁边的刷新按钮。检查更新时间和条数。每台设备分别刷新，保存到 GitHub 不会主动更新设备。

HTTP 提供器设置 interval 为 0，关闭周期拉取。没有缓存时首次加载会尝试下载。已有缓存时可以离线使用。无需 Windows 计划任务、LaunchAgent 或 VPS。

## 首次配置

1. 每台设备在 GitHub 单独创建 Fine-grained personal access token。选择 Only select repositories，仅选择 ifzc/clash-rules，Contents 设为 Read-only。不要使用通用登录令牌。
2. 备份当前全局扩展覆写。复制 merge.example.yaml 中的 personal-direct 到全局扩展覆写的 rule-providers 下，替换已有同名段并保留其他项。仅在设备本地替换 REPLACE_WITH_READ_ONLY_TOKEN，保留 Bearer 和空格。实际配置含有明文令牌，不要上传、分享或同步到笔记。
3. 如果全局扩展脚本尚未引用该规则，在 main 返回配置之前加上以下两行。已有引用时跳过。

```js
const directRule = "RULE-SET,personal-direct,DIRECT,no-resolve";
config.rules = [directRule].concat((config.rules || []).filter(r => r !== directRule));
```

4. 保存后手动刷新 personal-direct，确认类型为 HTTP、规则内容已更新，且首条规则仍指向 DIRECT。刷新失败时先检查网络、令牌有效期及仓库权限。

## 回滚与撤销

要回滚规则，在 GitHub 恢复指定版本的 personal-direct.yaml，再逐台手动刷新。要恢复离线模式，可把提供器替换为 type 为 inline、behavior 为 classical、payload 为最近一次可用清单的配置。设备丢失或停止使用时，到 GitHub 撤销该设备令牌。撤销不会清除本地缓存。
