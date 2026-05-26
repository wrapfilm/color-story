from __future__ import annotations

from dataclasses import dataclass

from src.models.schemas import AppConfig, ProviderName
from src.providers.base import BaseProvider, ProviderError
from src.providers.mock_provider import MockProvider
from src.providers.openai_compatible import OpenAICompatibleProvider


@dataclass(frozen=True)
class ProviderOption:
    key: ProviderName
    display_name: str
    supports_prompt: bool
    supports_copywriting: bool
    supports_image: bool


PROVIDER_OPTIONS: tuple[ProviderOption, ...] = (
    ProviderOption(ProviderName.TONGYI, ProviderName.TONGYI.value, True, True, True),
    ProviderOption(ProviderName.ZHIPU, ProviderName.ZHIPU.value, True, True, True),
    ProviderOption(ProviderName.DEEPSEEK, ProviderName.DEEPSEEK.value, True, True, False),
    ProviderOption(ProviderName.KIMI, ProviderName.KIMI.value, True, True, False),
    ProviderOption(ProviderName.MINIMAX, ProviderName.MINIMAX.value, True, True, True),
    ProviderOption(ProviderName.SILICONFLOW, ProviderName.SILICONFLOW.value, True, True, True),
    ProviderOption(ProviderName.OPENAI_COMPATIBLE, ProviderName.OPENAI_COMPATIBLE.value, True, True, True),
)


def get_provider_options() -> tuple[ProviderOption, ...]:
    return PROVIDER_OPTIONS


def create_provider(config: AppConfig) -> BaseProvider:
    if config.test_mode:
        return MockProvider(config)

    if config.provider == ProviderName.OPENAI_COMPATIBLE:
        return OpenAICompatibleProvider(config)

    raise ProviderError(f"provider {config.provider.value} 已预留结构，但尚未实现具体适配器。")
