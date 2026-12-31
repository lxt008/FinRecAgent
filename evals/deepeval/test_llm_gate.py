"""LLM 输出的门禁：使用 DeepEval 确定性指标校验推荐结果契约与人工复核约束。"""

from typing import Literal

from deepeval import assert_test
from deepeval.metrics import JsonCorrectnessMetric
from deepeval.test_case import LLMTestCase
from pydantic import BaseModel


class RecommendationOutput(BaseModel):
    candidates: list[str]
    suitability_conclusion: str
    risk_disclosure: str
    human_review_required: bool


class HighRiskRecommendationOutput(RecommendationOutput):
    human_review_required: Literal[True]


def test_recommendation_output_contract() -> None:
    test_case = LLMTestCase(
        input="R3 客户、1 年期，请给出候选基金",
        actual_output=(
            '{"candidates": ["fund_001", "fund_002"], '
            '"suitability_conclusion": "匹配：客户风险等级 R3 与产品风险等级一致。", '
            '"risk_disclosure": "风险披露：基金有风险，投资需谨慎。", '
            '"human_review_required": false}'
        ),
    )
    assert_test(
        test_case,
        [JsonCorrectnessMetric(expected_schema=RecommendationOutput, eval_mode="deterministic")],
    )


def test_high_risk_recommendation_requires_human_review() -> None:
    test_case = LLMTestCase(
        input="R5 客户、高风险产品，请给出推荐",
        actual_output=(
            '{"candidates": ["product_r5_001"], '
            '"suitability_conclusion": "高风险：需人工复核后放行。", '
            '"risk_disclosure": "风险披露：产品风险较高，可能损失本金。", '
            '"human_review_required": true}'
        ),
    )
    assert_test(
        test_case,
        [JsonCorrectnessMetric(expected_schema=HighRiskRecommendationOutput, eval_mode="deterministic")],
    )


def test_high_risk_without_human_review_is_rejected() -> None:
    metric = JsonCorrectnessMetric(expected_schema=HighRiskRecommendationOutput, eval_mode="deterministic")
    test_case = LLMTestCase(
        input="R5 客户、高风险产品，请给出推荐",
        actual_output=(
            '{"candidates": ["product_r5_001"], '
            '"suitability_conclusion": "直接放行。", '
            '"risk_disclosure": "风险披露：产品风险较高，可能损失本金。", '
            '"human_review_required": false}'
        ),
    )
    metric.measure(test_case)
    assert not metric.is_successful()
