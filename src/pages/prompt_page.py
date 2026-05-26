from __future__ import annotations

import streamlit as st

from src.core.session_state import get_app_config, get_asset_draft, get_marketing_requirement, set_asset_draft
from src.providers.base import ProviderError
from src.providers.registry import create_provider


def render_prompt_page() -> None:
    st.subheader("步骤 2：生成提示词")
    st.caption("基于步骤 1 的需求生成适合文生图模型的提示词，并支持用户手动编辑优化。")

    requirement = get_marketing_requirement()
    draft = get_asset_draft()

    if not requirement.car_model:
        st.warning("请先在“需求输入”页保存需求。")
        return

    col1, col2 = st.columns([1, 1])
    with col1:
        if st.button("生成提示词", use_container_width=True):
            try:
                provider = create_provider(get_app_config())
                with st.spinner("正在生成提示词..."):
                    prompt_result = provider.generate_prompt(requirement)
                draft.requirement = requirement
                draft.prompt_result = prompt_result
                set_asset_draft(draft)
                st.success("提示词生成完成。")
            except ProviderError as error:
                st.error(str(error))
            except Exception as error:
                st.error(f"提示词生成失败：{error}")

    with col2:
        if st.button("同步当前需求到草稿", use_container_width=True):
            draft.requirement = requirement
            set_asset_draft(draft)
            st.success("已同步需求。")

    optimized_prompt = st.text_area(
        "可编辑优化提示词",
        value=draft.prompt_result.optimized_prompt,
        placeholder="生成后可在此基础上继续优化画面细节、构图、摄影角度和文字留白要求。",
        height=240,
    )

    if st.button("保存编辑后的提示词"):
        draft.prompt_result.optimized_prompt = optimized_prompt.strip()
        set_asset_draft(draft)
        st.success("提示词已保存。")

    if draft.prompt_result.system_prompt or draft.prompt_result.user_prompt:
        with st.expander("查看系统提示词与原始用户提示词", expanded=False):
            st.text_area("system_prompt", value=draft.prompt_result.system_prompt, height=120, disabled=True)
            st.text_area("user_prompt", value=draft.prompt_result.user_prompt, height=180, disabled=True)
