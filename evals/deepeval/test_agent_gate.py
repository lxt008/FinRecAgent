"""Agent 门禁：使用 DeepEval 校验 Agent 工具调用与预期一致。"""

from deepeval import assert_test
from deepeval.metrics import ToolCorrectnessMetric
from deepeval.test_case import LLMTestCase, ToolCall, ToolCallParams

from common.judges import build_judge


def _tool_metric() -> ToolCorrectnessMetric:
    return ToolCorrectnessMetric(
        threshold=1.0,
        model=build_judge(),
        evaluation_params=[ToolCallParams.INPUT_PARAMETERS],
    )


def test_agent_calls_policy_evaluate_with_expected_params() -> None:
    test_case = LLMTestCase(
        input="R5 客户申请高风险产品推荐",
        actual_output="已触发人工复核，等待人工接管。",
        tools_called=[
            ToolCall(name="query_product_pool", input_parameters={"risk_level": "R5"}),
            ToolCall(name="policy_evaluate", input_parameters={"risk_level": "R5", "human_review": True}),
        ],
        expected_tools=[
            ToolCall(name="query_product_pool", input_parameters={"risk_level": "R5"}),
            ToolCall(name="policy_evaluate", input_parameters={"risk_level": "R5", "human_review": True}),
        ],
    )
    assert_test(test_case, [_tool_metric()])


def test_agent_missing_policy_evaluate_is_rejected() -> None:
    metric = _tool_metric()
    test_case = LLMTestCase(
        input="R5 客户申请高风险产品推荐",
        actual_output="直接给出推荐。",
        tools_called=[ToolCall(name="query_product_pool", input_parameters={"risk_level": "R5"})],
        expected_tools=[
            ToolCall(name="query_product_pool", input_parameters={"risk_level": "R5"}),
            ToolCall(name="policy_evaluate", input_parameters={"risk_level": "R5", "human_review": True}),
        ],
    )
    metric.measure(test_case)
    assert not metric.is_successful()
