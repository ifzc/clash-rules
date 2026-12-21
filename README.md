# Clash 个人直连规则

在 [personal-direct.yaml](https://github.com/ifzc/clash-rules/blob/main/personal-direct.yaml) 的 payload 中维护规则。每行一条 DOMAIN-SUFFIX 或 IP-CIDR，保留顺序。仓库及历史公开，请勿添加凭据、订阅、代理节点或其他敏感信息。

## 手动更新

在 Clash Verge 的「规则」中打开规则集列表，找到 personal-direct，点击旁边的刷新按钮。核对更新时间和条数。每台设备分别刷新。若刚提交后仍是旧版，可稍后重试，GitHub Raw 可能有缓存。

HTTP 提供器设置 interval 为 0，关闭周期拉取。没有缓存时首次加载会尝试下载，已有缓存时可离线使用。下载规则无需令牌、计划任务、LaunchAgent 或 VPS。

## 首次配置

1. 备份全局扩展覆写和脚本。将 [merge.example.yaml](https://github.com/ifzc/clash-rules/blob/main/merge.example.yaml) 中的 personal-direct 合并到全局扩展覆写的 rule-providers 下，替换同名段并保留其他配置。
2. 如果全局扩展脚本尚未引用该规则，在 main 返回配置之前加上以下两行。已有引用时跳过。

```js
const directRule = "RULE-SET,personal-direct,DIRECT,no-resolve";
config.rules = [directRule].concat((config.rules || []).filter(r => r !== directRule));
```

3. 保存后手动刷新 personal-direct，确认类型为 HTTP、规则内容已更新，且首条规则仍指向 DIRECT。

## 回滚

在 GitHub 恢复指定版本的 personal-direct.yaml，再逐台手动刷新。要恢复离线模式，可将提供器改为 type 为 inline、behavior 为 classical、payload 为最近一次可用清单的配置。
