from __future__ import annotations

import json

from openai import OpenAI

from src.models.schemas import (
    AppConfig,
    CopywritingResult,
    ImageGenerationResult,
    MarketingRequirement,
    PromptGenerationResult,
)
from src.providers.base import BaseProvider, ProviderError


class OpenAICompatibleProvider(BaseProvider):
    provider_name = "OpenAI-compatible"
    supports_prompt = True
    supports_copywriting = True
    supports_image = True

    def __init__(self, config: AppConfig) -> None:
        super().__init__(config)
        self._client: OpenAI | None = None

    @property
    def client(self) -> OpenAI:
        self.validate_config()
        if self._client is None:
            self._client = OpenAI(
                api_key=self.config.api_key.get_secret_value() if self.config.api_key else None,
                base_url=self.config.base_url or None,
            )
        return self._client

    def generate_prompt(self, requirement: MarketingRequirement) -> PromptGenerationResult:
        content = self._create_structured_chat_completion(
            system_prompt=(
                "你是汽车门店营销海报提示词专家。"
                "请根据用户需求为文生图模型生成专业中文提示词。"
                "输出必须是 JSON 对象，包含 system_prompt、user_prompt、optimized_prompt 三个字段。"
            ),
            user_prompt=self._build_requirement_prompt(requirement),
        )
        try:
            return PromptGenerationResult.model_validate(self._parse_json_content(content))
        except Exception as exc:
            raise ProviderError(f"提示词结果解析失败：{exc}") from exc

    def generate_copywriting(self, requirement: MarketingRequirement) -> CopywritingResult:
        content = self._create_structured_chat_completion(
            system_prompt=(
                "你是汽车门店营销文案专家。"
                "请根据用户需求生成完整营销文案。"
                "输出必须是 JSON 对象，包含 title、subtitle、selling_points、cta、social_post、group_post 字段。"
                "其中 selling_points 必须是字符串数组。"
            ),
            user_prompt=self._build_requirement_prompt(requirement),
        )
        try:
            return CopywritingResult.model_validate(self._parse_json_content(content))
        except Exception as exc:
            raise ProviderError(f"文案结果解析失败：{exc}") from exc

    def generate_image(self, prompt: str, size: str, image_count: int) -> ImageGenerationResult:
        if not self.config.image_model:
            raise ProviderError("当前 provider 缺少图片模型名称，请先在设置页配置。")
        try:
            response = self.client.images.generate(
                model=self.config.image_model,
                prompt=prompt,
                size=size,
                n=image_count,
            )
        except Exception as exc:
            raise ProviderError(f"当前接口未支持图片生成，可先只使用提示词。原始错误：{exc}") from exc

        image_urls: list[str] = []
        revised_prompt = ""
        for item in getattr(response, "data", []) or []:
            url = getattr(item, "url", None)
            if url:
                image_urls.append(url)
            if not revised_prompt:
                revised_prompt = getattr(item, "revised_prompt", "") or ""

        return ImageGenerationResult(
            provider=self.provider_name,
            model=self.config.image_model,
            prompt=prompt,
            image_urls=image_urls,
            revised_prompt=revised_prompt,
        )

    def _create_structured_chat_completion(self, system_prompt: str, user_prompt: str) -> str:
        try:
            response = self.client.chat.completions.create(
                model=self.config.text_model,
                temperature=self.config.temperature,
                max_tokens=self.config.max_tokens,
                response_format={"type": "json_object"},
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
            )
        except Exception as exc:
            raise ProviderError(f"文本生成调用失败：{exc}") from exc

        message = response.choices[0].message if response.choices else None
        content = message.content if message else ""
        if not content:
            raise ProviderError("模型返回为空，无法继续解析。")
        return content

    def _build_requirement_prompt(self, requirement: MarketingRequirement) -> str:
        return (
            f"车型：{requirement.car_model}\n"
            f"颜色：{requirement.car_color or '未指定'}\n"
            f"使用场景：{requirement.usage_scenario}\n"
            f"活动主题：{requirement.campaign_theme}\n"
            f"目标人群：{requirement.target_audience}\n"
            f"海报风格：{requirement.poster_style.value}\n"
            f"文案语气：{requirement.copy_tone.value}\n"
            f"输出尺寸：{requirement.output_size}\n"
            f"是否添加 logo：{'是' if requirement.add_logo else '否'}\n"
            f"补充要求：{requirement.additional_requirements or '无'}"
        )

    def _parse_json_content(self, content: str) -> dict:
        candidate = content.strip()
        if candidate.startswith("```"):
            candidate = candidate.strip("`")
            if candidate.startswith("json"):
                candidate = candidate[4:].strip()
        return json.loads(candidate)
