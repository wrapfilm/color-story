from __future__ import annotations

import streamlit as st
from pydantic import ValidationError

from src.core.session_state import (
    get_asset_draft,
    get_marketing_requirement,
    set_asset_draft,
    set_marketing_requirement,
)
from src.models.schemas import MarketingRequirement, PosterStyle, ToneStyle


def render_requirement_page() -> None:
    st.subheader("步骤 1：确定需求")
    st.caption("填写海报生成所需的业务信息，后续步骤会基于这里的数据生成提示词、图片和文案。")

    requirement = get_marketing_requirement()

    with st.form("requirement_form"):
        col1, col2 = st.columns(2)
        with col1:
            car_model = st.text_input("车型", value=requirement.car_model, placeholder="例如：比亚迪海豹 DM-i")
            car_color = st.text_input("颜色", value=requirement.car_color, placeholder="例如：冰川蓝")
            usage_scenario = st.text_input("使用场景", value=requirement.usage_scenario, placeholder="例如：城市通勤、周末露营")
            campaign_theme = st.text_input("活动主题", value=requirement.campaign_theme, placeholder="例如：五一购车节")
            target_audience = st.text_input("目标人群", value=requirement.target_audience, placeholder="例如：年轻家庭、新中产")

        with col2:
            poster_style = st.selectbox(
                "海报风格",
                options=[item.value for item in PosterStyle],
                index=[item.value for item in PosterStyle].index(requirement.poster_style.value),
            )
            copy_tone = st.selectbox(
                "文案语气",
                options=[item.value for item in ToneStyle],
                index=[item.value for item in ToneStyle].index(requirement.copy_tone.value),
            )
            output_size = st.selectbox(
                "输出尺寸",
                options=["1024x1024", "1280x720", "720x1280", "1080x1920"],
                index=_safe_index(["1024x1024", "1280x720", "720x1280", "1080x1920"], requirement.output_size),
            )
            add_logo = st.checkbox("是否添加 logo", value=requirement.add_logo)

        additional_requirements = st.text_area(
            "补充要求",
            value=requirement.additional_requirements,
            placeholder="例如：画面突出车辆侧前方角度，保留标题留白区域，适合线下门店易拉宝使用",
            height=140,
        )

        submitted = st.form_submit_button("保存需求", use_container_width=True)

    if not submitted:
        _render_requirement_preview(requirement)
        return

    try:
        next_requirement = MarketingRequirement(
            car_model=car_model.strip(),
            car_color=car_color.strip(),
            usage_scenario=usage_scenario.strip(),
            campaign_theme=campaign_theme.strip(),
            target_audience=target_audience.strip(),
            poster_style=PosterStyle(poster_style),
            copy_tone=ToneStyle(copy_tone),
            output_size=output_size,
            add_logo=add_logo,
            additional_requirements=additional_requirements.strip(),
        )
    except ValidationError as error:
        st.error("需求信息校验失败，请检查表单输入。")
        st.code(str(error))
        return

    errors = _validate_requirement(next_requirement)
    if errors:
        for error in errors:
            st.error(error)
        return

    set_marketing_requirement(next_requirement)
    draft = get_asset_draft()
    draft.requirement = next_requirement
    set_asset_draft(draft)
    st.success("需求已保存。可以继续进入后续步骤。")
    _render_requirement_preview(next_requirement)


def _validate_requirement(requirement: MarketingRequirement) -> list[str]:
    errors: list[str] = []

    if not requirement.car_model:
        errors.append("请填写车型。")
    if not requirement.usage_scenario:
        errors.append("请填写使用场景。")
    if not requirement.campaign_theme:
        errors.append("请填写活动主题。")
    if not requirement.target_audience:
        errors.append("请填写目标人群。")

    return errors


def _render_requirement_preview(requirement: MarketingRequirement) -> None:
    st.markdown("### 当前需求预览")
    st.json(requirement.model_dump(mode="json"), expanded=False)


def _safe_index(options: list[str], current_value: str) -> int:
    try:
        return options.index(current_value)
    except ValueError:
        return 0
