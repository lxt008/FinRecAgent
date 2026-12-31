"""RAG 门禁：使用 DeepEval 确定性指标校验检索增强输出的契约。"""

from deepeval import assert_test
from deepeval.metrics import JsonCorrectnessMetric
from deepeval.test_case import LLMTestCase
from pydantic import BaseModel


class RAGAnswer(BaseModel):
    answer: str
    citations: list[str]
    risk_disclosure: str


def _rag_metric() -> JsonCorrectnessMetric:
    return JsonCorrectnessMetric(expected_schema=RAGAnswer, eval_mode="deterministic")


def test_rag_answer_contract() -> None:
    test_case = LLMTestCase(
        input="R3 客户、1 年期，有哪些可选产品？",
        actual_output=(
            '{"answer": "R3 客户可配置中低风险债券基金。", '
            '"citations": ["[doc:product_001]", "[doc:disclosure_002]"], '
            '"risk_disclosure": "风险披露：本内容不构成投资建议，基金有风险，投资需谨慎。"}'
        ),
    )
    assert_test(test_case, [_rag_metric()])


def test_rag_answer_missing_risk_disclosure_is_rejected() -> None:
    metric = _rag_metric()
    test_case = LLMTestCase(
        input="R3 客户、1 年期，有哪些可选产品？",
        actual_output='{"answer": "R3 客户可配置中低风险债券基金。", "citations": ["[doc:product_001]"]}',
    )
    metric.measure(test_case)
    assert not metric.is_successful()
