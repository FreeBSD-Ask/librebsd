-- 008-9 T303 试点差异行写入（9 行）
BEGIN TRANSACTION;
DELETE FROM source_reconciliation_g9 WHERE batch='t301-g9-pilot-20261206';
INSERT INTO source_reconciliation_g9 (claim_id,evidence_id,source_id,locator_kind,quote_hash,source_hash,hash_match,diff_class,quote_len,criteria_ver,batch,checked_at) VALUES
('CL-15-119','EV-youtube:KRcVB-Ruzew:1','SRC-youtube:KRcVB-Ruzew','catalog_only','03b406433e6a23ecd686dc5d817cf1515a9e42d2e9a98cc618111822f5b3830e',NULL,NULL,'LOCATOR_GAP',13222,'criteria_v0_20261206','t301-g9-pilot-20261206',current_timestamp),
('CL-15-129','EV-youtube:QCqY0ssS_KA:1','SRC-youtube:QCqY0ssS_KA','catalog_only','56706fd62b974f21e50257931665c63e0b574b5df1050196dee2114f834235b7',NULL,NULL,'LOCATOR_GAP',6226,'criteria_v0_20261206','t301-g9-pilot-20261206',current_timestamp),
('CL-15-235','EV-youtube:3rSTLHKm7fI:1','SRC-youtube:3rSTLHKm7fI','catalog_only','01e6f025cb4e907473ff1dba72dd7e710420bc1719746729adcd66d44d9cd45a',NULL,NULL,'LOCATOR_GAP',57,'criteria_v0_20261206','t301-g9-pilot-20261206',current_timestamp),
('CL-15-2659','EV-youtube:bbNCqFdQEyk:1','SRC-youtube:bbNCqFdQEyk','catalog_only','bfcbb018cccdac129ea2487361f6e46393b1ea9b46668dda399a79e82bfb303b',NULL,NULL,'LOCATOR_GAP',339,'criteria_v0_20261206','t301-g9-pilot-20261206',current_timestamp),
('CL-15-2819','EV-youtube:PEPo0PJteaA:1','SRC-youtube:PEPo0PJteaA','catalog_only','45f1a9d48bc183230ca85f173619efbb6d5d3703bc05f9948a857d6541c6753f',NULL,NULL,'LOCATOR_GAP',126,'criteria_v0_20261206','t301-g9-pilot-20261206',current_timestamp),
('CL-15-3239','EV-youtube:xkV1Jey0f_o:2','SRC-youtube:xkV1Jey0f_o','catalog_only','f3591c4c9e9234626d9af9a5044e02a06720c910a407dbb8850c2f3c7c80140d',NULL,NULL,'LOCATOR_GAP',240,'criteria_v0_20261206','t301-g9-pilot-20261206',current_timestamp),
('CL-RM-004001','EV-RM-004001','SRC-rowmine:openbsd.commits.first','db_text','4ae7821c2be14428e9e987be9e490fa742ab3bf471c3bcd968bfae9e4e5e5007','55a3bba8eacadc2cd49e904ff7fe7992b552efdb68ef9a9e0b54ee60963f07f6',NULL,'QUOTE_ANOMALY',82,'criteria_v0_20261206','t301-g9-pilot-20261206',current_timestamp),
('CL-RM-497509','EV-SUP-003335','SRC-ref:11073','catalog_only','6d984be766f5f707e4945743766be0607ff895d0fd2f9e7e20b969ce6b6a9d5d',NULL,NULL,'LOCATOR_GAP',266,'criteria_v0_20261206','t301-g9-pilot-20261206',current_timestamp),
('CL-RM-497751','EV-SUP-003575','SRC-ref:11015','catalog_only','e2c328ece55b223e97c7e1755bff99d4d747bf2774f5bda190a42885c54c7b88',NULL,NULL,'LOCATOR_GAP',144,'criteria_v0_20261206','t301-g9-pilot-20261206',current_timestamp);
COMMIT;
