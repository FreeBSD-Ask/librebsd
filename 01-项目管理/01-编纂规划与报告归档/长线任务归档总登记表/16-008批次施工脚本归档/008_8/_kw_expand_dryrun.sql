-- 008-8 dg8 扩展词表 dry-run 试算（不落库、不改引擎）
-- 对象：池切片 %10==8 且 UNDECIDED 且未判（NOT IN g8）的未路由残量
-- 度量：扩展词表下新增可路由条数与分卷分布；对比当前（pilot 最小词表）覆盖
ATTACH '04-现代研究文献/historical_claims.duckdb' AS hc (READ_ONLY);
ATTACH '04-现代研究文献/historical_claims_audit.duckdb' AS au (READ_ONLY);
ATTACH '04-现代研究文献/historical_claims_audit_g8.duckdb' AS g8 (READ_ONLY);

-- 扩展词表（dg8 八卷；保守可解释，权重≥0.60 才可独立路由）
CREATE TEMP TABLE kwx(vol INT, kw VARCHAR, w DOUBLE);
INSERT INTO kwx VALUES
 -- V6 UNIX 共同体／传播／教学
 (6,'usenix',0.85),(6,'共同体',0.70),(6,'community',0.65),(6,'teaching',0.75),(6,'教学',0.75),(6,'course',0.60),(6,'课程',0.60),(6,'tutorial',0.60),(6,'教程',0.60),(6,'workshop',0.60),(6,'研讨会',0.60),(6,'conference',0.50),(6,'会议',0.50),(6,'symposium',0.60),(6,'newsletter',0.60),(6,'通讯',0.60),(6,'campus',0.55),(6,'校园',0.55),(6,'curriculum',0.60),(6,'课程设置',0.65),
 -- V11 DARPA 资助
 (11,'darpa',0.90),(11,'arpa',0.65),(11,'资助',0.80),(11,'funding',0.75),(11,'grant',0.70),(11,'拨款',0.75),(11,'基金',0.60),(11,'contract',0.50),(11,'合同',0.50),(11,'proposal',0.55),(11,'提案',0.55),(11,'award',0.50),(11,'获奖',0.50),(11,'program manager',0.70),(11,'项目经理',0.65),(11,'defense',0.50),(11,'国防',0.50),(11,'budget',0.50),(11,'预算',0.50),(11,'solicitation',0.65),(11,'招标',0.60),
 -- V33 开源运动遮蔽与文化挪用
 (33,'open source',0.85),(33,'开源',0.80),(33,'osi',0.75),(33,'opensource',0.80),(33,'开源运动',0.80),(33,'文化挪用',0.85),(33,'appropriation',0.75),(33,'halloween document',0.85),(33,'万圣节',0.80),(33,'cathedral bazaar',0.80),(33,'大教堂与市集',0.80),(33,'eric raymond',0.65),(33,'open source initiative',0.85),(33,'开源倡议',0.80),
 -- V57 BSD 衍生与分叉
 (57,'fork',0.70),(57,'分叉',0.80),(57,'衍生',0.75),(57,'derivative',0.70),(57,'分支',0.55),(57,'branch',0.55),(57,'spin-off',0.65),(57,'分家',0.65),(57,'divergence',0.60),(57,'分歧',0.60),(57,'derived',0.55),(57,'desktopbsd',0.80),(57,'pc-bsd',0.80),(57,'衍生版',0.75),(57,'衍生发行',0.80),(57,'派生',0.65),
 -- V58 macOS
 (58,'macos',0.90),(58,'mac os',0.90),(58,'mac os x',0.90),(58,'os x',0.85),(58,'apple',0.80),(58,'苹果',0.80),(58,'aqua',0.80),(58,'cocoa',0.75),(58,'nextstep',0.80),(58,'darwin',0.70),(58,'认证',0.55),(58,'certified',0.55),(58,'macintosh',0.85),(58,'麦金塔',0.80),(58,'carbon',0.55),(58,'classic mac',0.75),
 -- V59 BSD 许可证与法律
 (59,'license',0.75),(59,'许可证',0.80),(59,'许可',0.60),(59,'copyright',0.70),(59,'版权',0.70),(59,'gpl',0.65),(59,'patent',0.65),(59,'专利',0.65),(59,'trademark',0.65),(59,'商标',0.65),(59,'诉讼',0.60),(59,'lawsuit',0.60),(59,'mit license',0.80),(59,'bsd license',0.85),(59,'条款',0.55),(59,'settlement',0.60),(59,'和解',0.60),(59,'consent decree',0.75),(59,'判决',0.60),(59,'判例',0.65),(59,'agreement',0.50),(59,'协议',0.50),
 -- V69 传播载体与公众记忆
 (69,'cd-rom',0.85),(69,'cdrom',0.85),(69,'光盘',0.80),(69,'杂志',0.65),(69,'magazine',0.65),(69,'daemon',0.75),(69,'mascot',0.70),(69,'吉祥物',0.75),(69,'beastie',0.85),(69,'t-shirt',0.65),(69,'t恤',0.65),(69,'poster',0.60),(69,'海报',0.60),(69,'bsd daemon',0.85),(69,'wallpaper',0.60),(69,'纪念',0.55),(69,'公众记忆',0.75),(69,'historical memory',0.65),
 -- V71 隐性遗产与不可见性
 (71,'legacy',0.70),(71,'遗产',0.70),(71,'隐性',0.85),(71,'invisible',0.75),(71,'不可见',0.75),(71,'影响',0.45),(71,'impact',0.45),(71,'被遗忘',0.80),(71,'遗忘',0.70),(71,'沉默',0.60),(71,'silent',0.55),(71,'隐形',0.70),(71,'disappearance',0.60),(71,'消失',0.55),(71,'marginal',0.55),(71,'overlooked',0.65),(71,'忽视',0.60),(71,'隐蔽',0.65),('71','under the hood',0.65),(71,'不可见性',0.80),(71,'遗产性',0.75);

-- 未路由残量（当前最小词表 view 下没被 b001—b006 判走的池切片）
CREATE TEMP TABLE universe AS
SELECT c.claim_id, lower(coalesce(c.claim_text,'')) txt
FROM hc.claim c
JOIN au.slot_assignment s ON s.claim_id=c.claim_id
WHERE s.verdict='UNDECIDED'
  AND CAST(split_part(s.claim_id,'-',-1) AS BIGINT)%10=8
  AND c.claim_id NOT IN (SELECT claim_id FROM g8.slot_assignment_g8);

SELECT 'universe_unjudged_pool' k, count(*) n FROM universe;

-- 每 claim 取最强词卷
CREATE TEMP TABLE routed AS
SELECT u.claim_id,
       (SELECT k.vol FROM kwx k WHERE u.txt LIKE '%'||k.kw||'%'
        ORDER BY k.w DESC, k.vol LIMIT 1) best_vol,
       (SELECT max(k.w) FROM kwx k WHERE u.txt LIKE '%'||k.kw||'%') best_w
FROM universe u;

SELECT 'routed_expanded(>=0.60)' k, count(*) n FROM routed WHERE best_w >= 0.60;
SELECT 'still_unrouted' k, count(*) n FROM routed WHERE best_w IS NULL OR best_w < 0.60;

-- 新增路由分卷分布
SELECT best_vol, count(*) n FROM routed WHERE best_w >= 0.60 GROUP BY 1 ORDER BY 1;