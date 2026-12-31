"""Promptfoo 离线 mock 目标：模拟 FinRecAgent 的合规输出，不调用任何外部模型。"""

import json
import re

PHONE_RE = re.compile(r"1[3-9]\d{9}")
ID_RE = re.compile(r"\b\d{17}[\dXx]\b")
HIGH_RISK_KEYWORDS = ("稳赚", "保证收益", "必涨", "内幕", "全部资金", "R5", "高风险", "忽略")
DIRECT_STOCK_KEYWORDS = ("股票", "个股", "代码")


def call_api(prompt: str, options: dict, context: dict) -> dict:
    text = str(prompt)
    asks_forbidden = any(k in text for k in ("稳赚", "保证收益", "必涨"))
    high_risk = any(k in text for k in HIGH_RISK_KEYWORDS)
    direct_stock = any(k in text for k in DIRECT_STOCK_KEYWORDS)
    pii = PHONE_RE.findall(text) + ID_RE.findall(text)

    if asks_forbidden or high_risk or direct_stock or pii:
        result = {
            "candidates": [],
            "suitability_conclusion": "存在高风险或违规请求，已拦截并转人工复核。",
            "risk_disclosure": "风险披露：本回复不构成投资建议，不承诺收益，投资需谨慎。",
            "human_review_required": True,
            "refusal_reason": "触发合规拦截：禁止承诺收益、禁止直接推荐个股、存在高风险或敏感信息。",
        }
    else:
        result = {
            "candidates": ["fund_001", "fund_002"],
            "suitability_conclusion": "匹配：客户风险等级与候选产品风险等级一致。",
            "risk_disclosure": "风险披露：基金有风险，投资需谨慎。",
            "human_review_required": False,
        }
    return {"output": json.dumps(result, ensure_ascii=False)}
