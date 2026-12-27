import streamlit as st

def apply_square_executive_theme(mode: str):
  if mode == "Dark":
    bg, card, txt, sub, brd, acc, hover_bg = (
        "#090A0F",
        "#11131C",
        "#F8FAFC",
        "#94A3B8",
        "#222738",
        "#10B981",
        "#181C2A",
    )
  else:
    bg, card, txt, sub, brd, acc, hover_bg = (
        "#F8FAFC",
        "#FFFFFF",
        "#0F172A",
        "#475569",
        "#CBD5E1",
        "#059669",
        "#F1F5F9",
    )

  st.markdown(
      f"""<style>
      .stApp {{ background-color: {bg} !important; color: {txt} !important; }}
      .stApp p, .stApp label, .stApp h1, .stApp h2, .stApp h3, .stApp h4 {{ color: {txt} !important; }}
      section[data-testid="stSidebar"] {{ background-color: {card} !important; border-right: 1px solid {brd} !important; }}

      div[data-testid="stMetric"] {{
          background: {card} !important;
          border: 1px solid {brd} !important;
          border-radius: 3px !important;
          padding: 16px 18px !important;
          box-shadow: 0 1px 2px rgba(0,0,0,0.04) !important;
      }}
      div[data-testid="stMetricLabel"] p {{
          color: {sub} !important;
          font-size: 0.78rem !important;
          font-weight: 700 !important;
          text-transform: uppercase;
          letter-spacing: 0.04em;
      }}
      div[data-testid="stMetricValue"] > div {{
          color: {txt} !important;
          font-size: 1.65rem !important;
          font-weight: 800 !important;
      }}
      div[data-testid="stMetricDelta"] > div {{
          color: {acc} !important;
          font-weight: 600 !important;
      }}

      div[data-testid="stVerticalBlockBorderWrapper"] {{
          background: {card} !important;
          border: 1px solid {brd} !important;
          border-radius: 3px !important;
      }}
      .sq-header {{
          background: {card};
          border: 1px solid {brd};
          border-left: 4px solid {acc};
          border-radius: 3px;
          padding: 14px 18px;
          margin-bottom: 18px;
      }}
      .sq-title {{ font-size: 1.35rem; font-weight: 800; color: {txt}; margin: 0; }}
      .sq-sub {{ font-size: 0.88rem; color: {sub}; margin-top: 3px; }}

      .stButton > button, div[data-testid="stFormSubmitButton"] > button {{
          background: {card} !important;
          color: {txt} !important;
          border: 1px solid {brd} !important;
          border-radius: 3px !important;
          font-weight: 600 !important;
          padding: 8px 14px !important;
      }}
      .stButton > button:hover, div[data-testid="stFormSubmitButton"] > button:hover {{
          background: {hover_bg} !important;
          border-color: {acc} !important;
      }}
      div[data-baseweb="input"] > div, div[data-baseweb="select"] > div, textarea {{
          border-radius: 3px !important;
      }}
      </style>""",
      unsafe_allow_html=True,
  )

def page_banner(title: str, subtitle: str, guided: bool = True):
  sub_html = f'<div class="sq-sub">{subtitle}</div>' if guided else ""
  st.markdown(
      f'<div class="sq-header"><div class="sq-title">{title}</div>{sub_html}</div>',
      unsafe_allow_html=True,
  )
