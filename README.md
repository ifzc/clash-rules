# Clash 开源直连规则集

适用于 Clash Verge Rev 和 Mihomo，让微信、微信输入法、飞书、UU 远程、QQ 邮箱、网易邮箱和 DeepSeek 等服务的常用域名及 API 走直连。未命中的流量继续按原有规则处理。

[查看规则清单](./personal-direct.yaml) · [获取规则集直链](https://raw.githubusercontent.com/ifzc/clash-rules/main/personal-direct.yaml) · [查看配置模板](./merge.example.yaml)

> 清单还包含特定组织的域名和常用私有地址、回环地址及 IPv6 链路本地地址。接入前请核对清单，确认这些地址适合在你的网络中直连。

## 在 Clash Verge Rev 中接入

1. 备份全局扩展覆写配置和全局扩展脚本。
2. 将 [配置模板](./merge.example.yaml) 中的 `personal-direct` 合并到全局扩展覆写配置的 `rule-providers` 下，保留其他规则集。
3. 在全局扩展脚本的 `main` 函数返回配置前加入以下两行。已有同一条规则时跳过。

   ```js
   const directRule = "RULE-SET,personal-direct,DIRECT,no-resolve";
   config.rules = [directRule].concat((config.rules || []).filter(r => r !== directRule));
   ```

4. 保存后打开「规则 → 规则集」，刷新 `personal-direct`，确认类型为 HTTP，并检查分流规则的第一条是否指向 DIRECT。

直接使用 Mihomo 时，将模板中的提供器合并到配置中，并在 `rules` 列表首行加入 `- RULE-SET,personal-direct,DIRECT,no-resolve`。

## 更新与回退

模板设置了 `interval: 0`，关闭定时更新。首次加载时如无缓存，客户端会尝试下载规则。之后可在每台设备上手动刷新，离线时继续使用缓存。如果刚提交的改动尚未出现，请稍后重试。

需要回退时，可从 Git 历史中取出指定版本的清单，将提供器改为 `type: inline` 和 `behavior: classical`，并复制该版本的 `payload`。

## 贡献规则

欢迎通过 Issue 或 Pull Request 补充和修正规则。请说明对应服务及直连需求，在 [规则清单](./personal-direct.yaml) 的 `payload` 中每行填写一条 `DOMAIN-SUFFIX`、`IP-CIDR` 或 `IP-CIDR6` 规则。请勿提交凭据、订阅链接、代理节点或其他敏感信息。
