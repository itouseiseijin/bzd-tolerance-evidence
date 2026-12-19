# 检索与审核 / Search and review

2026-12-20 · 首版通过 PubMed 和 PMC 定向查找短期耐受试验、机制综述、失眠停药试验与联合指南。属于选编，未做系统综述或双人筛选。

The initial targeted PubMed and PMC search covered short-term tolerance, mechanisms, insomnia discontinuation trials and clinical guidance. Selection was neither exhaustive nor independently duplicated.

## 月度检索 / Monthly search

每月 1 日 UTC 03:17 或手动运行 Actions → Literature watch。按 PubMed 入库时间回查 62 天，检索式见 [脚本](scripts/watch.mjs)。结果写入运行摘要，按 PMID 去重后人工评估。超过 100 条时在摘要链接查看全集。失败时检查日志并重跑。每季度另查 [ASAM 指南页](https://www.asam.org/quality-care/clinical-guidelines/benzodiazepine-tapering)，同时确认定时任务仍启用。

On the first of each month at 03:17 UTC or by manual dispatch, the workflow searches 62 days of PubMed entry dates. The [script](scripts/watch.mjs) defines the query. Review the run summary, deduplicate by PMID across runs and follow the full search link for results beyond 100. Inspect logs and retry failures. Quarterly, check [ASAM](https://www.asam.org/quality-care/clinical-guidelines/benzodiazepine-tapering) separately and verify scheduling remains enabled.

## NMDA 受体拮抗剂 / NMDA antagonists

按受体、主题词和药名并行检索。名称仅用于增加召回，未列名的药物也可纳入。逐项核实受体药理、物种、耐受阶段和急性作用消退后的随访。每季度复核新药名及引文，补查未被索引的研究。检索不能保证穷尽。

Search receptor terms, subject headings and drug names together. Names supplement retrieval without restricting eligibility. Verify receptor pharmacology, species, tolerance stage and follow-up beyond acute effects. Review new names and citations quarterly for indexing gaps. Coverage is not exhaustive.

## 筛选 / Screening

1. 按人群、既往暴露、对照、结局、随访和不良事件提取资料。Record population, prior exposure, comparator, endpoints, follow-up and harms.
2. 区分直接药效测量、间接临床结局、机制与指南。保留阴性结果，排除无可核对来源的主张。Separate direct response, indirect outcomes, mechanisms and guidance. Retain null results and exclude unverifiable claims.
3. 核查撤稿、更正及利益冲突，记录纳入或排除理由。仅通过人工审核的 PR 更新结论。Check retractions, corrections and conflicts. Log inclusion or exclusion reasons. Update conclusions through human-reviewed pull requests only.
