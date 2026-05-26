from __future__ import annotations

import streamlit as st
from pydantic import ValidationError

from src.core.config_store import save_app_config
from src.core.session_state import get_app_config, set_app_config
from src.models.schemas import AppConfig, ProviderName
from src.providers.registry import get_provider_options


def render_settings_page() -> None:
    st.subheader("设置")
    st.caption("配置模型提供商、鉴权信息与默认生成参数")

    config = get_app_config()
    provider_options = get_provider_options()
    provider_names = [item.display_name for item in provider_options]

    provider_index = provider_names.index(config.provider.value)

    with st.form("settings_form"):
        selected_provider = st.selectbox(
            "模型提供商",
            options=provider_names,
            index=provider_index,
            help="优先支持国产模型和 OpenAI 兼容接口。",
        )
        test_mode = st.checkbox(
            "启用测试模式（无需 API Key）",
            value=config.test_mode,
            help="开启后将返回模拟的提示词、文案和图片链接，便于联调页面流程。",
        )

        col1, col2 = st.columns(2)
        with col1:
            api_key = st.text_input(
                "API Key",
                value=config.api_key.get_secret_value() if config.api_key else "",
                type="password",
                help="请手动输入，不会写死在代码中。",
            )
            text_model = st.text_input("文本模型", value=config.text_model)
            temperature = st.slider("temperature", 0.0, 2.0, float(config.temperature), 0.1)
            image_size = st.selectbox(
                "默认图片尺寸",
                options=["1024x1024", "1280x720", "720x1280", "800x800"],
                index=_safe_index(["1024x1024", "1280x720", "720x1280", "800x800"], config.image_size),
            )

        with col2:
            base_url = st.text_input("Base URL", value=config.base_url)
            image_model = st.text_input("图片模型", value=config.image_model)
            max_tokens = st.number_input("max_tokens", min_value=128, max_value=8192, value=int(config.max_tokens), step=128)
            image_count = st.number_input("默认出图数量", min_value=1, max_value=4, value=int(config.image_count), step=1)

        submitted = st.form_submit_button("保存设置", use_container_width=True)

    if not submitted:
        _render_provider_capability_hint(selected_provider)
        return

    try:
        next_config = AppConfig(
            provider=ProviderName(selected_provider),
            test_mode=test_mode,
            api_key=api_key or None,
            base_url=base_url.strip(),
            text_model=text_model.strip(),
            image_model=image_model.strip(),
            temperature=temperature,
            max_tokens=int(max_tokens),
            image_size=image_size,
            image_count=int(image_count),
        )
        set_app_config(next_config)
        save_app_config(next_config)
        st.success("设置已保存到本地。")
    except ValidationError as error:
        st.error("设置校验失败，请检查输入项。")
        st.code(str(error))
        return

    _render_provider_capability_hint(selected_provider)


def _render_provider_capability_hint(selected_provider: str) -> None:
    config = get_app_config()
    provider_meta = next((item for item in get_provider_options() if item.display_name == selected_provider), None)
    if not provider_meta:
        return

    st.info(
        f"当前 provider：{provider_meta.display_name} | 支持提示词：{'是' if provider_meta.supports_prompt else '否'} | "
        f"支持文案：{'是' if provider_meta.supports_copywriting else '否'} | 支持图片：{'是' if provider_meta.supports_image else '否'}"
    )
    if config.test_mode:
        st.warning("当前已开启测试模式，所有生成结果都将使用本地模拟数据，不会请求真实模型接口。")


def _safe_index(options: list[str], current_value: str) -> int:
    try:
        return options.index(current_value)
    except ValueError:
        return 0
