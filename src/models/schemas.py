from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, Field, SecretStr


class ProviderName(str, Enum):
    TONGYI = "通义"
    ZHIPU = "智谱"
    DEEPSEEK = "DeepSeek"
    KIMI = "Kimi"
    MINIMAX = "MiniMax"
    SILICONFLOW = "SiliconFlow"
    OPENAI_COMPATIBLE = "OpenAI-compatible"


class PosterStyle(str, Enum):
    MODERN = "现代简约"
    PREMIUM = "高端质感"
    TECHNOLOGY = "科技未来"
    FESTIVAL = "节日促销"
    LIFESTYLE = "生活方式"
    SOCIAL = "社媒爆款"


class ToneStyle(str, Enum):
    PROFESSIONAL = "专业可信"
    ENTHUSIASTIC = "热情促销"
    WARM = "亲和温暖"
    YOUNG = "年轻潮流"
    HIGH_END = "高端克制"


class LayoutPreset(str, Enum):
    AUTO = "自动布局"
    LEFT_TEXT_RIGHT_IMAGE = "左文右图"
    TOP_IMAGE_BOTTOM_TEXT = "上图下文"
    CENTERED = "居中海报"


class AppConfig(BaseModel):
    provider: ProviderName = ProviderName.OPENAI_COMPATIBLE
    test_mode: bool = False
    api_key: SecretStr | None = None
    base_url: str = ""
    text_model: str = ""
    image_model: str = ""
    temperature: float = Field(default=0.7, ge=0.0, le=2.0)
    max_tokens: int = Field(default=1200, ge=128, le=8192)
    image_size: str = "1024x1024"
    image_count: int = Field(default=1, ge=1, le=4)


class MarketingRequirement(BaseModel):
    car_model: str = ""
    car_color: str = ""
    usage_scenario: str = ""
    campaign_theme: str = ""
    target_audience: str = ""
    poster_style: PosterStyle = PosterStyle.MODERN
    copy_tone: ToneStyle = ToneStyle.PROFESSIONAL
    output_size: str = "1024x1024"
    add_logo: bool = False
    additional_requirements: str = ""


class PromptGenerationResult(BaseModel):
    system_prompt: str = ""
    user_prompt: str = ""
    optimized_prompt: str = ""


class CopywritingResult(BaseModel):
    title: str = ""
    subtitle: str = ""
    selling_points: list[str] = Field(default_factory=list)
    cta: str = ""
    social_post: str = ""
    group_post: str = ""


class ImageGenerationResult(BaseModel):
    provider: str = ""
    model: str = ""
    prompt: str = ""
    image_urls: list[str] = Field(default_factory=list)
    revised_prompt: str = ""


class AssetDraft(BaseModel):
    requirement: MarketingRequirement = Field(default_factory=MarketingRequirement)
    prompt_result: PromptGenerationResult = Field(default_factory=PromptGenerationResult)
    copywriting_result: CopywritingResult = Field(default_factory=CopywritingResult)
    image_result: ImageGenerationResult = Field(default_factory=ImageGenerationResult)
    layout: LayoutPreset = LayoutPreset.AUTO
    headline: str = ""
    subheadline: str = ""
    logo_url: str = ""
