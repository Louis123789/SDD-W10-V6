"""0C 負責：AI 解讀層（ai_parser.py）的測試。

這一層不呼叫真的 AI：直接把「AI 可能的回覆」交給 parse_reply()，檢查整理出來的欄位。
上面兩個是老師的範例；請在「第一輪」「第二輪」下面加上你的測試。
"""
import pytest

import ai_parser


# ---------------- 範例（老師提供）----------------
def test_parse_standard_reply():
    result = ai_parser.parse_reply("登記|雨傘|圖書館", "我在圖書館撿到一把傘")
    assert result["action"] == "登記"
    assert result["category"] == "雨傘"


@pytest.mark.parametrize("reply, user_text, field, expected", [
    ("", "隨便說說", "action", "未知"),          # AI 沒回覆
])
def test_parse_reply_fields(reply, user_text, field, expected):
    assert ai_parser.parse_reply(reply, user_text)[field] == expected


# ---------------- 第一輪：請從這裡開始加 ----------------

@pytest.mark.parametrize("reply, text, field, expected", [
    ("【登記】|【雨傘】|圖書館。", "我在圖書館撿到一把雨傘", "action", "登記"),   # AI 多了符號
    ("認領|未知|未知", "我要認領 3 號", "item_id", 3),                           # 編號從原話抓
    ("查詢|耳機|教室", "有人撿到耳機嗎", "category", "耳機"),                    # 正常的類別
    ("查詢|耳機|月球", "有人撿到耳機嗎", "location", "未知"),                    # 地點不在清單
])
def test_parse_reply_cases(reply, text, field, expected):
    assert ai_parser.parse_reply(reply, text)[field] == expected
    
# ---------------- 第二輪：邊界與錯誤情況 ----------------

# P-A2：類別欄出現兩個類別時，取最早出現的那一個
@pytest.mark.parametrize("reply, text, expected", [
    ("查詢|雨傘水壺|教室", "有人撿到東西嗎", "雨傘"),
    ("查詢|水壺雨傘|教室", "有人撿到東西嗎", "水壺"),
])
def test_parse_reply_two_categories_takes_earliest(reply, text, expected):
    assert ai_parser.parse_reply(reply, text)["category"] == expected


# 兩位數編號：「認領 12 號」要抓到 12
def test_parse_reply_two_digit_id():
    assert ai_parser.parse_reply("認領|未知|未知", "我要認領 12 號")["item_id"] == 12


# AI 少回一欄（只回 查詢|耳機）：地點要是未知
def test_parse_reply_missing_location_is_unknown():
    assert ai_parser.parse_reply("查詢|耳機", "有人撿到耳機嗎")["location"] == "未知"

# ---------------- W12 第一輪 ----------------
@pytest.mark.parametrize("text, expected", [
    ("我要認領３號", "我要認領3號"),
    ("認領１２號", "認領12號"),
    ("沒有數字", "沒有數字"),
])
def test_w12_to_halfwidth_digits(text, expected):
    assert ai_parser.to_halfwidth_digits(text) == expected

# ---------------- W12 第二輪 ----------------
@pytest.mark.parametrize("text, expected", [
    ("０", "0"),
    ("２０２６年", "2026年"),
    ("abc", "abc"),
])
def test_w12_to_halfwidth_more(text, expected):
    assert ai_parser.to_halfwidth_digits(text) == expected