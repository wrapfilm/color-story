from __future__ import annotations

import streamlit as st

from src.core.session_state import get_app_config, get_asset_draft, set_asset_draft
from src.providers.base import ProviderError
from src.providers.registry import create_provider


def render_image_page() -> None:
    st.subheader("步骤 3：生成图片")
    st.caption("使用已生成或手工编辑后的提示词请求图片模型出图。")

    config = get_app_config()
    draft = get_asset_draft()

    prompt = st.text_area(
        "出图提示词",
        value=draft.prompt_result.optimized_prompt,
        placeholder="请先在“提示词生成”页生成或编辑提示词。",
        height=240,
    )

    col1, col2 = st.columns(2)
    with col1:
        size = st.selectbox(
            "出图尺寸",
            options=["1024x1024", "1280x720", "720x1280", "800x800"],
            index=_safe_index(["1024x1024", "1280x720", "720x1280", "800x800"], config.image_size),
        )
    with col2:
        image_count = st.number_input("出图数量", min_value=1, max_value=4, value=int(config.image_count), step=1)

    if st.button("生成图片", use_container_width=True):
        if not prompt.strip():
            st.error("请先输入或生成提示词。")
            return
        try:
            provider = create_provider(config)
            with st.spinner("正在生成图片..."):
                image_result = provider.generate_image(prompt.strip(), size=size, image_count=int(image_count))
            draft.prompt_result.optimized_prompt = prompt.strip()
            draft.image_result = image_result
            set_asset_draft(draft)
            st.success("图片生成完成。")
        except ProviderError as error:
            st.error(str(error))
        except Exception as error:
            st.error(f"图片生成失败：{error}")

    if draft.image_result.image_urls:
        st.markdown("### 出图结果")
        for image_url in draft.image_result.image_urls:
            st.image(image_url, use_container_width=True)
            st.code(image_url)
    else:
        st.caption("当前暂无图片结果。")

    if draft.image_result.prompt or draft.image_result.revised_prompt:
        with st.expander("查看图片生成详情", expanded=False):
            st.json(draft.image_result.model_dump(mode="json"), expanded=False)


def _safe_index(options: list[str], current_value: str) -> int:
    try:
        return options.index(current_value)
    except ValueError:
        return 0