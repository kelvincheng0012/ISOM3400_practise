"""Custom CSS styling for the ISOM 3400 Practical Exam Studio."""
import streamlit as st


def inject_styles() -> None:
    st.markdown(
        """
        <style>
        .studio-badge {
            display: inline-block;
            padding: 2px 10px;
            border-radius: 999px;
            font-size: 0.78rem;
            font-weight: 600;
            margin-right: 6px;
            margin-bottom: 4px;
        }
        .badge-topic { background: #1e3a8a; color: #dbeafe; }
        .badge-section { background: #0f766e; color: #ccfbf1; }
        .badge-source { background: #4c1d95; color: #ede9fe; }
        .badge-pts { background: #92400e; color: #fef3c7; }
        .badge-pass { background: #14532d; color: #dcfce7; }
        .badge-fail { background: #7f1d1d; color: #fee2e2; }
        .timer-box {
            padding: 10px 16px;
            border-radius: 10px;
            border: 1px solid rgba(59, 130, 246, 0.35);
            background: rgba(30, 58, 138, 0.14);
            font-weight: 600;
            font-size: 1.05rem;
            margin-bottom: 10px;
        }
        .timer-warn {
            border-color: rgba(239, 68, 68, 0.6);
            background: rgba(127, 29, 29, 0.22);
        }
        textarea {
            font-family: "Cascadia Code", "Fira Code", Consolas, monospace !important;
            font-size: 0.9rem !important;
            line-height: 1.45 !important;
        }
        div[data-testid="stTextInput"] input {
            font-family: "Cascadia Code", "Fira Code", Consolas, monospace !important;
        }
        @media (max-width: 768px) {
            .block-container {
                padding-left: 0.9rem !important;
                padding-right: 0.9rem !important;
                padding-top: 2.2rem !important;
            }
            textarea,
            div[data-testid="stTextInput"] input {
                font-size: 16px !important;
            }
            .stButton > button {
                width: 100%;
                min-height: 2.6rem;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
