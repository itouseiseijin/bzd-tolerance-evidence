# 参与维护 / Contributing

请用 Issue 提交公开文献或勘误，不要上传病历、处方、联系方式或个体用药方案。发现危险表述时请标明文件、段落和依据，维护者应优先撤下有风险的内容再核实。

Submit public sources or corrections via Issues. Omit medical records, prescriptions, contact details and personal regimens. Flag unsafe passages by file, section and source. Maintainers should remove potentially harmful text pending review.

请在 PR 中同步中英文，沿用现有编号，新条目使用下一个空号。按 [筛选规则](METHODS.md) 补充局限与来源，更新 CHANGELOG，注明利益冲突。合并前请另一位审阅者核对来源、译文和安全提示。提交原创内容即同意 MIT 许可。

Update both languages together. Preserve IDs and assign the next unused number. Follow the [screening rules](METHODS.md), include limitations and sources, update CHANGELOG and disclose conflicts. Seek a second review of sources, translations and safety before merging. Original contributions are under MIT.

本地检查 / Local checks (Node.js 22+)

~~~sh
node scripts/check.mjs
node scripts/watch.mjs
~~~
