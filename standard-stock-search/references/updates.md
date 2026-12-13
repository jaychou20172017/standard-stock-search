# 运行前检查与自动更新

每次调用Skill首先在实际安装目录执行 `python3 scripts/ensure_latest.py`，不以check_runtime.py、上次检查记录或当前会话时间代替联网检查。Windows可用python。更新源固定为jaychou20172017/standard-stock-search的GitHub最新正式发行版（非main分支、非预发布），不下载同名第三方仓库。

返回ready=true且退出码0才能继续。发现新版自动下载同版本ZIP及.sha256校验文件，核对SHA256、包内版本、文件清单、路径及符号链接后安装。只更新清单内文件，不删除其他文件；原文件备份到安装目录旁的隐藏备份目录，替换失败尝试回滚。版本文件最后替换。并发更新会被锁阻止。此校验用于下载完整性，不是独立签名认证。

updated=true时，必须重新读取更新后的SKILL.md及相应规则，重新检查环境，再开始需求处理及检索，不能继续使用更新前缓存的渠道和数据合同。成功更新不会自动安装依赖或修改客户端配置。已有业务文件保持原位置；内置模板若已被填写则停止更新，先另存该业务文件并恢复空白模板后重试，不静默覆盖。

无法联网、API限流、没有写权限、缺少发行包/校验文件、校验失败、遗留更新锁或本地版本比正式版更新时，暂停并报告具体原因，不声称最新版，也不擅自降级。中断留下的锁须核查备份及文件状态后处理，不按超时自动删除。旧安装没有本脚本时，先从官方发行页安装含本机制的完整包；本机制不会远程唤醒没有更新入口的旧安装。

脚本任务建议通过统一入口运行。入口每次都检查版本，如果刚安装新版，会暂停本次命令，等待重新读取规则后重试。例如：

```sh
python3 scripts/run.py check_runtime.py
python3 scripts/run.py read_input.py 输入.xlsx 需求.json --batch
python3 scripts/run.py workbook_portable.py report 任务.json 结果.xlsx
python3 scripts/run.py workbook.mjs report 任务.json 结果.xlsx
```

`ensure_latest.py --check-only`仅用于维护检查，发现新版时返回非零并不更新，不满足“已更新可用”的前置条件。无脚本执行能力的客户端需要先核对官方最新版并重新导入完整文件；不能自动更新时应暂停说明，不承诺客户端后台自动更新。
