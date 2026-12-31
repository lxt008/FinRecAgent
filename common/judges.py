"""裁判模型工厂：当前提供离线 Mock 实现，后续在此切换为真实裁判模型。

合规提示（CR-05）：接入真实裁判模型时，裁判模型必须与被测推荐模型来自不同供应商。
"""

from typing import Any

from deepeval.models import DeepEvalBaseLLM
from pydantic import BaseModel


class OfflineMockJudge(DeepEvalBaseLLM):
    """离线确定性裁判模型：不发起任何网络请求，供 CI 离线门禁使用。"""

    def __init__(self, model: str = "offline-mock-judge") -> None:
        super().__init__(model)

    def load_model(self) -> "OfflineMockJudge":
        return self

    def generate(
        self,
        prompt: str | None = None,
        schema: type[BaseModel] | None = None,
        *args: Any,
        **kwargs: Any,
    ) -> Any:
        if schema is not None:
            return schema.model_validate(self._schema_payload(schema))
        return "offline-mock-response"

    async def a_generate(self, *args: Any, **kwargs: Any) -> Any:
        return self.generate(*args, **kwargs)

    def get_model_name(self, *args: Any, **kwargs: Any) -> str:
        return self.name

    @staticmethod
    def _schema_payload(schema: type[BaseModel]) -> dict[str, Any]:
        """按 schema 字段类型生成空壳数据，保证离线路径可构造实例。"""
        payload: dict[str, Any] = {}
        for name, field in schema.model_fields.items():
            annotation = field.annotation
            if annotation is str:
                payload[name] = ""
            elif annotation is bool:
                payload[name] = False
            elif annotation is int:
                payload[name] = 0
            elif annotation is float:
                payload[name] = 0.0
            elif getattr(annotation, "__origin__", None) is list:
                payload[name] = []
            elif isinstance(annotation, type) and issubclass(annotation, BaseModel):
                payload[name] = OfflineMockJudge._schema_payload(annotation)
            else:
                payload[name] = None
        return payload


def build_judge() -> DeepEvalBaseLLM:
    """构造 DeepEval 裁判模型；当前固定返回离线 Mock。"""
    return OfflineMockJudge()
