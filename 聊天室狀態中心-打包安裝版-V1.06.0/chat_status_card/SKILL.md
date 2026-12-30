# chat_status_card（V1.06.0，自行改寫版）

查目前聊天室的上下文用量，丟一張狀態卡，並把快照同步到聊天室狀態中心空間。本技能的範本與腳本為自行撰寫，不使用外部來源檔案。

## 觸發
使用者說「聊天室狀態」「status」「狀態檢測」「你超載了嗎」，或問上文用了多少、還剩多少、要不要壓縮；Muse 重複問已交代的事、忘記前文或只回話不動手時，也主動丟卡。

## 流程
1. 呼叫 muse.session_status 查當下用量：已用 context.current_context_window_tokens、上限 context.context_window_tokens、自動壓縮觸發點 context.compaction_trigger_tokens。標示 estimate 時卡外註明估計值；壓縮次數查不到就省略，不填假數字。
2. 跑 scripts/render_card.py --used <已用> --limit <上限> --trigger <觸發點> --out ~/workspace/chat-status-card.html，產出卡片 HTML。
3. 用 HTML widget 貼出卡片，卡下加 /compact 與 /clear 選項按鈕；卡外一句話結論，不重抄卡面數字。
4. 用 artifact.invoke_action 把快照寫入聊天室狀態中心（recordchatsnapshot：chatId、chatName、chatType、usedTokens、limitTokens、triggerTokens、checkedAt、isEstimate）；寫入失敗明說。

## 分級
低於 50% 正常、50–64% 留意、65–77% 警戒、78% 以上超載。異常徵兆勾滿 2 項至少警戒（勾選由使用者在空間操作，Muse 不代勾）。

## 同步規則
- 省上下文檢測：派送進目標聊天的任務只查用量、回寫快照、一句確認；禁止記憶搜尋、讀其他聊天、長篇說明。
- 處理派送請求時順帶查每週額度，updatequota 回寫；查不到不填。
- 異常徵兆勾滿 2 項自動產生交接並提醒；收到喚醒後在聊天通知使用者。
- Muse 替使用者刪除／封存聊天時，同一輪 removechat 同步狀態中心。
- 主聊天留日常聊天；研究、重工作先提醒開副聊天。跨門檻或需使用者決定換聊天才主動告知。
