import streamlit as st

def apply_bubble_theme(mode: str):
  if mode == "Dark":
    bg = "#0B0E14"
    card = "#141923"
    inp = "#1E2534"
    txt = "#F8FAFC"
    sub = "#94A3B8"
    brd = "#2A3447"
    acc = "#10B981"
    acc_bg = "rgba(16, 185, 129, 0.16)"
    hov = "#222A3A"
    shd = "0 8px 24px rgba(0, 0, 0, 0.35)"
  else:
    bg = "#F1F5F9"
    card = "#FFFFFF"
    inp = "#F8FAFC"
    txt = "#0F172A"
    sub = "#475569"
    brd = "#CBD5E1"
    acc = "#059669"
    acc_bg = "rgba(5, 150, 105, 0.12)"
    hov = "#ECFDF5"
    shd = "0 6px 20px rgba(15, 23, 42, 0.05)"

  st.markdown(
      f"""<style>
      [data-testid="collapsedControl"], section[data-testid="stSidebar"], header[data-testid="stHeader"] {{
          display: none !important;
      }}
      .block-container {{
          padding-top: 1.4rem !important;
          padding-bottom: 2.5rem !important;
          max-width: 1280px !important;
      }}

      /* Global Surface & Text */
      .stApp {{
          background-color: {bg} !important;
          color: {txt} !important;
      }}
      .stApp p, .stApp label, .stApp h1, .stApp h2, .stApp h3, .stApp h4,
      div[data-testid="stMarkdownContainer"] p,
      div[data-testid="stWidgetLabel"] p {{
          color: {txt} !important;
      }}
      .stApp small, div[data-testid="stCaptionContainer"] p {{
          color: {sub} !important;
      }}

      /* Fix Inputs, Selectboxes, Dropdown Menus & Popovers */
      div[data-baseweb="input"],
      div[data-baseweb="input"] > div,
      div[data-baseweb="base-input"],
      div[data-baseweb="select"] > div,
      textarea,
      div[data-testid="stPopoverBody"],
      ul[data-baseweb="menu"] {{
          background-color: {inp} !important;
          color: {txt} !important;
          border-color: {brd} !important;
          border-radius: 14px !important;
      }}
      div[data-baseweb="select"] span,
      ul[data-baseweb="menu"] li,
      input,
      textarea {{
          color: {txt} !important;
          -webkit-text-fill-color: {txt} !important;
      }}

      /* Fix Info / Alert / Warning Boxes */
      div[data-testid="stAlert"] {{
          background-color: {inp} !important;
          color: {txt} !important;
          border: 1px solid {brd} !important;
          border-radius: 14px !important;
      }}

      /* Rounded Bubble Metric Cards & Fix White Delta Pills */
      div[data-testid="stMetric"] {{
          background: {card} !important;
          border: 1px solid {brd} !important;
          border-radius: 18px !important;
          padding: 16px 18px !important;
          box-shadow: {shd} !important;
      }}
      div[data-testid="stMetricLabel"] p {{
          color: {sub} !important;
          font-size: 0.76rem !important;
          font-weight: 700 !important;
          text-transform: uppercase;
          letter-spacing: 0.04em;
      }}
      div[data-testid="stMetricValue"] > div {{
          color: {txt} !important;
          font-size: 1.6rem !important;
          font-weight: 800 !important;
      }}
      div[data-testid="stMetricDelta"] {{
          background-color: {acc_bg} !important;
          padding: 3px 10px !important;
          border-radius: 999px !important;
          width: fit-content !important;
          margin-top: 6px !important;
      }}
      div[data-testid="stMetricDelta"] > div,
      div[data-testid="stMetricDelta"] svg {{
          color: {acc} !important;
          fill: {acc} !important;
          font-weight: 700 !important;
          font-size: 0.78rem !important;
      }}

      /* Rounded Bubble Bento Containers */
      div[data-testid="stVerticalBlockBorderWrapper"] {{
          background: {card} !important;
          border: 1px solid {brd} !important;
          border-radius: 18px !important;
          padding: 6px !important;
          box-shadow: {shd} !important;
      }}

      /* Pill-Shaped Rounded Buttons */
      .stButton > button,
      div[data-testid="stFormSubmitButton"] > button,
      div[data-testid="stPopover"] > button {{
          background: {card} !important;
          color: {txt} !important;
          border: 1px solid {brd} !important;
          border-radius: 999px !important;
          font-weight: 600 !important;
          font-size: 0.84rem !important;
          padding: 8px 14px !important;
      }}
      .stButton > button:hover,
      div[data-testid="stFormSubmitButton"] > button:hover,
      div[data-testid="stPopover"] > button:hover {{
          background: {hov} !important;
          border-color: {acc} !important;
      }}
      </style>""",
      unsafe_allow_html=True,
  )
