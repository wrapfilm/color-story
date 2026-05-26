from __future__ import annotations

import streamlit as st

from src.core.config_store import load_app_config
from src.models.schemas import AppConfig, AssetDraft, MarketingRequirement


def initialize_session_state() -> None:
    if "app_config" not in st.session_state:
        st.session_state.app_config = load_app_config()

    if "marketing_requirement" not in st.session_state:
        st.session_state.marketing_requirement = MarketingRequirement()

    if "asset_draft" not in st.session_state:
        st.session_state.asset_draft = AssetDraft(requirement=st.session_state.marketing_requirement)


def get_app_config() -> AppConfig:
    return st.session_state.app_config


def set_app_config(config: AppConfig) -> None:
    st.session_state.app_config = config


def get_marketing_requirement() -> MarketingRequirement:
    return st.session_state.marketing_requirement


def set_marketing_requirement(requirement: MarketingRequirement) -> None:
    st.session_state.marketing_requirement = requirement


def get_asset_draft() -> AssetDraft:
    return st.session_state.asset_draft


def set_asset_draft(draft: AssetDraft) -> None:
    st.session_state.asset_draft = draft
