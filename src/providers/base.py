from __future__ import annotations

from abc import ABC, abstractmethod

from src.models.schemas import (
    AppConfig,
    CopywritingResult,
    ImageGenerationResult,
    MarketingRequirement,
    PromptGenerationResult,
)


class ProviderError(RuntimeError):
    pass


class BaseProvider(ABC):
    provider_name: str = "base"
    supports_prompt: bool = True
    supports_copywriting: bool = True
    supports_image: bool = False

    def __init__(self, config: AppConfig) -> None:
        self.config = config

    def validate_config(self) -> None:
        if self.config.test_mode:
            return
        if not self.config.api_key:
            raise ProviderError("当前 provider 缺少 API Key，请先在设置页配置。")
        if not self.config.text_model and (self.supports_prompt or self.supports_copywriting):
            raise ProviderError("当前 provider 缺少文本模型名称，请先在设置页配置。")

    @abstractmethod
    def generate_prompt(self, requirement: MarketingRequirement) -> PromptGenerationResult:
        raise NotImplementedError

    @abstractmethod
    def generate_copywriting(self, requirement: MarketingRequirement) -> CopywritingResult:
        raise NotImplementedError

    @abstractmethod
    def generate_image(self, prompt: str, size: str, image_count: int) -> ImageGenerationResult:
        raise NotImplementedError
