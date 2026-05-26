from __future__ import annotations

from urllib.parse import quote

from src.models.schemas import (
    AppConfig,
    CopywritingResult,
    ImageGenerationResult,
    MarketingRequirement,
    PromptGenerationResult,
)
from src.providers.base import BaseProvider


class MockProvider(BaseProvider):
    provider_name = "MockProvider"
    supports_prompt = True
    supports_copywriting = True
    supports_image = True

    def __init__(self, config: AppConfig) -> None:
        super().__init__(config)

    def generate_prompt(self, requirement: MarketingRequirement) -> PromptGenerationResult:
        scene = requirement.usage_scenario or "门店展厅"
        color = requirement.car_color or "品牌主色"
        optimized_prompt = (
            f"{requirement.car_model}，{color}车身，{scene}场景，"
            f"主题为{requirement.campaign_theme}，面向{requirement.target_audience}，"
            f"海报风格{requirement.poster_style.value}，画面高级、清晰、具有销售转化感，"
            f"保留主标题和副标题留白区域，输出比例 {requirement.output_size}。"
        )
        if requirement.additional_requirements:
            optimized_prompt = f"{optimized_prompt} 补充要求：{requirement.additional_requirements}。"

        return PromptGenerationResult(
            system_prompt="你是测试模式下的营销素材提示词生成器，返回稳定可预览的模拟结果。",
            user_prompt=self._requirement_summary(requirement),
            optimized_prompt=optimized_prompt,
        )

    def generate_copywriting(self, requirement: MarketingRequirement) -> CopywritingResult:
        title = f"{requirement.campaign_theme} | {requirement.car_model} 到店焕新体验"
        subtitle = f"{requirement.copy_tone.value}表达，聚焦{requirement.target_audience}的真实用车需求"
        selling_points = [
            f"{requirement.usage_scenario}场景更贴合，展示产品使用价值",
            f"{requirement.poster_style.value}视觉风格，适合门店海报与社媒同步分发",
            "测试模式下快速联调页面与导出流程，无需真实接口",
        ]
        cta = "立即到店咨询，领取专属试驾与限时礼遇"
        social_post = (
            f"{requirement.campaign_theme}开始了。\n"
            f"{requirement.car_model}以{requirement.poster_style.value}海报风格亮相，"
            f"围绕{requirement.usage_scenario}打造更有吸引力的门店传播内容。\n"
            f"欢迎{requirement.target_audience}到店体验。"
        )
        group_post = (
            f"各位好，门店已上线 {requirement.car_model} 测试版营销素材。"
            f"当前主题为“{requirement.campaign_theme}”，可用于门店海报、朋友圈和社群预演。"
        )
        return CopywritingResult(
            title=title,
            subtitle=subtitle,
            selling_points=selling_points,
            cta=cta,
            social_post=social_post,
            group_post=group_post,
        )

    def generate_image(self, prompt: str, size: str, image_count: int) -> ImageGenerationResult:
        encoded_prompt = quote(prompt[:80] or "营销海报")
        image_urls = [
            f"https://placehold.co/{size}/F5F1E8/1F2937?text={encoded_prompt}+{index}"
            for index in range(1, image_count + 1)
        ]
        return ImageGenerationResult(
            provider=self.provider_name,
            model="mock-image-model",
            prompt=prompt,
            image_urls=image_urls,
            revised_prompt="测试模式占位图，无真实模型生成。",
        )

    def _requirement_summary(self, requirement: MarketingRequirement) -> str:
        return (
            f"车型：{requirement.car_model}；颜色：{requirement.car_color or '未指定'}；"
            f"场景：{requirement.usage_scenario}；主题：{requirement.campaign_theme}；"
            f"人群：{requirement.target_audience}；风格：{requirement.poster_style.value}；"
            f"语气：{requirement.copy_tone.value}。"
        )