# 预抓缓存（人工约定）

预先保存公开页面快照可减少重复请求，便于回查来源和抓取时间。脚本没有默认缓存目录、自动读取、定时刷新、过期清理或失败回退功能。

## 生成和刷新

推荐使用仓库外的私人目录。[开发者工具](../docs/data-tools.md)中的 `/path/to/private/` 是占位路径，下例用仓库外的 `../private-cases/`。Windows 命令见该文档。建议按 `来源-申请季-抓取日期-序号.json` 命名，另记查询范围和选择器。先确认条款、robots.txt 和访问许可，在仓库根目录替换下列 URL、选择器和文件名后运行。

```bash
mkdir -p ../private-cases
python3 scripts/fetch_compass.py --permitted --url '<公开详情页 URL>' \
  --select 'raw=<已核对的正文选择器>' -o ../private-cases/compass-2026fall-20260115-01.json
python3 scripts/fetch_1point3acres.py --permitted --url '<公开帖子 URL>' \
  --select 'raw=<已核对的正文选择器>' -o ../private-cases/1point3acres-2026fall-20260115-01.json
```

每个 URL 对应一条未核实的 records 记录。选择 raw 时，指南者的 cases 保存同一布局下各组字段与 PASS/FAIL，一亩三分地的 gpa、toefl、gre 保存成绩字符串。核对原文后再使用。详情页输出不能直接交给 analyze.py。

## 失效与失败回退

仅复用来源、查询范围、申请季和字段口径一致且仍可核验的快照。文件缺失、损坏、跨季、网页或解析规则变化、需要最新数据时，重新确认许可并用新日期或序号运行原命令。-o 要求新文件名。

退出码非零时检查 metadata.status、metadata.errors 和 metadata.not_attempted_urls。保留上一份完整快照，按 source_url 人工查找匹配记录，注明原 fetched_at、刷新失败原因和待核实状态。失效数据仅供历史参考。没有可用快照就标记缺失，不能当作零录取。遇到访问限制应停止抓取。

不要选择或提交含姓名、联系方式、账号、身份标识或其他个人信息的正文及链接。不要提交原始快照、私人核验副本、Cookie 或令牌。仓库默认忽略 data/ 下的新文件，请勿强制添加缓存。
