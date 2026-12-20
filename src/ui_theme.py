import streamlit as st


def inject_theme() -> None:
    """Inject crisp e-commerce analytics CSS distinct from other portfolio apps."""
    st.markdown(
        """
        <style>
        .block-container {
            padding-top: 1.8rem;
            padding-bottom: 2.5rem;
            max-width: 1180px;
        }
        .mrs-hero {
            background: linear-gradient(135deg, #1E2432 0%, #2B2440 55%, #FF3F6C 150%);
            color: #FFFFFF;
            padding: 1.9rem 2.2rem;
            border-radius: 18px;
            margin-bottom: 1.5rem;
            box-shadow: 0 12px 28px rgba(30, 36, 50, 0.14);
        }
        .mrs-pill {
            display: inline-block;
            background: rgba(255, 255, 255, 0.16);
            border: 1px solid rgba(255, 255, 255, 0.25);
            color: #FFE4EC;
            padding: 0.24rem 0.72rem;
            border-radius: 999px;
            font-size: 0.76rem;
            font-weight: 600;
            letter-spacing: 0.04em;
            text-transform: uppercase;
            margin-bottom: 0.7rem;
        }
        .mrs-hero h1 {
            margin: 0 0 0.45rem 0;
            font-size: 2.15rem;
            font-weight: 800;
            letter-spacing: -0.02em;
            color: #FFFFFF;
        }
        .mrs-hero p {
            margin: 0;
            color: #E7E9F2;
            font-size: 1rem;
            max-width: 720px;
            line-height: 1.5;
        }
        .mrs-card {
            background: #FFFFFF;
            border: 1px solid #E6E9F2;
            border-radius: 14px;
            padding: 1.25rem 1.35rem;
            box-shadow: 0 4px 14px rgba(30, 36, 50, 0.04);
            margin-bottom: 1rem;
        }
        .mrs-card h3 {
            margin: 0 0 0.55rem 0;
            font-size: 1.02rem;
            font-weight: 700;
            color: #1E2432;
        }
        .mrs-step {
            display: flex;
            gap: 0.7rem;
            align-items: flex-start;
            margin-bottom: 0.7rem;
            color: #454D61;
            font-size: 0.92rem;
            line-height: 1.45;
        }
        .mrs-step-num {
            flex-shrink: 0;
            width: 24px;
            height: 24px;
            border-radius: 50%;
            background: #FFF0F4;
            color: #FF3F6C;
            font-weight: 700;
            font-size: 0.8rem;
            display: inline-flex;
            align-items: center;
            justify-content: center;
        }
        .mrs-kpi {
            background: #FFFFFF;
            border: 1px solid #E6E9F2;
            border-radius: 14px;
            padding: 1rem 1.15rem;
            box-shadow: 0 3px 10px rgba(30, 36, 50, 0.04);
        }
        .mrs-kpi-label {
            font-size: 0.78rem;
            font-weight: 600;
            color: #6B7280;
            text-transform: uppercase;
            letter-spacing: 0.04em;
            margin-bottom: 0.25rem;
        }
        .mrs-kpi-value {
            font-size: 1.65rem;
            font-weight: 800;
            color: #1E2432;
            line-height: 1.15;
        }
        .mrs-review {
            background: #FFFFFF;
            border: 1px solid #E6E9F2;
            border-radius: 12px;
            padding: 0.95rem 1.05rem;
            margin-bottom: 0.75rem;
            font-size: 0.92rem;
            line-height: 1.5;
            color: #2D3548;
        }
        .mrs-review-pos {
            border-left: 4px solid #10B981;
        }
        .mrs-review-neg {
            border-left: 4px solid #FF3F6C;
        }
        .mrs-review-meta {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 0.45rem;
            font-size: 0.82rem;
            font-weight: 600;
            color: #4B5563;
        }
        .mrs-badge-pos {
            background: #ECFDF5;
            color: #047857;
            padding: 0.14rem 0.55rem;
            border-radius: 999px;
            font-size: 0.76rem;
            font-weight: 700;
        }
        .mrs-badge-neg {
            background: #FFF1F3;
            color: #BE123C;
            padding: 0.14rem 0.55rem;
            border-radius: 999px;
            font-size: 0.76rem;
            font-weight: 700;
        }
        .mrs-product-header {
            background: #FFFFFF;
            border: 1px solid #E6E9F2;
            border-left: 5px solid #FF3F6C;
            border-radius: 12px;
            padding: 0.95rem 1.2rem;
            margin: 1rem 0 0.8rem 0;
        }
        .mrs-product-header h3 {
            margin: 0;
            font-size: 1.12rem;
            color: #1E2432;
            font-weight: 700;
        }
        .mrs-product-tags {
            margin-top: 0.45rem;
            display: flex;
            flex-wrap: wrap;
            gap: 0.45rem;
        }
        .mrs-tag {
            background: #F3F4F8;
            color: #374151;
            padding: 0.18rem 0.65rem;
            border-radius: 999px;
            font-size: 0.8rem;
            font-weight: 600;
        }
        .stButton > button[kind="primary"],
        .stButton > button {
            border-radius: 10px;
            font-weight: 600;
        }
        div[data-testid="stSidebar"] {
            background: #FFFFFF;
            border-right: 1px solid #E6E9F2;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
