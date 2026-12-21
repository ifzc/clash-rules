# Clash 分流规则同步

日常只编辑 GitHub 私库 main 的 [personal-direct.yaml](https://github.com/ifzc/clash-rules/blob/main/personal-direct.yaml)。每行一条规则，保留首行 `payload:`，后续行以 `- DOMAIN-SUFFIX,` 或 `- IP-CIDR,` 开头。不要放入节点、订阅或凭据。

## 更新方式

Windows 登录时及登录后每小时，计划任务 `Clash-Personal-Direct` 使用当前用户的 GitHub CLI 登录，通过 GitHub API 读取 main 分支的规则文件。脚本只读取该文件，不拉取远程脚本。下载失败、内容为空、格式错误或有重复项时保留上次的文件。通过校验后更新本地缓存和全局覆写中的 personal-direct 清单，并在规则变化时通过本机命名管道通知 Mihomo 重新加载。规则分发不需要 VPS。

Clash Verge 的全局扩展覆写配置使用 inline 类型。下载缓存保存在 `%APPDATA%\io.github.clash-verge-rev.clash-verge-rev\ruleset\personal-direct.yaml`。离线仍可用。第一条规则匹配个人直连清单，其余流量按当前订阅处理。只同步这份清单，其他配置和节点保持本地管理。编辑笔记不会触发同步。

## 立即更新与排查

在 PowerShell 中执行第一行，等待几秒，再执行第二行。LastTaskResult 为 0 表示最近一次运行成功。失败时检查网络及 `gh auth status --hostname github.com`，确保当前用户可以读取私库。

```powershell
Start-ScheduledTask -TaskName Clash-Personal-Direct
Get-ScheduledTaskInfo -TaskName Clash-Personal-Direct
```

## 新 Windows 设备

1. 安装 Clash Verge、Python 3.10+ 和 GitHub CLI，执行 `python -m pip install PyYAML`，使用有私库读取权限的账号运行 gh auth login。认证仅保存在本机，勿把令牌写入配置。
2. 从 [私库](https://github.com/ifzc/clash-rules) 下载 update.py 和 install.ps1 到同一目录，审阅后在该目录的 PowerShell 运行 `.\install.ps1`。安装位置为 `%LOCALAPPDATA%\ClashRules\update.py`。首次运行会先下载缓存，未配置提供器时请继续以下步骤。
3. 将 merge.example.yaml 中的 personal-direct 合并到全局扩展覆写的 rule-providers 下，保留其他提供器。
4. 在全局扩展脚本 main 返回配置前加入以下两行，已有同一规则时跳过。保存后手动运行一次计划任务，确认 personal-direct 为 Inline，规则集位于第一条。

```js
const directRule = "RULE-SET,personal-direct,DIRECT,no-resolve";
config.rules = [directRule].concat((config.rules || []).filter(r => r !== directRule));
```

## 回滚

全设备回滚时，在仓库恢复上一版 personal-direct.yaml 并提交至 main。初版为 e9e19f0。仅暂停本机更新时，在任务计划程序禁用 Clash-Personal-Direct，保留本地规则文件即可。本机若需要恢复最初的七条内联规则，可从 Clash Verge 数据目录下 personal-direct-backup-20261222/Merge.yaml 复制 personal-direct 段替换全局覆写中的同名段。不要上传备份目录。
