import streamlit as st

def apply_bubble_theme(mode: str):
  if mode == "Dark":
    bg, card, inp, txt, sub, brd, acc, hov = (
        "#0B0E14",
        "#141923",
        "#1B2230",
        "#F8FAFC",
        "#94A3B8",
        "#263042",
        "#10B981",
        "#1E2636",
    )
    shd = "0 8px 24px rgba(0, 0, 0, 0.35)"
  else:
    bg, card, inp, txt, sub, brd, acc, hov = (
        "#F1F5F9",
        "#FFFFFF",
        "#F8FAFC",
        "#0F172A",
        "#475569",
        "#E2E8F0",
        "#059669",
        "#ECFDF5",
    )
    shd = "0 6px 20px rgba(15, 23, 42, 0.05)"

  st.markdown(
      f"""<style>
      [data-testid="collapsedControl"], section[data-testid="stSidebar"], header[data-testid="stHeader"] {{ display: none !important; }}
      .block-container {{ padding-top: 1.5rem !important; padding-bottom: 2.5rem !important; max-width: 1320px !important; }}
      .stApp {{ background-color: {bg} !important; color: {txt} !important; }}
      .stApp p, .stApp label, .stApp h1, .stApp h2, .stApp h3, .stApp h4,
      div[data-testid="stMarkdownContainer"] p, div[data-testid="stWidgetLabel"] p {{ color: {txt} !important; }}
      .stApp small, div[data-testid="stCaptionContainer"] p {{ color: {sub} !important; }}

      div[data-baseweb="input"] > div, div[data-baseweb="select"] > div, textarea, div[data-testid="stPopoverBody"] {{
          background-color: {inp} !important; color: {txt} !important; border: 1px solid {brd} !important; border-radius: 14px !important;
      }}
      input, textarea {{ color: {txt} !important; -webkit-text-fill-color: {txt} !important; }}

      div[data-testid="stMetric"] {{
          background: {card} !important; border: 1px solid {brd} !important; border-radius: 18px !important; padding: 18px 20px !important; box-shadow: {shd} !important;
      }}
      div[data-testid="stMetricLabel"] p {{ color: {sub} !important; font-size: 0.78rem !important; font-weight: 700 !important; text-transform: uppercase; letter-spacing: 0.04em; }}
      div[data-testid="stMetricValue"] > div {{ color: {txt} !important; font-size: 1.65rem !important; font-weight: 800 !important; }}
      div[data-testid="stMetricDelta"] > div {{ color: {acc} !important; font-weight: 600 !important; }}

      div[data-testid="stVerticalBlockBorderWrapper"] {{
          background: {card} !important; border: 1px solid {brd} !important; border-radius: 18px !important; padding: 6px !important; box-shadow: {shd} !important;
      }}

      .stButton > button, div[data-testid="stFormSubmitButton"] > button, div[data-testid="stPopover"] > button {{
          background: {card} !important; color: {txt} !important; border: 1px solid {brd} !important; border-radius: 999px !important; font-weight: 600 !important; font-size: 0.85rem !important; padding: 8px 16px !important;
      }}
      .stButton > button:hover, div[data-testid="stFormSubmitButton"] > button:hover, div[data-testid="stPopover"] > button:hover {{
          background: {hov} !important; border-color: {acc} !important;
      }}
      </style>""",
      unsafe_allow_html=True,
  )
