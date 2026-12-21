# Clash 国内常用域名直连规则集

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)

适用于 Clash Verge Rev 和 Mihomo，支持常用国内网站、应用服务及局域网地址直连。未命中的流量继续遵循原有分流策略。支持手动刷新和离线缓存。

[查看规则清单](./personal-direct.yaml) · [获取规则集直链](https://raw.githubusercontent.com/ifzc/clash-rules/main/personal-direct.yaml) · [查看配置模板](./merge.example.yaml)

## 覆盖范围

| 类别 | 代表服务 |
| --- | --- |
| 搜索与资讯 | 百度、搜狗、新浪、搜狐、腾讯新闻、网易新闻 |
| 社交与社区 | 微博、知乎、小红书、豆瓣 |
| 视频与音乐 | 哔哩哔哩、抖音、快手、优酷、爱奇艺、腾讯视频、网易云音乐、QQ 音乐 |
| 电商与支付 | 淘宝、天猫、京东、拼多多、闲鱼、支付宝 |
| 生活与出行 | 美团、大众点评、饿了么、高德地图、铁路 12306、携程 |
| 办公与开发 | 微信、微信输入法、飞书、钉钉、WPS、QQ 邮箱、网易邮箱、UU 远程、Gitee、CSDN |
| AI 服务 | DeepSeek、豆包、Kimi、智谱、千问 |

规则按域名后缀匹配，覆盖列出的域名及其子域名。未对全部 `.cn` 域名或公网 IP 设置直连。服务可能还会使用其他域名，请以规则清单为准。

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

## 开源许可

本项目的规则集、配置模板和文档采用 [MIT 许可证](./LICENSE)。欢迎使用、修改和再分发，包括商业用途。分发副本或实质性部分时，请保留版权声明和许可声明。
