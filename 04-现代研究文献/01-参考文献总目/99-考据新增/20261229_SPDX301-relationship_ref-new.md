# SPDX Specification 3.0.1: Relationship 引用卡

- 性质：网页/文本快照（节选或全文，566 B）
- source_url：https://spdx.github.io/spdx-spec/v3.0.1/model/Core/Classes/Relationship/
- 取回：2026-12-29，UTF-8
- 用途：V62 补证批 w2g2-b108；官方文档

---

Relationship Summary Describes a relationship between one or more elements. Description A Relationship is a grouping of characteristics unique to an assertion that one Element is related to one or more other Elements in some way. To explicitly assert that no such relationships exist, the to property should contain the NoneElement individual and no other elements. A relationship that contains NoneElement and additional elements in the to property is not valid. To explicitly assert that no assertions are being made regarding the existence of such relationships, 