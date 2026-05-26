from __future__ import annotations

import streamlit as st

from src.pages.copywriting_page import render_copywriting_page
from src.pages.image_page import render_image_page
from src.pages.prompt_page import render_prompt_page
from src.core.session_state import initialize_session_state
from src.pages.requirement_page import render_requirement_page
from src.pages.settings_page import render_settings_page


st.set_page_config(
    page_title="门店营销素材生成助手",
    page_icon="🖼️",
    layout="wide",
    initial_sidebar_state="expanded",
)


def main() -> None:
    initialize_session_state()

    st.title("门店营销素材生成助手")
    st.caption("按 6 步 SOP 逐步完成素材需求收集、模型配置与结果生成")

    page = st.sidebar.radio(
        "导航",
        options=["需求输入", "提示词生成", "图片生成", "文案生成", "设置"],
        index=0,
    )

    with st.sidebar:
        st.markdown("---")
        st.write("SOP 流程")
        st.caption("1. 确定需求")
        st.caption("2. 生成提示词")
        st.caption("3. 生成图片")
        st.caption("4. 生成文案")
        st.caption("5. 后期优化")
        st.caption("6. 落地使用")

    if page == "需求输入":
        render_requirement_page()
        return

    if page == "提示词生成":
        render_prompt_page()
        return

    if page == "图片生成":
        render_image_page()
        return

    if page == "文案生成":
        render_copywriting_page()
        return

    render_settings_page()


if __name__ == "__main__":
    main()
