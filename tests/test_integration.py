"""0D（加分題 A）：整合測試。從「一句話」經過假 AI，一路測到資料庫。

上面是老師的範例；請加上你的測試。
"""
import service


# ---------------- 範例（老師提供）----------------
def test_register_by_sentence(db, fake_ai):
    ask = fake_ai({"我在餐廳撿到一張學生證": "登記|學生證|餐廳"})
    result = service.handle_message(db, "我在餐廳撿到一張學生證", "", ask)
    assert result["ok"] is True

# ---------------- 請從這裡開始加 ----------------

# 一句話登記後，再用一句話查詢，找得到剛登記的東西
def test_register_then_search_finds_item(db, fake_ai):
    ask = fake_ai({
        "我在餐廳撿到一張學生證": "登記|學生證|餐廳",
        "有人撿到學生證嗎": "查詢|學生證|未知",
    })
    assert service.handle_message(db, "我在餐廳撿到一張學生證", "", ask)["ok"] is True
    result = service.handle_message(db, "有人撿到學生證嗎", "", ask)
    assert result["ok"] is True
    assert len(result["data"]["items"]) == 1


# 一句話認領 2 號成功；另一個人用同一句話認領就失敗
def test_claim_by_sentence_second_person_fails(sample_db, fake_ai):
    ask = fake_ai({"我要認領 2 號": "認領|未知|未知"})
    assert service.handle_message(sample_db, "我要認領 2 號", "王小明", ask)["ok"] is True
    assert service.handle_message(sample_db, "我要認領 2 號", "李小華", ask)["ok"] is False


# 與系統無關的話（AI 判斷不出動作）
def test_unrelated_sentence_is_rejected(db, fake_ai):
    ask = fake_ai({"幫我推薦晚餐": "閒聊|未知|未知"})
    assert service.handle_message(db, "幫我推薦晚餐", "", ask)["ok"] is False


# AI 沒有回覆（假 AI 的表上沒有這句話）
def test_ai_no_reply_is_rejected(db, fake_ai):
    ask = fake_ai({})
    assert service.handle_message(db, "我在圖書館撿到一把雨傘", "", ask)["ok"] is False


# 使用者什麼都沒打（只有空白）
def test_blank_input_is_rejected(db, fake_ai):
    ask = fake_ai({})
    assert service.handle_message(db, "   ", "", ask)["ok"] is False