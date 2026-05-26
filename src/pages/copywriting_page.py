from __future__ import annotations

import streamlit as st

from src.core.session_state import get_app_config, get_asset_draft, get_marketing_requirement, set_asset_draft
from src.providers.base import ProviderError
from src.providers.registry import create_provider


def render_copywriting_page() -> None:
    st.subheader("步骤 4：生成文案")
    st.caption("根据当前需求生成标题、副标题、卖点文案、CTA、朋友圈文案和社群文案。")

    requirement = get_marketing_requirement()
    draft = get_asset_draft()

    if not requirement.car_model:
        st.warning("请先在“需求输入”页保存需求。")
        return

    if st.button("生成文案", use_container_width=True):
        try:
            provider = create_provider(get_app_config())
            with st.spinner("正在生成文案..."):
                copywriting_result = provider.generate_copywriting(requirement)
            draft.requirement = requirement
            draft.copywriting_result = copywriting_result
            draft.headline = copywriting_result.title
            draft.subheadline = copywriting_result.subtitle
            set_asset_draft(draft)
            st.success("文案生成完成。")
        except ProviderError as error:
            st.error(str(error))
        except Exception as error:
            st.error(f"文案生成失败：{error}")

    result = draft.copywriting_result
    st.text_input("标题", value=result.title, disabled=True)
    st.text_input("副标题", value=result.subtitle, disabled=True)
    st.text_area("CTA", value=result.cta, height=80, disabled=True)
    st.text_area("朋友圈文案", value=result.social_post, height=140, disabled=True)
    st.text_area("社群文案", value=result.group_post, height=140, disabled=True)

    st.markdown("### 卖点文案")
    if result.selling_points:
        for index, item in enumerate(result.selling_points, start=1):
            st.write(f"{index}. {item}")
    else:
        st.caption("暂无卖点文案。")
