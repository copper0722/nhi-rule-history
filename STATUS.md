# 專案進度

最後核對：2026-10-20

## 2026-10-20 — 通則列修正（卡 #3275）：v30 已套用，loader 2.4.1／parser 1.5.1 已部署並由 lane 啟用

- 公告 健保審字第1150057388號（concizumab／Alhemo，2026-10-14 公布，2026-11-01 生效）的修訂對照表第一列是
  「藥品給付規定通則」，沒有點號條號；舊 parser 把它當成上一條的延續，找不到上一條就拒收整則公告，五條條文都沒有
  服務。新規則（`comparison_grammar`，公告層與 diff 卡共用）把通則列依兩欄的頂層漢字序數切成點：「四、」是專案
  自訂條號 `0.4`；只說明省略範圍的段落（`一、~三、(略)`）不屬於任何點；切不出來的列只擋該列，其餘條文照常投影。
  規則：`docs/continuous-update.md`。
- migration v30（`pg/migrations/2026-10-19_nhi_rule_history_announced_general_principle_code_v30.sql`）：只放寬
  `nhi_rule_history_announced.clause_patch_clause_code_check`，使它接受通則的 `0.N`（另兩個同名檢查不動）。套用
  2026-10-19 約 23:22 +08:00，套用檔 sha256 前綴 `9ce89624369d`。新連線讀回
  （`database/queries/announced-general-principle-code-readback-v30.sql`）各段皆 `t`。回滾（同名 `.rollback.sql`）
  在載入含 `0.N` patch 的 run 之後就做不到：sealed run 寫入一次即不可改，服務中的 run 已含 0.4。
- 部署：loader 2.4.1／parser 1.5.1 於 2026-10-20 00:07 部署，lane 於 00:15 啟用 run `68041b0b…`：公告 1150057388
  服務 0.4、4.2、4.2.7、4.2.8、4.2.9（2026-11-01 生效）。對官方 PDF 的獨立驗證（兩輪）通過；啟用審閱已結案。付費站
  同步於 00:34 部署後，這五條在正式站訂閱者頁面的 390／1280 px 檢查皆通過。
- diff 卡（v29）：同一公告的比較已依通則的點各存一張 `0.N` 卡，連同 4.2、4.2.9、4.2.7、4.2.8 共 5 個區塊。
- 加固版（疊在 2.4.1 之上，2026-10-20 約 01:3x 部署；獨立驗證第三輪通過）：loader 2.4.2／parser 1.5.2／通則切點規則 1.1.0
  讓「長得像省略標記的行」與「被看不見的字元遮住的標記」也只擋該列，並讓偵測 CHECK 的查詢不受 session 設定
  影響。它不改變任何已服務的 patch（id、雜湊皆同）；以它對服務中的 run 唯讀重組，不產生新 release
  （`no_change`），所以部署它不需要重新啟用。細節與證據見 WORKLOG 2026-10-20。

## 2026-10-19 — 公告修訂 git-diff 卡資料線（v29）已套用並上線（卡 #2495）

- 每則已登記的修正公告，以其官方 ODT「修訂對照表」（原給付規定對修訂後給付規定）
  產生逐段 diff，寫入一次即不可改的 schema `nhi_rule_history_diff_card`
  （`comparison`、`comparison_block`、`v_public_comparison_block`）。產生器
  `python -m tools.diff_cards.build load-pg`，無模型。規則與 view 契約：
  `docs/diff-cards.md`「網站 diff 資料線」。
- 套用 2026-10-19 約 19:37 +08:00，套用檔 sha256 前綴 `ef4eee3a3cf8`；首次回填
  19:37:29：已登記 30 則中 27 則入庫（47 區塊），2 則無法比較（通則、附件清單不全）、
  1 則佇列收據無 bundle 路徑，皆列在收據。新連線讀回（`database/queries/diff-card-readback-v29.sql`）
  各段 `ok` 皆 `t`：766 列 replay 0 違規；已上網 16 份來源檔全有卡，22 個已上網
  patch 與 3 個未投影的條文修正（9.69、2.6.2、2.6.3）皆有對應區塊。
- 消費端：reader API 的 announced endpoint 新增 `comparisons` → 付費站匯出與條文頁
  （付費站同步於 19:48 部署）。正式站 7 條條文在 390／1280 px 皆通過瀏覽器檢查。
- 排程：私有 repo 另有成對 migration 登記每 15 分鐘的 loader lane，已存在者不重寫。
- 回滾：同名 `.rollback.sql`（刪 view、兩表、兩個函式與 schema，RESTRICT）；資料可由
  loader 重建。

## 2026-10-13 — overlay lane 自動啟用解除暫停（具名殘餘類別，每次啟用後審閱）

- 2026-10-13 14:44:41 +08:00 以既有的私有成對 migration 解除定期 lane 的啟用開關
  （只改一列設定值並保留 before-image；同名 rollback 設回暫停；兩個方向都不改變
  服務中的內容）。解除當下沒有待組合的新公告：官方 RSS 自 9/15 那一批之後沒有新的
  藥品給付規定修訂公告。服務中 run 仍為 `2813b674…`，loader 仍為 2.4.0；第 7 輪
  候選修正（2.5.0）未部署。
- 依據：獨立驗證者在第 6 輪判定「不解除」時自己列出的另一條路，由控制者具名接受
  殘餘類別，且每次啟用後的審閱都以官方 PDF 核對服務中的生效日。本次由稽核層裁決
  採此路，產出者沒有自我驗收。接受的殘餘類別在官方語料（28 份對照文件、1,081 個
  對照段落、94 個儲存格內真實條號）皆 0 件：
  1. 條號前加符號時併入前條（parser 1.5.0 的回歸）。
  2. 生效日可透過行內文字框、白色或極小數字、定位點前導字元、頁首頁尾，或同一表
     前有兩個陳述句（取最後一句）而與讀者所見不同。
  3. lane 呼叫 loader 逾時的路徑：修正已部署、產出者測試通過，獨立驗證未完成。
- 補償控制：lane 每次啟用仍先過既有各閘（服務中 run 為組合基底、每條與
  LibreOffice 渲染相符、付費站匯出能力標記、付費站同步的 2.6.1 檢查），啟用後以
  panel 與付費站匯出確認，不符即 rollback；每次啟用開一筆審閱請求。審閱者以公告
  的官方 PDF（不用 ODT）核對三件事：生效日；修訂欄文字，且同一 patch 內沒有第二
  個條號；已服務與 held 的條號合計涵蓋對照表全部條文。期限為 24 小時內且必在
  生效日前；不符就先 rollback，再把該案記為第一個真實案例。
- 重新暫停的條件：出現真實案例、審閱逾 24 小時或逾生效日未結、或 Copper 表示要
  先看過每一批。
- 不變：2.6.2／2.6.3（pending）與 9.69（巢狀表格）仍不投影文字；8.2.19（115/9/1）
  因 115/10/1 另有公告修訂同條而未確認。
- 同日唯讀查核：服務中 21 條與付費站線上 JSON 逐條相符（條號＋文號＋生效日＋修訂
  文字 SHA-256）。2.6.1、2.1.4.2、3.3.28、4.2、8.1.3 的修訂文字逐行見於官方
  115.9.22 分章檔的同一條，該條標題已載 115/9/1 或 115/10/1；2.6.1 在 115.9.22
  分章檔的正規化雜湊仍是 9/14 核對時的 `c85cbcdd…`。
- 尚未做（另案）：current publication 仍是 2026-07-29 封存的分章檔，第一、二、三、
  四、五、八、九節官方已有較新版本（至 115.9.22）。重載前要先處理三個消費者：
  付費站同步每輪執行的 2.6.1 loader（前版文字雜湊固定，分章檔併入 115/9/1 後會
  拒絕）、術語標記 run（綁定 publication run，須重跑）、讀者頁尚無「已併入現行
  分章檔」的呈現。

## 2026-09-29 — 唯讀 facade schema nhi_rules（v28）已套用（卡 #2678 選項 B）

- 一個唯讀 schema、13 個 view，疊在既有 store 上：現行條文（publication）、已公告
  修正與生效日（announced，含 10/1 批）、通則版本鏈（clause＋edition）、公告與來源
  （update_queue）。沒有 table、函式、trigger 或寫入者，不搬資料，不改任何 loader、
  lane、hold 或既有消費者。一頁地圖：`docs/read-facade.md`。
- 套用 2026-09-29 10:13:58 +08:00，套用檔 sha256 前綴 `58d7cdfbefd0`。新連線讀回
  （已入庫的 readback 檔）所有 `ok` 欄皆 `t`：13 個 view 皆 security_invoker、不可寫、
  僅 owner 可讀；各 view 列數等於來源（條文 639、區塊 13,874、日期 3,487、來源檔
  16、patch 21、composed 1、公告效果 36、通則版本 29／變更 26／版本來源 15、公告
  28）；顯示的文字雜湊全部相符。
- 獨立驗證：PASS-WITH-NOTES（驗證檔 `92435acfcd1c`）。驗證者要求的修正在套用前完成：
  通則 hunk 的 `change_kind` 改為 panel 的語意分類（保留 `source_change_kind`）、
  `sort_key` 位數上限、註解措辭、共址公告不再只顯示最小字號、耦合說明。修正後只重跑
  拋棄式叢集測試（PG 18／17 各 13 項，0 skip；announced-release 回歸 27 項），並在
  正式庫做交易內預演（回滾）。
- 消費者抽查（對 panel API，不是來源表）：2.1.4.2 與 9.5（10/1 patch）、2.6.1
  （composed）、通則 0.4（10 版本、9 轉換、18 hunk）、3.3.32（新條文）＋28 則公告，
  80 項 0 失敗；通則 hunk 的 `change_kind` 與 panel 26/26 一致（修正前有 8 條不同）。
- 誠實邊界：版本鏈只有通則；文中日期不是法定生效日；`current_clause` 是 07-29 封存
  的那批分章檔，已公告或已生效但尚未併入者只在 `announced_patch`。
- 回滾：同名 `.rollback.sql`（先刪 13 個 view 再刪 schema，RESTRICT，不動任何資料）；
  更早的 v18／v21／clause_v1／edition_v1 回滾用 `DROP SCHEMA … CASCADE`，須先回滾
  v28。registry 登記在私有 repo 另有成對 migration。
- 觀察（不處理）：通則 0.6 在 clause store 比 publication 多一個結尾空白（去空白後
  12/12 相同）；第二次封存的 clause import 會讓通則兩個 view 變空（與 panel 的
  history endpoint 行為相同）。

## 2026-09-29 — overlay loader 2.4.0 部署（自動啟用仍暫停）

- 部署 loader 2.4.0／parser 1.5.0／渲染規則 1.2.0：生效日陳述句、比較表標題與
  表頭在解析時做結構檢查（隱藏、條件式、註記與樣式隱藏即拒絕），並與
  LibreOffice 繪出的本文逐段比對；比較儲存格內「斷句後的點號數字」一律視為
  條號（整字單位、百分比、括號與列名版本除外）；rollback 被拒時訊息列出解除
  方法。
- 獨立驗證：可部署。以服務中 run 為基底唯讀重組，14 條沿用、20 條重現，與
  第 5 輪相同；真實條文 patch 雜湊在各版本間相同。
- 自動啟用仍暫停。驗證者指出三項（真實資料皆 0 件）：條號前加符號時會併入前條
  （1.5.0 的回歸）；生效日仍可透過行內文字框、白色數字、定位點前導字元、頁首
  頁尾或同一表前兩個日期與讀者所見不同；lane 呼叫 loader 逾時時會跳過確認、
  rollback 與審閱請求。修正並驗證後才解除。

## 2026-09-29 — resolution guard v27 已套用

- loader 2.3.0 上線並觀察到第一輪定期 lane 與付費站同步皆通過、零寫入後，套用
  v27（2026-09-29 03:14:02 +08:00）。回讀：兩個函式本體與 migration 檔逐位元相同，
  函式屬性與 trigger 不變，資料列不變。
- 正式庫對照（交易皆回滾）：寫入曾服務、目前未服務的 run 被拒絕；寫入服務中 run
  可成功。rollback 檔的函式本體與套用前正式庫相同，可精確還原。

## 2026-09-29 — overlay loader 2.3.0 部署（自動啟用仍暫停；v27 待套用）

- 部署 loader 2.3.0／parser 1.4.0／儲存格渲染規則 1.1.0：LibreOffice 逐段回報
  隱藏（字元、段落、標籤字元樣式、隱藏欄位、隱藏或條件式區段）、項目符號與
  大小寫轉換，修訂欄任一段帶有這些、或渲染結果未回報這些欄位，即不予確認；
  清單標號畫出的條號與 CJK 名稱開頭的條號依固定順序判定並 fail closed。
  rollback 依新近程度帶回 resolution：只有被回復的 run 改過就帶回，只有恢復的
  run 改過就保留，兩邊都改過就拒絕 rollback；恢復的 run 先啟用再寫入。
- 獨立驗證：可部署。以服務中 run 為基底唯讀重組，20 條重現、14 條沿用，與
  生產者收據逐位元相同；真實條文在四個已審版本間逐位元相同。
- 資料庫 guard v27（每筆 resolution 寫入取全域鎖；拒絕寫入曾服務、目前未服務
  的 run）已獨立驗證，尚未套用。必須在 2.3.0 上線後套用：2.2.0 先寫入再啟用，
  搭配 v27 會拒絕需要帶回撤銷的 rollback。
- 自動啟用仍暫停。驗證者指出兩個缺口（真實資料皆 0 件）：生效日陳述句位於
  對照表外，其中的隱藏或條件式內容可讓讀者看到的日期與 parser 讀到的不同（O1）；
  沒有結尾句點的鬆散條號寫法仍會併入前條（B5）。修正並驗證後才解除。

## 2026-09-28 — overlay loader 2.2.0 部署（自動啟用仍暫停）

- 部署 loader 2.2.0／parser 1.3.0／清單標號規則 1.1.0：每條以 LibreOffice 逐儲存格
  渲染核對（標號與分隔字元）、儲存格內疑似條號 fail closed、合併儲存格清單比照
  LibreOffice、單則公告與渲染失敗隔離、服務中 resolution 納入 run 身分（避免重組
  死結）、啟用時鎖定 resolution 表、rollback 帶回撤銷、分章檔已併入時列為
  predecessor moved（不擋其他公告）。付費站同步的 2.6.1 入口工具改為全程持有
  全域鎖，修正「同步重讀舊 active run 後把新啟用蓋回去」的競態（已在鏡像庫重現並
  驗證修正）。
- 獨立驗證：可部署；服務中 21 條重新投影皆相同。自動啟用仍暫停：驗證者以合成案例
  指出四條會通過渲染閘卻發布錯誤內容的路徑（清單標號畫出的條號被併入前條、隱藏
  文字、項目符號、大小寫轉換），真實資料 0 件；修正並驗證後才解除。

## 2026-09-28 — announced overlay 第 2 批上線；定期 lane 與生效日警報已註冊

- 第 2 批（loader 2.0.0）已載入並啟用：run `2813b674-b462-5d4c-b182-4938961ee175`
  （sealed `5c1afbf9…`），2026-09-28 16:26 取代第 1 批。服務 21 條：2.6.1 與
  115/9/1 的 3.3.32、5.6.1、8.2.19、9.20、9.4、9.43，以及 115/10/1 的 2.1.4.2、
  3.3.28、4.2、8.1.3、8.2.19、9.103、9.113、9.139、9.140、9.2、9.26、9.5、9.5.1、
  9.56（除 2.6.1 外皆 `patch_only`）。9.69（巢狀表格）與 2.6.2／2.6.3 仍 pending。
- 獨立驗證：兩種組法得同一 run id；11 條新條文與 LibreOffice 文字、官方 PDF、
  LibreOffice PDF 三種渲染相符，42 個自動標號一致、分隔字元由字形位置確認為
  定位字元；拋棄式資料庫啟用後，付費站同步的 2.6.1 loader 連跑兩次皆通過、零寫入。
- 啟用前唯讀確認：服務中為第 1 批、current publication 未變、10 條承載 patch 的
  resolution 與新 run 相同；啟用帶 load receipt，holds 保留於收據。
- 付費站：同步部署後逐條核對 21/21，建置檔 canonical hash 與登入後線上 JSON 相同。
- 定期作業：私有排程已註冊 overlay lane（每 15 分鐘；新 composite 只組合與無作用
  載入，自動啟用暫停到無人值守的四項剩餘弱點修正並獨立驗證為止；生效日過後的
  `effective_unconsolidated` 標記照常執行）與生效日警報（每 6 小時；7 日內未服務、
  held、拒收或生效後 3 日仍未確認者開 finding）。
- 未做：R2-H1..H4（渲染比對限於條文所屬儲存格、合併儲存格清單、儲存格內疑似
  條號段落、啟用時比對 resolution）修正與驗證後才解除自動啟用暫停；
  9.69、2.6.2／2.6.3 待另行審查路徑。

## 2026-09-28 — announced overlay 第 1 批上線；第 2 批待獨立驗證

- 第 1 批已載入並啟用（取代下方兩節的「未載入正式庫」）：loader 1.0.0 加上
  封存形狀修正（composite 的 counts／table fingerprints／output 只涵蓋
  SEALED_COUNT_TABLES，與 2.6.1 loader 相同；啟用前先跑付費站同步每輪都跑的
  2.6.1 收據檢查）。run `ce4454ed-b580-58b0-a8ab-0d1a07e6a5fd`（sealed
  `b536885b…`），2026-09-28 10:56 啟用；服務 2.6.1 與 115/10/1 的 2.1.4.2、
  3.3.28、4.2、8.1.3、9.2、9.5、9.56、9.103、9.113（皆 `patch_only`）。
- 獨立驗證（非產出者）：兩種組法重現同一 run id；9 條與 LibreOffice 逐字相符；
  拋棄式資料庫內啟用後，付費站同步每輪呼叫的 2.6.1 loader 連跑兩次皆通過、
  零寫入、active run 不變；未修正前的 run 被新啟用閘拒絕（已知陽性）。
- 付費站：export 接受 `patch_only`（能力標記檔），啟用後第一輪同步部署；
  逐條核對 `current.json`（條號＋公告文號＋生效日＋修訂文字 SHA-256）10/10，
  已驗證的建置檔 canonical hash 與登入後線上 JSON 相同。
- 第 2 批候選（loader 2.0.0，尚未載入）：清單自動標號重建、註冊 manifest
  身分（只還原簿記與衍生層，來源檔一律釘住）、續列與巢狀表格 fail closed
  （9.69 改記 `nested_table`）、單則公告失敗隔離、對已承載公告的
  `--supersede-carried`（已服務條文必須逐位元組不變）、啟用前 2.6.1 版本守門。
  唯讀組合：新增 115/9/1 的 3.3.32、5.6.1、8.2.19、9.20、9.4、9.43 與
  115/10/1 的 8.2.19、9.139、9.140、9.26、9.5.1，11 條皆與 LibreOffice 相符；
  既有 10 條不變。仍 pending：9.69（巢狀表格）、2.6.2／2.6.3（需另行審查的
  路徑；其公告以續跨兩張對照表被續列規則拒收）。
- 未做：第 2 批獨立驗證與啟用；排程與生效日警報註冊。

## 2026-09-28 — 自動編號標號重建與註冊 manifest 身分驗證（未載入正式庫）

- 根因一：Word 產生的 ODT 以清單樣式自動編號，「1.」「(5)」不在文字資料內，
  115/10/1 的 8.2.19、9.139、9.140、9.26、9.5.1、9.69 與 115/9/1 的 5.6.1、
  9.43、8.2.19、3.3.32 因此暫不投影。
- 新增 `odf_list_numbering`：依 LibreOffice Writer 規則重建標號（清單延續、
  Word 文件依同樣式延續、編號樹、起始值、prefix/suffix、`display-levels`、
  1/a/A/i/I 與單字元中文格式）；Word 文件另要求逐層計數模型與 ODF 1.4
  `num-list-format` 一致。子彈、圖片、LibreOffice 不認得的格式（如 Word 的
  `一, 十, 一百(繁), ...`，LibreOffice 會退成阿拉伯數字）、大綱編號等一律
  fail closed。印出文字為「標號＋定位字元／空白／無＋內文」。
- 驗證：語料庫內 26 份公告 ODT 共 234 個自動標號與 LibreOffice 26.2 逐一相同、
  0 不符；新可投影條文的 58 個標號也都出現在官方 PDF 文字層、位於內文之前。
  原已投影條文的文字、hash、component manifest 不變，且與現行 active run
  的列相同（僅兄弟條文改為可投影時 `unprocessed_event_scope` 變動）。
- 結果：115/10/1 新增可投影 8.2.19、9.139、9.140、9.26、9.5.1；115/9/1 的
  5.6.1、9.43、8.2.19、3.3.32 對 LibreOffice 皆 exact。9.69 修訂後欄位含巢狀
  表格，渲染核對無法建模，維持 pending（`official_rendering_unverified`）。
- 根因二：115/9/1 五則 bundle 在註冊後被語料庫簿記改寫 `manifest.json`
  （加 `extraction_status.mineru`、一則 `proofread` 前進、改為縮排格式），
  佇列比對 bytes 因而拒收；附件、raw.md 與區塊收據都未變。改為以註冊收據的
  canonical manifest hash 證明身分：只還原這兩個簿記欄位後 hash 必須相符，
  其他任何差異仍拒收。五則皆通過。
- 觀測（唯讀）：9/28 10:36–12:31 佇列已清空 `corpus_registered`（115/9/1 五則
  `failed_terminal`、115/10/1 八則 `partition_required`、3.3.28 公告
  `failed_terminal`），故佇列模式目前選不到公告；10:56 已啟用 run
  `ce4454ed…`。已在該 run 內的公告（9.139、9.140、9.26、9.5.1 所屬）無法由本
  loader 直接補投影。收據：
  `docs/audits/2026-09-28-announced-list-numbering-verification.json`。
- 未做：未寫入或啟用任何正式庫內容；獨立驗證待辦。

## 2026-09-28 — 公告修訂對照表的確定性 announced overlay（未載入正式庫）

- 根因：公告抵達 `corpus_registered` 後，只能經模型 proposal 階段（排程 261）
  或單條專用 loader 成為結構化資料；proposal 階段自 2026-07-28 未執行，因此
  2.6.1 之後的修訂全部停在 `corpus_registered`。9/28 佇列有 15 則：2.6.1 公告、
  115/9/1 生效 5 則、115/10/1 生效 9 則。
- 新增 `announced_notice`（不呼叫模型）：解析官方「修訂對照表」修訂後欄位、
  自附件生效日句（民國→西元）、條號（以自身句點結尾）、逐字文字與 block
  manifest；附表與品項／價格異動記為 pending effect；ODF 自動編號會畫出非文字
  標號，該條不投影；以 LibreOffice 獨立渲染核對逐字相符。
- 新增 `announced_release`：以現行 active run 為底組成單一新 release run，
  2.6.1 全部內容原樣帶入（row hash 先重播），新條文一律 `patch_only`；2.6.1
  正規化與 exact diff 以原 loader 重建並先以 positive control 重現現行 run，
  reader profile 內容不變重新綁定。載入不改變對外內容；啟用與回滾皆為單一
  append-only 交易。未新增 DDL。
- 演練（抽取正式庫唯讀 dump 的拋棄式資料庫）：收據
  `docs/audits/2026-09-28-announced-notice-overlay-rehearsal.json`。115/10/1
  可投影 9 條（2.1.4.2、3.3.28、8.1.3、4.2、9.56、9.103、9.113、9.2、9.5），
  6 條因自動編號暫不投影（8.2.19、9.139、9.140、9.26、9.5.1、9.69）。
- 啟用前必須先改付費站 export：現行 `publicAnnouncedPatch` 只接受
  `reviewed_composite`，遇到 `patch_only` 會讓整份 export 失敗。
- 未做：正式庫尚未載入或啟用；排程未註冊；獨立驗證待辦。

## 2026-09-14 — 2.6.1 生效後 reconciliation 收據，判讀工具恢復

- 115/9/1 生效後，v22 設計使 2.6.1 進入 `effective_date_reached_unresolved`、
  表一 LDL-C 判讀工具關閉，等待審閱後的 `effective_unconsolidated`／`reconciled`
  收據；13 天內無人寫入。
- 本日審閱：官方分章頁第二節已更新為 115.8.21 版，ODT（dl-55675，SHA-256
  `6e30ecf1…`，69,319 B）與 DOCX（dl-55674，`6f3ee623…`，68,840 B）的 2.6.1
  條文與 sealed 合成條文 `7f371d56…` 在 `unicode-nfkc-remove-all-whitespace/1.0.0`
  下完全相等（8,053 字，`c85cbcdd…`）；前版 hash `5c6cbaaa…` 與 active
  publication `a707d13a…` 一致；07-27 至 09-14 觀測的 57 則官方 RSS 沒有更正、
  撤回或競合公告；章節文件 watch 09-07、RSS poll 09-14 皆新鮮。
- 寫入 resolution event 40 `reconciled`；fresh readback 為 `effective_reconciled`、
  `decision_aid_available=true`、`legally_auto_selectable=false`，決策模型
  `ddb7d27d…` 重新可見。稽核工具 34/34 predicates、21/21 branches 通過。
- 付費站：projection sync 偵測 fingerprint 變更並部署，commit `0a42fa15bcc6`、
  Pages `73badfc0-89bb-47eb-a793-5d9fc1e1013c`、authenticated live JSON SHA-256 `2cba1dc81fb1d3e0…` 與建置
  產物相同；頁面標籤改為「最新條文 · 已生效」，合成全文含 `115/9/1` 與表二。
- 未做：sealed current publication `a707d13a…` 仍投影 115.5.22 版第二節，
  `clauses[2.6.1]` 仍是 108/2/1 前版（頁面顯示為上一版）；以 115.8.21 分章檔重載
  current publication，以及合併狀態的 reader 呈現，另案處理。同一公告的 2.6.2／
  2.6.3／藥品品項異動仍未處理。

## 2026-07-30 — 2.6.1 source-bound 專屬閱讀編排

- Copper 明確核准 2.6.1 的 115/9/1 版本退出通用呈現，但不退出 PG
  正規化、版本、健保碼連結與 exact diff。新增 v26 append-only
  `clause_reader_profile_run`／`clause_reader_profile`／control event；
  profile 必須同時綁定完整條文 SHA-256 與 exact diff output
  fingerprint，任一來源變更即 fail closed 回通用 renderer。
- 正式 PG 已封存並啟用 `dyslipidemia_pathway_v1`：
  profile run `e3b98c8d-699d-5301-864e-66958b2a486f`、profile
  `045254d2-51f0-52b0-9878-be9df78575f8`。上一版仍保留於 append-only
  歷史。內容只保存閱讀順序、分流說明與
  結構層級變更摘要；藥品清單、六層風險門檻、表格與判斷仍由同一版
  canonical PG rows 即時渲染。
- 專頁順序改為「病人風險 → LDL-C → 健保碼分流 → 對應給付軌與追蹤
  → 結構變更總覽」。通用完整條文與左右 exact diff 收合；頁尾另附公告
  附件逐字文字與完整合成條文逐字文字。
- read-API service commit `9e9c8da8477e` 已在 db-host 通過 doctor 並由正式 API
  回傳 source-bound profile；付費站 commit `6402e0ce6aa0` 已部署為
  production `b45212b3-6672-4fc0-a805-2d231133f01d`。正式登入頁顯示
  「最新條文 2026.09.01」與「先定位病人風險，再確認藥品適用表別」；390px
  `scrollWidth=clientWidth=390`，4 個流程卡、6 個門檻卡、5 個變更摘要卡
  均可讀，頁尾保存 8,127 字公告附件與 9,249 字完整合成條文。2.6.3
  無 profile 時仍自動走通用 renderer。初版與病人優先換版收據：
  `docs/audits/2026-07-30-clause-reader-profile-v26-live-verification.json`、
  `docs/audits/2026-07-30-patient-first-reader-order-live-verification.json`。

## 目前操作狀態

- 條文整理 proposal lane（PG task 261）2026-09-28 依 Copper 明示恢復：
  2026-07-28 的暫時停止曾被誤記為無限期暫停。task 回到 `ready`、每 5 分鐘
  處理一則；暫停只由 scheduler row 的 next due 控制，wrapper 的
  `NHI_RULE_HISTORY_AGENT_DISPATCH_ENABLED` 改為預設啟用的緊急停止。
  仍維持 `AUTO_PROMOTION_ENABLED=false`、只寫 stage。
- 恢復首輪發現：2026-08-28 controller 遷移前取得的 6 則公告，其 immutable
  update bundle 沒有隨遷移保存。controller 現在把這種情況記為
  `failed_terminal`（`NHI_UPDATE_BUNDLE_UNAVAILABLE`、零模型呼叫）再處理
  下一則；這些公告的現行文字改由 deterministic announced overlay 提供。
- canonical 方法已改為 v4 evidence-union contract：單一條文是 legal
  version unit；年度快照只作 source observations 與整條消失偵測；
  appearance／text-change／disappearance 不先冒充法律事件。條文日期與
  公文用來解釋 transition，公告 linkage 與 exact-date coverage分開報。
  GPT Pro 初審 `REPAIR_THEN_ACCEPT` 的 R1–R8 已全部納入，修後窄版複審
  為 `ACCEPT`。84 年公文的一般實施日不得無條件下推為每條的精確生效日；
  84 年 25 頁掃描的 GPT Pro 全頁校對與 114 段 source segmentation 已
  完成並進 immutable PG source-observation layer；尚待獨立逐頁複核。
  JSONL／SQLite／reader 的共同狀態與禁語 validator 仍待實作。

## 已完成

- 現行條文已從同一個 sealed PG publication 投影到三個可用面：
  `internal-api.invalid` 提供 latest list/search、單條 detail、history inventory 與
  reviewed enrichment API，另提供只含正式健保署 RSS 給付公告的
  `notices/v1` contract；付費站
  `https://s.copper0722.com/member/tools/nhi-rules/` 已上線，頁面與
  same-origin JSON 均經既有訂閱 gateway 保護；診所端服務 已經由
  既有跳板與 private network 完成 latest-only server-side consumer，
  live status、CAPD search、0.4 detail 與一張含三條現行給付規定的院內
  藥品卡均通過，且共用同一 sealed publication receipt。瀏覽器不直連
  `db-host`；本地 `tw_drug` 只負責藥品到條文號的連結與明示的可用性降級，
  不冒充現行正典。GitHub 的定位是公開方法學、schema、crawler、
  exporter、稽核收據與可攜 JSON／SQLite release，不是付費內容的
  production static site。
- 付費站最新公告區已直接投影正式 RSS 中的給付規定公告：2026-07-29
  authenticated live JSON 含 14 則，首則為健保署 115-07-28
  「公告異動降血脂藥品支付價格及修訂其藥品給付規定。」；公告日期明示
  不是法律生效日，是否已併入現行全文仍以 sealed current publication
  為準。疾病／藥物正文只顯示名稱，ATC、ICD-11 與健保治療碼移至
  hover／鍵盤 focus 提示窗；粗指標裝置以首次點按開提示、第二次才進
  站內搜尋，不再把長代碼直接塞進條文。
- 正式更新鏈已全程程式化。PG task 260 每 15 分鐘 poll 健保署 RSS 並
  保存 raw／queue evidence，仍維持 `auto_promotion_enabled=false`；
  PG task 276 在其後計算 current clauses、history inventory、reviewed
  enrichments、official notices 四個 contract 的 meaningful fingerprint，
  只有內容變更才重建、測試、部署付費站，並以合法訂閱 session 比對正式
  JSON 與本次 artifact 的 exact SHA-256。首輪 scheduled run 為
  `up_to_date`。task 261 的條文歷史 proposal lane 已於 2026-09-28
  恢復（見「目前操作狀態」）。
- 現行分章正典已程式化切成 639 個單一條文 publication rows；每條保存
  exact text、13,874 個結構區塊、3,487 個 distinct valid ROC-date rows、
  官方 ODT URL/hash/locator 與版本缺口 inventory。依 owner 指定規則，
  應有 3,512 個版本、已重建 656 個全文狀態、尚缺 2,861 個，分布於
  440 條；199 條目前不缺，另有 5 條日期計數低於既有全文證據而明列
  underflow。v18 migration/loader 已通過 disposable forward、
  639-row active view、idempotent replay、sealed mutation rejection 與
  rollback；兩輪 Fable 均為 `ACCEPT_FOR_LIVE_STAGE`。v16 authority
  policy 與 v18 projection 已套入 `db-host/canonical-db`，active sealed run 為
  `a707d13a-0b06-5dfe-96b7-6d107ab8793f`；live replay、active view、
  15 個 trigger rows、封存後 UPDATE、直插 sealed run、loading activation
  rejection 均已核對。
- 條文歷史列已程式化區分版本距離：日期差只涵蓋一版時顯示
  「與上一版本差異」；跨過至少一個預期版本時顯示「與舊版本差異」及
  缺少的中間全文版本數。
- GPT Pro 已逐頁檢視 84 年 25 頁官方掃描，產出完整 proofread transcript、
  114 個 source-local segments 與 114 個 84→96 lineage candidates；
  114/114 段均經程式回查存在於宣告頁面範圍，0 個 unresolved visual
  readings、0 個 literal deletion placeholders。這批資料以
  `agent_proofread_pending_independent_review` 載入
  `nhi_rule_history_transcript`，live sealed run
  `03f3b55e-8a07-5efb-b3ec-f908fbd01575` 為 25 pages／114 segments／
  114 candidates。它明確只是 source observation：不宣告 stable legal
  identity、direct predecessor、每段精確生效日或完整歷史。故現存條文
  缺版總數仍是 2,861，待 84 段落經 identity adjudication 後才可減少。
  同一份校對包已公開為 GitHub Release
  [`source-transcript-84-v1`](https://github.com/copper0722/nhi-rule-history/releases/tag/source-transcript-84-v1)，
  五個 assets 的遠端 SHA-256 與本機 manifest/checksums 均已核對。
- FINT `FINTQRY03 → FINTQRY04` 可續跑研究 crawler 已實作。CAPD 真實
  canary 完成 1 個 query、6 個正式文號、6 份完整詳情文字、1 個宣告附件、
  8 個 raw observations、0 issues；所有 bytes 均 content-addressed。
- 2026-07-28 確認 FINT 四個關鍵字留空即可列舉官方目前仍公開的 record
  surface：`1900-01-01..2026-07-28` 共 17,497 筆，年度日期分割可用。
  1954 年 1/1 canary 已通過搜尋頁
  index、RowNo、detail raw、manifest 與 disposable PG seal。2026 年
  canary 亦完成 221/221 details、428 attachment declarations、0 issues，
  並通過 disposable PG 221/428/0 seal。年度空查詢後來降為可選 recall
  audit；1900–1989 共 90 個 manifests／448 match rows 後停止，partial raw
  保留，正式 PG 未載入。
- 2026-07-29 重新讀取 NHI `lp-3258`：即時 listing 為 859 rows／43 頁，
  最舊可見列為 111-09-06，且表格含「刊登期限」。父層雖標示「自103年4月
  3日以後生效之公告」，此 target 不能當作 2014 年後完整歷史分母。
- 84–87 年來源系譜已補入方法學。FINT 現存的
  `健保醫字第84010140號` 與附件二直接證明 84-06-20 公告
  `全民健康保險藥品使用規範`、除特別明定外自 84-07-01 實施；25 頁
  官方掃描已 content-addressed 封存並進 live append-only PG，sealed run
  `2fa58923-9a91-8c8a-9a8f-a4ee0010845d`。原始 PDF SHA-256
  `f773cf6eeb9c413a92fae9bf543c5f1ff161726142fff802848292d00064b4d2`。
  原檔無實質文字層；GPT Pro 全頁 proofread 已完成，但仍保留
  pending independent review，不直接升格 canonical clause text。
  87-03-04 改名及 87-04-01 實施仍由後來官方紀實支持；國圖
  `D9507418`／`84衛技字第052484號` 提供函轉 metadata。
  國史館臺灣文獻館衛生處全宗的 broad query 宣告 12,992 筆但可見導覽停在
  第 10,000 筆（1967）；1995 年切片只得一筆不相關卷，精確文號／題名均
  0 筆。85/1/1 精確修正文仍未找到；條文句子為 0，日期寫法命中亦均
  不相關。這是 bounded not-found，不是不存在證明。
- 現行分章 PG parse 的 661 個不同條文標題已程式化產生 1,946 筆 seed
  provenance、1,446 組不重複 FINT queries。第一輪全期 baseline
  `藥品給付規定` 共 1,309 筆；跑到 265 筆時因發現更強的空關鍵字全集而
  停止，partial raw 保留但不得 sealed。關鍵字 queries 改作 discrepancy
  與更新補漏。
- append-only FINT PG schema 與 loader 已經 Fable 獨立複審接受並套用至
  `db-host/canonical-db`：正式文號分組、query 命中、
  RowNo occurrence、詳情全文 snapshot、附件 declaration、附件 bytes
  snapshot 分離；disposable PostgreSQL 已通過 forward reapply／空庫
  rollback、完整 crawler projection load、逐 query 1..N、兩次同 seed
  重跑、封存 count gate、idempotent reload 與封存後
  INSERT／UPDATE／DELETE／TRUNCATE rejection。Grok 初審為
  `REPAIR_THEN_REAUDIT`；其實質 findings 已修。2026-07-29 Fable 結論
  `ACCEPT_FOR_BOUNDED_LIVE_STAGE`；84 年 bounded run 已 sealed，count、
  RowNo `1..2`、附件 bytes 關聯與 sealed-row immutability 均已 live
  驗證；18/18 FINT crawler／seed／PG tests passed，live replay 回
  `already_sealed`。
- 公開 GitHub repo 與資料授權邊界。
- 14 份歷史 ODT 的 checksum manifest。
- staging parser、PostgreSQL loader、migration 與 70 項 repo 測試。
- 14 份 ODT、213,512 個結構區塊、9,303 個候選的封存 run。
- v1 八表 deterministic JSONL／SQLite exporter；完整 empirical export
  通過 typed-row parity，release assets 已準備但尚未發布。
- `通則` PG-first 模板已改成正確的單條文版本模型：
  `nhi_rule_history_edition` 只保存 15 份來源版容器；
  `nhi_rule_history_clause` 以 `0.1–0.12` 各自保存版本鏈。sealed import
  含 12 條文、152 筆來源版 observation、29 個不同文字 states、318 個
  blocks、261 個文內日期 facts、17 條 same-clause edges 與 26 組 hunks。
  JSONL、SQLite 與 12 份 reader JSON 均由該 import 重建並通過 count/hash、
  foreign-key、integrity 與 idempotent replay。
  `official_source_universe_closed=false`、`legal_history_complete=false`，
  不改變全庫法律歷史 0/1,548 的結論。
- 第 `0.4` 條 reader enrichment 已在 PostgreSQL 封存：
  semantic diff presentation v3 忽略 Unicode 空白、單引號與全／半形；
  歷史列由最新版往前排列，以本列版本為主詞；純新增只顯示「本版新增」，
  不產生虛構的「本版刪除」。82 個語意標籤含 61 個藥名／藥物類別、
  20 個疾病詞與 1 個治療模式，另有 70 筆 ATC 關聯、21 筆 code-only
  ICD-11 關聯、4 筆健保治療支付碼關聯、21 個條件詞規則、5 個複合條件及
  1 筆 agent 歷史摘要。疾病 code 分成
  `agent_selected` 與 `candidate`，候選在 UI 明列待人工確認；WHO 標題、
  URI、定義與參考快照不進 Git。
  Reader enrichment v4 新增 `apomorphine → N04BC07` 完整詞索引，並禁止
  在拉丁字詞內以子字串錯配（例如不再把 apomorphine 的 morphine 連到
  N02AA01）。正文只顯示變色且可點擊的藥名／病名；ATC、ICD-11 code 與
  mapping status 必須點進站內 tag 頁才顯示，不在條文旁直接展開。
  條件詞中 `且`、`或`同屬邏輯詞並共用樣式；`需要`因多屬主觀判斷，已從
  強調索引移除。`至多`因幾乎是本條常態也不再強調，改由 PG 程式化保存並
  顯示 `二週`、`六天`、`一個月`、`每週`等 `duration` 標記；`應`也不再
  單獨變色。變更數量 `15支`、`20支`以同 schema 的 `quantity` 角色顯示。
  Reader enrichment v14 將上限與頻次表達升格為正規化複合條件：
  `不超過20,000U`、`不得超過15支`、`不得超過20支`、
  `一個月為限`、`每三個月應追蹤一次`均保存比較子、數值、單位、動作、
  次數與警示等級；每個已辨識的連續條件片段以最高警示紅色顯示。EPO 同句
  的 `或100mcg` 仍是沿用前述比較子的替代值，尚未假裝成已完整解析的
  disjunction；單獨的 `方得`、`限`與
  `為限`不另行變色。條列段落的負
  `text-indent` 不再被行內語意連結繼承，避免「治療」與「糖尿病」等
  相鄰文字發生字形重疊；正式頁面尚待本輪部署後核對。
  語意連結採 `coding-able` 門檻：有已驗證 ATC、ICD-11 或健保醫療服務
  支付標準關係才上連結。CAPD 已建立 `NHI_TREATMENT` 關聯，核心現行處置
  碼為 `58011C`，另列 3 個直接相關支付碼；透析液、抗生素、抗凝血劑、
  第八／第九／第十三凝血因子、繞徑治療藥物等已補入。過廣且無單一 code
  的「癌症」不再產生待判讀連結。使用者自訂條件顯示與顏色已列入未來
  計畫；設定只改呈現，不改 PG 解析結果、條文或 diff。
  SQLite 整檔 SHA 綁定 builder SQLite `3.50.4`；跨 SQLite `3.50.4`／
  `3.53.4` 的檔案只差 header writer-version bytes，兩者 logical SHA
  最新 logical SHA 為 `e230b714…4b11`，counts、foreign keys 與
  integrity 皆相同。
  v14 已在 live PG 加上 21 個不可竄改 triggers：封存前只允許 loading
  子列寫入，封存時逐表核對 count，封存後 parent 與九類 child 的
  INSERT／UPDATE／DELETE／TRUNCATE 均 fail closed。Disposable
  forward/rollback tests、live adversarial probe、transactional
  loading→sealed probe 與 migration 後 deterministic replay 均通過；
  probe rows 已 rollback 為 0。v15 再新增 public ICD-code 與 private
  ICD mapping 兩個 count 欄位，因此九類 child 均在 seal gate 精確核對；
  最新兩者皆為 21。
- 語意標籤方法已拆成正式 terminology master、concept／alias 與
  clause occurrence 三層。PG 現有 ATC 6,812 列、ICD-11 34,663 列、健保
  治療／處置給付 6,151 列；模型不重抄底表，只能提出 concept／alias
  候選。v20 append-only schema 已把 79 個 concepts、371 個 aliases、
  92 個 external-code rows 與 82 個 seed-tag links 正規化入庫；每個
  alias 與 occurrence 各自保存 admitted／candidate／blocked。
  deterministic matcher 以 longest-match、token boundary、精確 Unicode
  scalar 與 UTF-8 byte offsets、no-overlap 規則掃描 639/639 條、
  13,874/13,874 source blocks，得到 1,916 occurrences：1,294 admitted、
  192 candidate、430 blocked；0 offset mismatch、0 admitted overlap。
  sealed run `8d5b7f1d-01cf-5af6-932b-8bb2378f35ff` 已啟用，exact replay
  回傳既有 run，封存後 parent／child／activation mutation 均遭拒絕。
- `read-api` 已以
  `nhi-reimbursement-rules/terminology-occurrences/v1` 輸出精確 occurrence
  segments；付費站 fail-closed 驗證 run／publication／seed fingerprint
  後才建置。0.4 的糖尿病、insulin、GLP-1、CAPD 等正文只顯示名稱，code
  只在 hover／鍵盤 focus 提示窗顯示，實際 production browser 已通過。
  但 v1 詞彙分母仍只是既有 82 個 reviewed tags；2.6.3 的 ezetimibe、
  statin、gemfibrozil、高膽固醇血症尚未成為連結。故「639 條與 13,874
  blocks 全掃描」已完成，「全書 terminology vocabulary」仍是公開缺口。
- GPT Pro 的 post-release gate 先因缺少機器收據判 `REPAIR`；實庫重算後
  證明 82/82 seed tags 守恆、七類 admission lineage 缺陷全為 0，95 個
  source code links 精確正規化為 92 rows＋3 個明列 duplicate collapses，
  且 unmapped／provenance gap／conflict／master miss／private exposure
  全為 0。API golden gate 另證明既有 82-row `semantic_tags` payload
  保留、公開 1,294 筆全來自 admitted view、candidate／blocked 與私有
  ICD 欄位均未輸出。Pro 修後終判 `GO`，不需 migration、rescan 或撤換
  active run。
- `0.4` 的歷史主標籤已改由「下一版首次新出現的文內日期註記」程式化產生，
  例如 99 年版顯示 `99/11`；同時保留來源版名，並明示日期尚未認定為法律
  生效日。
- GitHub Pages workflow 已建立並成功發布 `prototype/reader`：
  <https://copper0722.github.io/nhi-rule-history/?rule=0.4>。正式 URL 已核對
  HTTP 200、PG 投影載入、`99/11`、agent 摘要、ICD-11 code、純新增 diff
  與零水平溢位；桌面與 390×844 手機 viewport 均已實測。最新正式部署
  commit `4f491ec5` 已確認載入 reader enrichment v4，`apomorphine` 完整
  對應 N04BC07，且 agent summary 內沒有錯誤的 morphine 子字串 tag。
- 長條文導覽已改為響應式 reader controls：桌面同一列左側凍結條號／
  標題／本頁導覽，右側凍結「搜尋通則條文」；手機不占用頂端閱讀空間，
  改用底部浮動島。目錄以側滑抽屜顯示並隨閱讀位置標記目前章節，搜尋則
  展開為底部面板。搜尋結果不再把正文向下推。
- ATC linkage 資料模型，以及 ICD-11 授權 fail-closed 邊界。
- 重新確認 ATC 的官方來源鏈：INAE3000 是既有高頻 current lookup，
  IODE `A21030000I-E41001-001` 是可整批重建的每月 CSV。2026-07-27
  exact raw fetch 為 96,799,113 bytes、224,455 列、45,124 個藥品代號、
  2,244 個 ATC codes、95,520 個給付文件連結；SHA-256
  `5abfec9bd0afb74f13cabca3402c2d6a0329b3436dd206f9dea83288a8b1d4a2`。
- 新增 NHI drug-linkage content-addressed fetcher、欄名漂移／零列
  fail-closed 驗證，以及 PostgreSQL／SQLite 對稱的
  `linkage_import_run`、`nhi_drug_item_observation`、
  `nhi_drug_rule_reference` logical schema。
- 稽核 legacy runtime：45,129 個 current drug rows 均有 ATC；7,498 個
  品項→給付條文 links 中 6,990 列解析到 498 條文章、508 列尚未解析。
  另 2,025 條 article↔ATC mappings 中 1,708 為自動、317 為 curated；
  不能把三類證據混稱官方 direct linkage。
- 2026-07-28 直接對
  `POST /api/INAE3000/INAE3000S01/SQL0001` 做一列只讀核對，官方 current
  API 回報 14,066 筆現行品項，schema 仍含品項代碼、ATC、給付代碼清單、
  給付文件清單與價格有效期。INAE3000 作每週 freshness；IODE 月檔仍是
  immutable clean-room rebuild 基線。
- 最新全套驗證為 70 項 legacy tests（1 skip）與 473 項 public tests
  （466 passed、7 skip；含 `通則` PG/JSONL/SQLite/reader contracts、
  響應式 reader controls 與真實 PostgreSQL linkage transaction test）；
  public-tree、SQLite integrity／foreign-key 與正式 IODE raw fetch smoke
  均通過。
- `raw-odt-v1` GitHub Release：14 個 ODT、49,709,507 bytes，下載檔名、
  size 與 SHA-256 已和 manifest 對照通過。
- v2 程式化 update pipeline：source plan、independent discover A/B、
  `compare-discovery`、resumable fetch、content-addressed raw、offline verify、
  generic ODT structural parse 與 PG loaders。
- MOHW FINT bounded run（2021-01-01..2026-07-27）：366 detail pages、
  1,353 attachments、1,719 resources；A/B resource-key set 完全一致。
- corrected acquisition PG run `51189ce2-ce51-461c-bd96-c59a526f6065`
  已 sealed：1,712 unique artifacts、85,642,128 bytes、0 issues。
- 同一 post-109 bounded set 已依 366 個正式文號形成 366 個 deterministic
  notice bundles；全部 1,353 attachments／1,719 resources 均 offline
  verify，且 byte-identical replay 通過。
- corrected structural PG run `d60dcfb2-2bd1-4c3e-8baf-5ad998b01f54`
  已 sealed：360 ODT resources／358 unique artifacts、31,377 blocks、
  1,228 occurrence candidates、547 nonblocking issues、0 blocking issues。
- 1996–2020 歷史公告精確詞基線已完成兩輪獨立 discovery：1996–1998
  為 0 筆，1999–2020 共 942 detail／1,178 attachments／2,120 resources，
  A/B key set 完全一致。Corrected raw run
  `c94220d4-3d06-4b05-8047-f833e41eebc1` 已抓取 91,694,925 bytes、0
  issues 並 sealed；240/240 ODT 已解析為 13,995 blocks／676 occurrence
  candidates，structural run `c9328039-7093-4f8a-b7eb-84d0ed245760`
  亦已 sealed。
- 同一 bounded 集合已依 942 個正式文號各自形成 deterministic notice
  bundle；全部 1,178 個附件、2,120 個 resources、91,694,925 bytes 均
  offline verify，且重跑為 byte-identical replay。這只關閉
  source-local bundle materialization，不代表來源宇宙、生效日或逐條歷史
  已完整。
- historical bounded set 的 431/431 PDF artifacts 已完成 deterministic
  text＋geometry extraction：845 頁、58,981 words、0 blocking parse
  failures；7 個 zero-word pages 明列 `needs_ocr_or_visual_review`。這關閉
  PDF 檔案級 typed extraction，不代表表格語意、OCR、法律 effect 或逐條
  歷史已完成。
- 147/147 ODS artifacts 亦已完成 deterministic cell extraction：179
  sheets、950 physical rows、6,521 physical cells、0 unsupported cells。
  官方檔以 repeat 壓縮約 1.431 兆 logical cells，parser 只保存 exact
  logical ranges／repeat／span／formula／typed value，不做不可控展開；
  byte-identical replay 已通過。此層尚未接 marker matcher 或法律 semantics。
- 13/13 historical image artifacts（9 JPEG、3 GIF、1 TIFF）已完成
  magic/hash/resource binding、deterministic render 與 sandboxed local
  OCR；13/13 OCR observations 均非空，共 11,959 characters，但全數仍是
  `needs_visual_review`、0 human-verified。OCR 候選不能直接升為官方文字。
- acquisition/structural migrations 均通過 transaction rollback，
  live load 後以 fresh connection 重算 counts 與 row-set fingerprints。
- v2 的 corrected/superseded run、capture window、PG sealed fingerprints
  與 0-collision receipt 已寫入 machine-readable release eligibility gate；
  現有資產只稱 partial evidence bundle，不稱 portable dataset release。
- 「通則」與專案導航碼 `chapter:00` 的 provenance 已分離進 PostgreSQL／
  SQLite schema；讀者顯示不得稱「第 0 章」。
- 完成 legacy history 日期註記稽核：1,548 條 current articles／3,691
  version rows 中，980 條現行文字含日期註記，而 980/980 的日期集合都與
  legacy version dates 不一致。稽核結果已機器可讀保存。
- PostgreSQL／SQLite schema 已加入 source-local 日期註記、公告 effect
  對應，以及逐條文完整性 gate；`complete_to_declared_cut` 會在 annotation、
  transition、direct adjacency、source-universe closure 或 anchor parity
  任一缺口存在時拒絕寫入。
- legacy current text 的日期註記已程式化抽取至隔離、append-only stage：
  1,548 條均有 exact text observation，983 條共 6,366 個原樣 marker；
  6,360 個可形成 ISO calendar candidate，分布於 323 個不同日期
  （1996-01-01..2026-07-01）；其餘 6 個已逐筆確認為 Trelegy Ellipta
  `92/55/22`／`184/55/22 mcg` 劑量，不是日期。raw stage 為保留抽取證據
  仍全數 `unresolved_event`；正式 amendment-date denominator 是 6,360，
  所以這是明確 gap inventory，不是完整歷史。
- 第一輪真實 event-resolution stage 已 sealed：將 6,366 個 raw candidates 與
  5 個 2026-08-01 新公告 effect 依 exact date、條號與 locator 比對，得到
  6,360 `no_match`、6 `invalid`、0 `resolved_candidate`；沒有把不相干的
  新公告誤接成舊沿革，也沒有寫 canonical history。
- 另以 sealed 的 1999–2020 historical ODT stage 做唯讀 candidate preflight：
  6,360 個有效 marker 形成 3,080 個條文×日期組合，其中 1,897 組
  （61.59%）可在 240 份 ODT 找到同日期；3,010 組正式數字條號中，只有
  826 組（27.44%）可在同一 artifact 同時找到日期與條號。70 組 `0.x`
  是「通則」的 project navigation code，只檢查日期，不冒充官方條號。
  這只是 candidate co-occurrence，沒有解析公告、生效日、修正 effect、
  前後版本或 canonical history。
- 同一 denominator 已再由跨格式 matcher 以兩次 byte-identical replay
  重算：納入 ODT、PDF、OLE、ODS 的原生文字後，同日期候選為
  2,034/3,080（較 ODT +137），同一 artifact 的日期＋正式條號候選為
  909/3,010（+83）。未人工覆核 OCR 另列 155 個日期候選與 4 個
  日期＋條號候選；其中只有 3 個 joint candidate 超出 native lane，且
  `authoritative_text=0`，不能升格為官方文字或法律 link。
- 909 個原生文字 joint candidates 已再以 artifact→resource→正式文號的
  sealed acquisition 鏈回溯；0 unmapped，490 組只有一個正式文號候選，
  419 組有 2–11 個候選，共 282 個不同文號。此步只形成 bounded review
  queue，沒有把 unique candidate 自動升格為 amendment effect。
- 3,080 個條文×日期已全數程式化成一對一、可續跑的 v1 source-review
  discovery units，並綁定兩份輸入 ledger 的 SHA-256。優先序為 490
  `unique_document_candidate`、419 `ambiguous_document_candidates`、
  1,125 `native_date_without_joint_document_candidate`、1,046
  `marker_without_native_document_date_match`；合計精確為 3,080。v1
  mandatory official-event gate 已撤回，須先轉成 v3 direct-edge work
  units，再回填 transition evidence、日期角色、stable identity、前後
  exact text、direct adjacency 與 anchor replay；
  `canonical_write_authorized=false`。
- 第一批 5 個 history closure canary 已逐份核對官方 ODT：5/5 都明寫
  `自…生效`、有完整舊／新欄，且新欄與 2026 whole/chapter endpoint
  相等。這只把 source-local 日期角色確認為 5/5；PG event/effect admission
  仍為 0、direct predecessor 與歷史 anchor replay 仍為 0，因此法律
  closure delta 是 0，逐條完整性仍是 0/1,548。
- stage-only continuous updater 曾在真實 PostgreSQL 排程通過 scheduled
  poll 與 proposal fires；現行 deterministic poll 已固定為 task 260、
  每 15 分鐘執行。來源 bundle／corpus bundle會保留公告明列的
  全部附件，包括多 PDF、ODS 與 ODT；兩則真實工作均驗到 primary-host Claude
  failure／timeout 後只啟動一次 worker-host Codex fallback，並安全停在
  `staged_needs_review`。`AUTO_PROMOTION_ENABLED=false`，尚未寫 canonical
  history。proposal dispatch 現已停用，不再呼叫 Claude。付費站另由
  task 276 依四個 read-only projection 的內容 fingerprint 判斷是否部署；
  它不做法律裁決或 canonical promotion。
- 2026-07-29 最新 fresh live observation：25 個 update work items
  分別為 1 `corpus_registered`、9 `staged_needs_review`、
  2 `failed_terminal`、2 `partition_required`、11 `ignored_non_rule`。
  9/9 candidate proposals 均需人工複核。兩個 terminal works 各自保有
  primary→fallback 的 immutable failure receipt；recovery-v2 additive
  migration 已套入 live，舊 queue／transition／attempt rows 與 fingerprints
  均未改動。兩筆 legacy receipts 已 hash-bound admission 為 2 列 failure
  evidence／4 列 attempt evidence，未偽造 PostgreSQL worker-attempt rows；
  兩筆 generation 2 都以零 model calls、零 execution jobs、零 candidate
  或 bundle claims 結束為 terminal `partition_required`。canonical history
  schema 仍不存在。
- GPT Pro post-audit v2 以 `C/H/M/L=0/0/1/2` 接受 R2 stage-only
  worker/runtime/recovery repair。依其條件，legacy admission 現在明列
  `sha256_hex_v1` attempt identity、immutable JSONL origin、verifier
  contract/code/output schema 與 admission payload hash。尚未關閉的 Medium
  是 live Claude model resolution／zero-custom-context isolation canary；
  在此收據通過前，不執行 cefiderocol official-source canary，也不解除
  repair hold。
- synthetic、stdin-only、零官方來源的 primary Claude isolation canary
  已執行，但在成功 inference 前以 code 1 結束，stdout 0 bytes；因此實際
  resolved model 仍不可觀測，tools／MCP／custom context／plugin execution
  也只能證明設定層隔離，不能證明 event 層為零。狀態是
  `routing-observation-incomplete`；repair hold 保留，official-source
  canary 仍未獲授權。
- 保留上述失敗 receipt 後，以修正過的同一路徑重跑 534-byte synthetic
  canary：13.028 秒成功，selected model 精確解析為第一方
  `claude-sonnet-5`，CLI 另透明回報第一方 Haiku auxiliary；
  `web_search=0`、`web_fetch=0`、permission denial=0。safe mode 明列停用
  CLAUDE.md、skills、plugins、hooks、MCP、commands、agents、styles 與
  workflows；managed settings 僅有 root-owned `autoCompactEnabled`
  boolean，session persistence 關閉。獨立 runtime review C/H/M=`0/0/0`，
  44 項 hostile process／overflow／drift tests 通過，結束後 isolated
  process 與 runtime dir 都是 0。這只解除一次 stage-only official-source
  canary 的 block；repair hold 與 canonical mutation 仍未授權。
- 第一筆指定 work item 的 official-source canary 已開始：
  `cf546edf-7979-5ef8-8dec-7c80e538cd59`（cefiderocol/Fetroja）。6 個
  resources／4 個正式附件已形成 content-addressed source bundle，
  bundle ID
  `4664185ecf5a642776ebe7985f18be516b5910b0d9a71f1a3717c352ae669a44`、
  fingerprint
  `fa5a2c9410735374947a50c56afd992ff9fb5641a03eb8a6611ca633f1fc55ae`。
  流程在模型呼叫前 fail closed：正式頁的發文字號是
  `健保審字第1150055418號。`，且公告事項有兩段；舊 parser 不接受末尾
  全形句號並只保留第一段。work item 安全停在 `acquired`，model calls
  為 0。Additive manifest v1.3／normalization rule 1.1.0 已完成真實
  bundle replay，精確保存 raw 文號、兩段公告與四附件；修補經獨立
  re-review 判定 `SHIP`、C/H/M/L=`0/0/0/0`。live registrar 已升至
  manifest v1.3，corpus filesystem、PG progress 與 active audit 均驗證。
  proposal suitability gate 因同時看見父層 `10.3` 與 leaf `10.3.8`
  而安全停在 `partition_required`，reason=`MULTI_RULE_DOCUMENT`，
  worker calls／attempts 都是 0，沒有 candidate 或 canonical write。
  post-canary audit 為 C/H/M/L=`0/0/1/0`：窄義 parser/runtime repair
  hold 已解除。其後新增 hierarchy-aware suitability v2：只有唯一 leaf、
  其餘候選全為 dot-boundary 祖先，且祖先沒有獨立 comparison row 時才
  collapse；平行 leaves 或祖先獨立成列仍 fail closed。原封存
  cefiderocol packet 的唯讀重算已由 `10.3`＋`10.3.8` 收斂為 leaf
  `10.3.8`，decision=`suitable`；獨立 review 為 `SHIP`、
  C/H/M/L=`0/0/0/2`，兩個 Low 測試缺口均已補強。這只解除狹義父節／子條
  誤判；舊 terminal row／receipt 未改寫，新 recovery generation 尚未建立，
  worker calls 仍為 0，所以仍沒有評估 Claude／Grok 能力。一般多條文
  partition、source-universe 與 legal-history completeness hold 均維持。
- 2026-07-28T04:36:17+08:00 fresh live read-only observation：21 個 work
  items 為 2 `failed_terminal`、8 `ignored_non_rule`、2
  `partition_required`、9 `staged_needs_review`；9/9 candidate proposals
  都是 `needs_review`。cefiderocol 的 `work_generation` 仍為 0 rows，
  canonical legal-history schema 仍不存在。
- 2026-07-27T16:09:28Z 前次 live observation：21 個 update work items
  分別為 3 `selected`、1 `corpus_registered`、8
  `staged_needs_review`、1 `failed_terminal`、8 `ignored_non_rule`；
  8/8 candidate proposals 均需人工複核。該 terminal item 的 primary 與
  fallback 都 timeout，failure receipt 已持久化，沒有自動重試成 canonical
  寫入。Corpus registrar 的 manifest v1.2 與完整函式簽章 hardening 已套用
  並核對 live attributes／ACL。
- 2026-07-27T13:01:41Z 再以 fresh read-only query 核對 live stage：
  immutable raw annotation stage 的 6,366/6,366 rows 仍為
  `unresolved_event`；resolution outcomes 為 6,360 `no_match`、6
  `invalid`、0 `resolved_candidate`。當時 7/7 proposals 均為 `needs_review`，
  canonical history schema 不存在。機器可讀 observation 已封存，避免
  文件進度與實庫狀態互相推論。
- NHI 現行整份／分章 anchor 已由正式 CLI 獨立列舉兩次，均得到 268 個
  resources，key-set 完全一致；266 個附件已全數實抓，267 個 unique
  artifacts／57,999,120 bytes 通過 raw verification。92/92 ODT 已解析為
  44,504 blocks／1,322 occurrence candidates，兩個 PG runs 均 sealed。
- 現行文字 authority 已由 Copper 指定並寫入機器可讀契約：健保署
  「最新版藥品給付規定內容（分章節）」頁是 sole current-text authority，
  ODT 為主要結構解析格式；最新整份檔降為 non-authoritative quality
  cross-check。639 條中的 33 個 whole/chapter 差異仍完整保存，但不再
  阻擋 canonical 分章內容發布，也不要求逐條選邊。
- NHI `lp-3258` 法規公告 listing adapter 已依 live DOM／query pagination
  修正並做兩輪全量、未先篩關鍵字的 enumeration：43/43 頁、858/858 rows，
  兩輪 resource JSONL byte-identical，resource-key set 完全一致；858/858
  detail pages 與 2,400/2,400 attachments 亦已抓取並 sealed。NHI 與 FINT
  的 parsed metadata 再按正規化正式文號分組對帳：NHI 858 rows／847 keys，
  FINT exact phrase 366 rows／365 keys，交集 217、NHI-only 630、
  FINT-only 148，union 995；另有 7 個 collision keys，因此不能做一對一
  join。這關閉可重跑的 source-surface discrepancy inventory，不關閉
  relevance、同義 query、法律來源或逐條 event/effect。
- 同批 occurrence header multiset preflight 已完成：整份 662、分章 660，
  其中 655 個相符、整份獨有 7、分章獨有 5。這是非阻擋的 discrepancy
  inventory；只比較條號／標題 occurrence，不是全文逐條 parity。
- 後續已用 sealed lossless structural rows 重建現行整份／分章各 639 條
  完整條文並逐條比對；606 條全文相同、33 條不同，無結構 blocker。這
  證明 whole cross-check 與 canonical 分章頁確實不一致；其中 19 個是
  leafmost mismatches，其餘是子條文差異向父層傳播。現行投影固定使用
  canonical 分章頁，不再把差異當成發布 blocker。
- 19 個 leafmost mismatches 已逐條 exact diff 並暫分為：6 個版本／日期
  實質差異、6 個 list-marker 結構差異、6 個純標點、1 個尾端補充表 layout。
  `8.2.16` 的分章檔包含 115/8/1 future-effective 版本，因此 reader 必須
  區分「官方最新版文字」與「法律生效狀態」；這不改變分章頁的文字
  authority。
- 已完成 PG-driven 單條文 reader template：`?rule=0.4` 只顯示 `0.4`
  最新全文及其 9 組歷史 diff；`0.2` 的 15 份相同來源觀察則正確折疊為
  1 個文字版本、0 組 diff。全域搜尋從 12 條 index 依藥名／條件選路。
  兩欄桌面、手機堆疊、紅綠文字標籤與官方來源連結均由 sealed PG
  projection 產生，不含手寫條文或 browser-side diff。正式付費站現已接
  639 條 current API、公告 feed、reviewed terminology 與 2.6.1
  future-effective patch；完整歷史仍依逐條 evidence gate 慢慢補入。

## 尚未完成

- 完整官方來源宇宙：MOHW FINT 仍只封閉已取得的 targeted
  「精確字串＋日期窗」；空關鍵字 17,497-row surface 不是完整法律來源宇宙，
  也不再是主取得 gate。NHI current
  whole／chapter 的 acquisition 已關閉，canonical 分章頁已選定，整份
  cross-check 的 33 個差異不阻擋現行投影；2026-07-27 sealed NHI listing
  capture 的 858-row index 與 858/858 detail HTML
  皆已兩輪擷取，兩輪各解析出相同的 2,400 個附件 URL 與 5 個零附件頁；
  2,400/2,400 附件已抓取（476,139,573 bytes、2,396 unique artifacts、
  0 issues）並 sealed 到 append-only PG acquisition stage。NHI↔FINT
  文號分組對帳留下 NHI-only 630、FINT-only 148 及 7 個 collision keys；
  相關性、附件語意、同義 query與法務來源仍待 closure；2026-07-29 live
  surface 已為 859 rows，證明 listing 會變動。
  歷史精確詞資料的 431 PDF 已完成 text＋geometry extraction，但 7 個
  zero-word pages 仍需 OCR／視覺覆核；147 ODS 已完成 typed cell
  extraction；13 images 已 render＋OCR 但仍有 13/13 visual review；347/347
  OLE 已完成 CFB inventory 與 Word／Excel typed extraction，344 份有原生
  typed output，另 3 份 Word（5 頁）明列為 image-only visual review。
  PDF／OLE／ODS 的原生文字已接入 date/designation matcher；仍須解析法律
  effect。OCR 只作非 authoritative 搜尋候選。
- 法律生效日與 transition evidence ledger；公告以 optional notice link
  保存。
- 14 份年度整編檔尚未全部 materialize 成 canonical single-clause
  observations、presence/absence 與 create／amend／delete／restore／move
  candidates；這是下一個主要 deterministic milestone。
- 6,360 個有效 source date annotations 的日期角色／transition evidence
  adjudication；
  另 6 個 raw slash-triplet occurrences 已終結判為非日期劑量；
  exact marker backfill 已完成；cross-format preflight 找到 2,034/3,080
  原生文字同日期候選及 909/3,010 同檔日期＋正式條號候選。第一輪舊
  event resolver 的 0/6,360 只表示沒對上那 5 個 future-effective 新公告，
  不能當 v3 completion gate，也不能推論舊公告不存在。
- 穩定條文身分、條號重用、split／merge／move／restore／correction。
- cumulative anchor event replay。
- 全庫經法律證據驗證的 direct-predecessor diff；`通則` 已完成的 17 條
  same-clause source-observed text-state diffs 明確不冒充法律
  direct-predecessor edges。
- ATC raw acquisition 與 portable schema 已可重跑，但 public normalized
  linkage release 尚未產生；legacy formulary 比同日官方 CSV 多 148 列，
  508 個品項→條文 edges 未解析，rule→ATC 仍只允許標示為
  product-evidence-derived，不可宣稱整個 ATC class 受該條文規範。
  INAE3000 current API 是既有 runtime 的 ATC／給付 reference direct
  evidence 與每週 freshness lane；IODE 月檔才是 clean-room immutable
  rebuild baseline。兩者必須保存各自 snapshot／row provenance，不可互相
  覆寫成一張無版本 current table。
- anchor-gated canonical promotion；需讓 future-effective snapshot 先排程，
  到生效日且 replay 通過後才成 current，前一版才轉為 history。
  多輪獨立 disposable-PG review 已依序找出來源綁定、時間鏈、MIME
  self-attestation、假 ODF ZIP、壞 CRC payload 與 51-byte 假 PDF 等
  High。最新 fail-closed 草案把 release-linked ODT、ODS、PDF 全部設為
  observation-only；三個 format policy 均無正向 lane，須等 governed
  external full-document verifier 才能另行開放。42/42 專項及 271 項
  public suite 通過（6 skip）；第八次獨立 disposable-PG review 的
  C/H/M/L 為 0/0/1/2，local Critical／High gate 已清；migration 尚無
  正向 lane，也未套用 live PostgreSQL。
- GPT Pro 已對 exact fingerprinted public-method packet 回覆
  `PRO_METHOD_AUDIT=ACCEPT`，C/H/M/L 同為 0/0/1/2；明確維持
  `LEGAL_HISTORY_COMPLETE=false`、`CANONICAL_LIVE_APPLY=BLOCKED` 與
  `PUBLICATION_AUTHORIZED=false`。唯一 Medium 是尚無 governed positive
  full-document verifier／admission path。兩個 Low 已轉為 reader/API
  regression：`chapter:00` 永不呈現為官方「第 0 章」，每個 coverage
  numerator 必須連同 population、exclusions 與 claim limit。
- 全庫 normalized public clause dataset 與 SQLite snapshot；`通則` 的
  12-clause JSONL 與 SQLite projection 已完成。
- v2 acquisition/structural 的 typed-row JSONL↔SQLite projection。
- v2 clean-room rebuild 與 final-commit code-hash binding。
- 付費站正式真實資料 API／讀者 route 已完成；待續工作是逐條歷史、
  full-vocabulary expansion，以及新公告各自的 deterministic structured
  loader，不能把 RSS 已取得誤稱為條文內容已自動解析。

## 目前完整性結論

**逐條文歷史目前不完整。** 日期註記是缺口偵測器，不是舊版全文；只有在
每個 marker 都已抽取並取得終結日期角色／transition 裁決、每個 accepted
transition 都有至少一種直接官方 evidence basis、完整 before/after
snapshot、相鄰 edge，且 cumulative anchor replay 與來源宇宙 cut 都通過
後，單條才可標示
`evidence_complete_to_declared_cut_for_enumerated_official_versions`。
公告 linkage 另計，不是必要 gate。

2026-07-27 的舊契約 scoreboard 為 **0/1,548 條通過完整性 gate**。983 條
至少有一個有效日期候選，但尚未依 v3 契約裁決；其餘 565 條沒有有效日期
候選，也不能因此假定從未修正。

因此可對外說「0/1,548 尚未通過完整性認證」，不可改寫成「已證明 1,548
條都有缺版」。日期讓缺口 audit 變容易，不代表重建工作已完成。

下一步不是派 agent 逐筆量產，而是 M1/M2：建立 v3
`transition_evidence`／optional `transition_notice_link` schema、validator
與 v1→v3 queue converter，再凍結 10 個代表性 pilot packets。Copper 明確
指示恢復 dispatch 且 pilot 通過後，才可分批處理。

注意：第一次 acquisition run `43ecabc6-64c6-4f30-80ec-ecebe25ea361`
在雙輪驗證時發現 RowNo-based resource identity 缺陷。該 immutable run 留在
PG 作 audit evidence，標記為 `superseded_by_methodology`，不作 release input；
正式 stage 是上列 corrected run `51189ce2…`。

逐項關閉證據見 [docs/gap-register.md](docs/gap-register.md)。

## 2026-07-29 — 2.6.1 未來公告、表一門檻工具與無橫向滑動讀者已上線

- 正式載入 `健保審字第1150671962號`；公告日 115/07/28，生效日
  115/09/01。附件 SHA-256 固定為
  `207dde0b40e9ed0238b6b40746f2450d98205f6d39d5e167ec2b41c9ec8f9e44`，
  397/397 個 ODT blocks 全部 exact-once accounting。
- 新增 v21 `nhi_rule_history_announced` schema，保存一個 immutable
  notice event、四個 effects、2.6.1 patch、337 個 source components、
  29 個 inputs、6 個風險層、21 個 DNF branches、34 個 predicates 與
  609 個給付品項 membership（表一 493、表二 exactly 116）。Sealed row
  mutation 被拒，loader replay 為 idempotent。
- 依 GPT Pro `REPAIR`，同一公告另修 2.6.2、2.6.3 與給付品項，故
  `partial_event_projection=true`。因附件的表二本文明列「以下略」，
  公開資料固定稱 source-exact amendment patch，不偽裝成完整 future
  clause。`display_lifecycle=future` 只供顯示；
  `legally_auto_selectable=false`，本輪沒有日期到點自動裁決。
- 判斷器限縮為「表一 LDL-C 起始治療門檻檢查」。Outcome 為
  `table1_threshold_met`、`table1_threshold_not_met`、
  `requires_table2_assessment`、`insufficient_information`。較高風險
  unknown 會阻擋降級；未知品項 fail closed。PG reference evaluator 與
  browser evaluator 的 golden cases 相同，表二 canary `AC46402100`
  正確轉往表二。
- `read-api` commit `914d56e` 已部署，
  `/api/drugs/reimbursement-rules/announced?clause=2.6.1` live 回傳一個
  patch、337 components、609 products、116 Table-2 products；
  `/healthz.commit=914d56e59ca3`。
- `personal-website-s` commit `daacfdb` 已部署為 Cloudflare Pages
  production `cb91c1ba-ee45-402e-a0e9-c3601a0af4e0`。付費頁把未來
  2.6.1 放在仍有效現行全文上方，明示 115/9/1、預設不開啟判斷器，
  每次結果重複生效日。Authenticated JSON SHA-256 =
  `a4fbef1bd8f3c56c3868e906944b6043d2bc8c8b3573d1640a5797fa412873cf`。
- 回應 Copper 的橫向滑動問題，讀者欄小於 900px 時不再顯示寬表，
  而是每個病人條件一張直向卡；短欄位兩欄排列，長處方用 native
  `<details>` 展開。正式站 390px 驗證為 `scrollWidth=clientWidth=390`、
  8 cards、0 visible wide tables、0 overflowing elements。
- PG task 276 仍每 15 分鐘執行，但 source contracts 由四個增為五個。
  Controller 在 fingerprint 前 idempotently 載入這個 hash-locked
  supported patch；payload 或 date-derived lifecycle 改變會觸發完整
  subscriber rebuild、deploy 與 authenticated exact-SHA verification。
  一般新公告仍先由 task 260 取得並顯示於 notice feed；沒有 reviewed
  deterministic loader 的公告不會被假裝成已結構化條文。
- GPT Pro R3 post-verification audit 已送出；正式稽核 prompt：
  `docs/audits/2026-07-29-dyslipidemia-future-version-r3-post-audit-prompt.md`。

### 手機寬表修復與 R3 收尾

- 正式付費頁已由 commit `b0be75c` 部署為 Cloudflare Pages production
  `1ed7f4a7-bf50-4fbd-8d0f-5daac9199321`。窄版不再要求橫向滑動：兩張
  五欄表在 390px reader 轉成 8 張逐列縱向卡，`clientWidth` 與
  `scrollWidth` 同為 390，0 個 overflow element、0 個 visible wide
  table。桌面空間足夠時仍保留原始表格。
- 正式 DOM 已把兩張 source tables 的 rowspan 展開後逐格比對卡片：
  table 0 為 6 source rows→5 cards，table 1 為 4 source rows→3 cards；
  row order、column label 與 value 的 normalized hashes 全部相等。收據：
  `docs/audits/2026-07-29-subscriber-nhi-rules-mobile-card-parity.json`。
- v22 release gate、API commit `5cf97d9` 與 active run
  `12484a94-7275-5199-97d1-d1876c45715f` 已上線；目前 resolution =
  `verified_scheduled`，生效日前可明示 opt-in，日期到達但尚未重新核對時
  會 fail closed 隱藏判斷工具。
- GPT Pro 最終重審確認：生效日 gate、34/34 predicates、21/21 branches、
  privacy canary 與卡片語意 parity 均已關閉。唯一剩餘 `REPAIR` 是原
  rollback drill 的 deactivate／activate 在同一 transaction；須改做兩次
  committed transactions，並由 fresh API／subscriber sessions 證明正式
  頁確實先撤下、再恢復。這是 recovery evidence 缺口，不是手機 UI 缺口。
  本輪依審核契約不再靜默進入第二個 remediation loop。

### 完整條文合成與健保給付代碼連結

- v23 新增 `composed_clause_version`、逐段
  `composed_clause_block`、`reimbursement_product_snapshot` 與
  `composed_clause_reimbursement_code`。2.6.1 不再停在
  `patch_only`：完整未來版本由 336 段公告新文與 70 段未變更現行文
  確定性合成，共 406 段；每段保留來源 lane、artifact hash、locator 與
  raw text hash。完整文字 SHA-256 =
  `7f371d5669da201c6dd7733d7883b81a851f961edd339773297ac04bb240e57f`。
- 健保給付代碼成為獨立、版本化的 applicability dimension。609 個 10 碼
  給付代碼連到 2.6.1 的特定 `version_id` 與分支：116 個表二例外是公告
  逐碼明列；493 個表一 default 是當期 C10 母表扣除該官方例外集合。
  ATC 仍供分類與搜尋，不再用來推論法律分支。
- 修正後 active API release 是
  `b57b7f47-881c-592b-b541-d63ec3b08bee`，loader 1.2.1，sealed
  fingerprint =
  `196e28a39bf1eab6561969dca2059367415789b5cc6550e72491fe9e65d931af`。
  同一 ODT 即使換暫存檔名，input、output 與 sealed fingerprints 仍完全
  相同。
- API 在既有 announced contract 下增加
  `composed_clause` 與
  `nhi-reimbursement-rules/clause-reimbursement-code-links/v1`；
  付費站可用健保代碼、品名、成分或 ATC 搜尋產品，但正文不直接塞代碼。
- 正式付費頁已改成完整新版條文、直向卡片、116 品項例外目錄與產品代碼
  查詢。390px 實機版 `scrollWidth=clientWidth=390`，0 個橫向溢出元素；
  `AC46402100` 正確顯示為表二例外。
- task 276 的 deploy 後 freshness race 已改成 cache-bypass 與 bounded
  retry；最新執行狀態為 `done`。這個 schema 可由後續 reviewed 公告 loader
  重用，不必為每條文另寫靜態網頁。

### 機械版本治理、共用渲染與相鄰版本 diff

- v24 把「發布新版」完成為單一條文版本交易：新版本、406/406 tagging
  scan receipts、6 個 admitted terminology occurrences 與相鄰版本 diff
  一起封存；active run =
  `b190b59e-6812-55d8-b5da-1ce64c13d5ee`，sealed fingerprint =
  `07518caac5b71bee1157c2d4a17773526ee3e4ab23d6b0a0847a1fd3e0878040`。
- 版本單位固定為單一條文。最新發布版置頂並顯示生效狀態；原最新版本自動
  成為 immediate predecessor，進入可收合的歷史區。Diff 只比較相鄰文字
  版本；`ABC → ABCD` 只產生「本版新增 D」，不得虛構「本版刪除」。
- API 同時提供共用
  `nhi-reimbursement-rules/render-plan/v1` 與
  `nhi-reimbursement-rules/adjacent-version-diff/v1`。付費前端不再自行
  regex 標記或計算 diff；來源 block identity、順序與重組後文字任一不符
  都 fail closed。`read-api` live commit =
  `d884e092bd0e`，正式自檢通過。
- 付費站 `2.6.1` 現以「最新條文 2026.09.01」呈現，未生效警示置於標題
  下方；上一版 2019.02.01、歷史 diff、116 項逐碼表皆預設收合。桌面與
  390px 手機均只有一個搜尋框，沒有橫向溢出；複合條件、日期與語意詞採
  同一 render plan。
- 前端對抗式稽核發現 Astro scoped CSS 沒有套用到 JavaScript 動態節點，
  造成紅色條件退回瀏覽器黃色 mark、已收合的 116 項仍全部展開。修正不是
  單條 hotfix，而是把本頁動態 reader 改成共用 global style，並加入
  `details` 收合回歸測試。
- 正式付費站 commit =
  `a2ff58d3726399fbb8b2fc2a38ad50f12645b8d2`，production deployment =
  `b32fd9ff-4885-447f-9c68-0470893e5026`。排程 controller 已重跑並以
  authenticated exact SHA 驗證線上 JSON：
  `eb3a04288c8d9c3394b27634335b5a216155008f373e632f0ced387c6eb07aeb`。
- 治理規則已固定：稽核 agent 只找邊界案例並開 rule finding；修復必須
  變成 parser／schema 規則、回歸測試與全量 replay。Agent 不直接改條文，
  前端也不得為個別條文藏特例。未被既有 deterministic parser 支援的新
  格式會停在公告 feed 與 audit queue，不會假裝已結構化。

## 2026-07-29 — v25 單條文正規化與 exact diff

- 公開方法學已改寫為 Work／Expression／Manifestation、完整性狀態、
  source span 守恆、實體／邏輯表格值分離，以及 deterministic／agentic／
  human 三種工作邊界：
  `docs/clause-normalization-and-diff.md`。
- GPT Pro 第一輪架構稽核為 `REPAIR`。已補上 persistent Work 身分、
  expression relation、scalar 與 UTF-8 byte source spans、table physical
  與 logical state、append-only normalization／diff runs，以及 agent 不得
  直接指定 verified identity／adjacency／completeness 的限制。
- v25 additive shadow schema 已上正式 PG。active normalization =
  `16d5abd5-a8aa-5d35-8a4d-3e3edabb7598`，保存 2 個完整 Expression、
  478 個 source blocks、87 個 nodes、6 張表與 486 個 cells。active exact
  diff = `cc4acbaf-559d-5148-9773-f5f023e36561`。
- 版本全文以同一條文 Work 身分產生一筆可雙向重建的 exact diff；85 筆
  node lineage 中，83 筆無唯一對應者留為 `alignment_unresolved`，不再
  偽裝成 83 次新增／刪除。2.6.1 的七個 exact segments 全部只有
  unchanged／inserted，因此顯示分類為「本版新增」，符合
  `ABC → ABCD` 不製造刪除側的規則。
- 正式 mutation matrix 已驗證 UPDATE、DELETE、INSERT、UPSERT、COPY、
  TRUNCATE 與 control-event 改寫全部被 PG 擋下。兩段式操作演練另以一筆
  committed deactivate 讓 fresh API 實際回傳 503，再以另一筆 committed
  reactivate 恢復同一 sealed runs；前後 API bytes SHA-256 均為
  `f14b6e32bb32e887e1fb19c00c7eb678f4f373342ab37fe62a4af585ff69f104`。
- 全部 Python 測試 495 項通過 488、跳過 7；無失敗。read-API service 已以
  v2 document／exact-diff contract 讀取正式 active views。付費站投影與
  live reader 驗證完成後，將同一批實際收據交 GPT Pro 第二輪裁決。
- 同一 active runs 已輸出 20 個 canonical JSONL relations、2,238 筆
  logical rows；離線重建 SQLite 3.50.4 後 `integrity_check=ok`，逐表
  PostgreSQL↔JSONL↔SQLite parity 全部通過。SQLite 檔本身不進 Git，
  可由公開 JSONL 隨時重建；本次重建 SHA-256 =
  `87512d7d2bb8c9cd4b8e1a79c8d332490db424f0105b7e49fec0db225a78085a`。

## 2026-07-29 — v25 正規化、完整條文合成與 diff 通過 GPT Pro 最終稽核

- 付費站 commit
  `3a4eb25ed7bc320b0d356c9388b342ca20ecb497` 已部署為 production
  `bafa486d-0854-4796-b833-27ac94f87381`。正式登入頁的 2.6.1 有四個
  正規化表格元件、130 張 responsive row cards、預設收合歷史區，
  桌面雙欄 diff 與 390px 單欄 diff；390px
  `scrollWidth=clientWidth=390`。live subscriber JSON SHA-256 =
  `e00acb98c25b96ac5791c92ee4cab4616c63522601673fed083806c6f9c4b9d4`。
- GPT Pro 全量 post-verification audit 先回 `REPAIR`，但只剩一個 Major：
  原封包沒有攤開 2026-09-01 `verified_composite` 的完整性證明。資料本身
  已在 sealed PG／API／JSONL；缺的是可重算收據，不是條文缺版。
- 新增 deterministic
  `src/nhi_rule_history/clause_document_composition.py`。它從 read-only API
  與 canonical JSONL 重新驗證 406 個 ordered components，並由 JSONL
  新建 SQLite：
  - current Expression = `source_complete`；
  - future Expression = `verified_composite`；
  - 336 個 `amendment_exact`＋70 個 `predecessor_inherited`；
  - manifest
    `sha256:b241aea8f2fad47d35a6eaf334ebe7677cafe82ab92d5a5f888ef5655a98e8db`
    可完整重算；
  - 9,249 scalars／13,983 UTF-8 bytes 被 component envelopes exact-once
    覆蓋；
  - 398 個非空 blocks 的 source spans 完整重播，8 個實體空格不虛構
    source span；
  - 公告 `(以下略)` marker 留在公告觀察層，但不進完整 Expression；
    公告對省略的 Table-2 body 擁有 0 個 source spans；
  - 沿用的 70 blocks 逐一等於前版 blocks 2–71；
  - API／JSONL／SQLite 的 completeness、manifest 與 component provenance
    一致；
  - SQLite `integrity_check=ok`、`foreign_key_check` 無 rows。
- GPT Pro 讀取此單一 evidence delta 後明確回覆
  “The sole Major blocker is closed.”，最終 verdict = `PASS`。完整鏈：
  `docs/audits/2026-07-29-clause-normalization-v25-post-verification-reconciliation.md`。
- 新增 supplementary-plane emoji＋combining-mark 的
  scalar／UTF-8 regression fixture。全 repo 現為 496 tests：
  489 passed、7 environment-gated skipped、0 failed。
- `PASS` 只適用 2.6.1 v25 production canary 與正規化／diff 方法，不代表
  全部歷史條文已重建完成。
