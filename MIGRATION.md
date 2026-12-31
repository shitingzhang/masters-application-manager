# 升级到 v2.3.0 / Upgrading to v2.3.0

从 v2.2 系列升级时，保留个人档案和原菜单。增加两个聊天入口 [补课库](references/bridge.md)和[私人履历池](references/alumni.md)。前者读取随包的公开课表和条款。后者只检查另行提供的文件，不能把去向试点数据迁入新池。个人资料放在技能目录外。升级无需重建 tracker。

Upgrading from v2.2 preserves the tracker and menu. The bundled course catalog uses public information. The separate CV audit requires a private file outside the skill. Existing outcome studies keep their original definitions.

旧记录只保留为线索。新增的学分证据与项目认定留空时，旧 approved 不再直接判通过。请按[逐项匹配](references/prerequisites.md)重新核对。选校表按列名读取。

Prior approvals alone no longer establish eligibility. Recheck credit records and recognition per program. Read workbook columns by header.

八个菜单编号保留，新增文字入口 `/方向诊断`。旧 transcript 输入继续返回 matches（仅主题证据），可选 checks 输出先修课核对结果。新增方向没有历史配额，读取 progress 时允许 remaining 为 null。

Menu numbers and legacy transcript inputs still work. Use optional checks for credit review. New fields have no historical sampling target and return null for remaining.

私人 tracker.yaml 仍用格式 4。更新技能前备份私人目录，只替换技能文件。不要用 examples/tracker.yaml 覆盖自己的记录。旧档保留原编号和历史，缺项按 [档案规则](references/records.md) 增量补齐。旧 verified 标记不能代替当季核验。

The private tracker remains on schema 4. Back up your private workspace and replace only the skill files. Keep existing IDs and history. Add missing fields incrementally. Never replace your records with the example. Recheck current requirements before relying on old verification flags.
