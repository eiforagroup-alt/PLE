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
    acc_bg = "#132A24"
    hov = "#222A3A"
    scheme = "dark"
  else:
    bg = "#F1F5F9"
    card = "#FFFFFF"
    inp = "#FFFFFF"
    txt = "#0F172A"
    sub = "#475569"
    brd = "#CBD5E1"
    acc = "#059669"
    acc_bg = "#ECFDF5"
    hov = "#E2E8F0"
    scheme = "light"

  st.markdown(
      f"""<style>
      :root {{
          color-scheme: {scheme};
          --background-color: {bg};
          --secondary-background-color: {card};
          --text-color: {txt};
          --primary-color: {acc};
      }}

      [data-testid="collapsedControl"], section[data-testid="stSidebar"], header[data-testid="stHeader"] {{
          display: none !important;
      }}
      .block-container {{
          padding-top: 2.6rem !important;
          padding-bottom: 2.5rem !important;
          max-width: 1220px !important;
      }}

      .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {{
          background-color: {bg} !important;
          color: {txt} !important;
      }}
      .stApp p, .stApp label, .stApp h1, .stApp h2, .stApp h3, .stApp h4,
      [data-testid="stMarkdownContainer"] p, [data-testid="stWidgetLabel"] p {{
          color: {txt} !important;
      }}
      .stApp small, [data-testid="stCaptionContainer"] p {{
          color: {sub} !important;
      }}

      /* Force Every Layer of Inputs, Selectboxes, Popovers & Dropdowns to Match Theme */
      [data-testid="stTextInput"] div,
      [data-testid="stNumberInput"] div,
      [data-testid="stSelectbox"] div,
      [data-testid="stTextArea"] div,
      [data-baseweb="input"],
      [data-baseweb="input"] > div,
      [data-baseweb="base-input"],
      [data-baseweb="select"] > div,
      [data-testid="stPopoverBody"],
      [data-testid="stPopoverBody"] > div,
      ul[data-baseweb="menu"],
      ul[data-baseweb="menu"] li {{
          background-color: {inp} !important;
          color: {txt} !important;
          border-color: {brd} !important;
      }}
      [data-baseweb="input"] > div, [data-baseweb="select"] > div, textarea {{
          border: 1px solid {brd} !important;
          border-radius: 14px !important;
      }}
      input, textarea, [data-baseweb="select"] span {{
          background-color: transparent !important;
          color: {txt} !important;
          -webkit-text-fill-color: {txt} !important;
      }}

      /* Alert / Info / Warning Boxes */
      [data-testid="stAlert"], [data-testid="stAlert"] > div {{
          background-color: {card} !important;
          color: {txt} !important;
          border: 1px solid {brd} !important;
          border-radius: 14px !important;
      }}

      /* Rounded Bubble Metric Cards & Metric Delta Pills */
      [data-testid="stMetric"] {{
          background: {card} !important;
          border: 1px solid {brd} !important;
          border-radius: 18px !important;
          padding: 14px 16px !important;
      }}
      [data-testid="stMetricLabel"] p {{
          color: {sub} !important;
          font-size: 0.74rem !important;
          font-weight: 700 !important;
          text-transform: uppercase;
      }}
      [data-testid="stMetricValue"] > div {{
          color: {txt} !important;
          font-size: 1.55rem !important;
          font-weight: 800 !important;
      }}
      [data-testid="stMetricDelta"], [data-testid="stMetricDelta"] > div {{
          background-color: {acc_bg} !important;
          color: {acc} !important;
          border-radius: 999px !important;
          padding: 2px 8px !important;
          width: fit-content !important;
      }}
      [data-testid="stMetricDelta"] svg {{
          fill: {acc} !important;
      }}

      /* Rounded Bubble Bento Cards */
      [data-testid="stVerticalBlockBorderWrapper"] {{
          background: {card} !important;
          border: 1px solid {brd} !important;
          border-radius: 18px !important;
          padding: 6px !important;
      }}

      /* Pill Buttons */
      .stButton > button, [data-testid="stFormSubmitButton"] > button, [data-testid="stPopover"] > button {{
          background: {card} !important;
          color: {txt} !important;
          border: 1px solid {brd} !important;
          border-radius: 999px !important;
          font-weight: 600 !important;
          font-size: 0.83rem !important;
          padding: 7px 14px !important;
      }}
      .stButton > button:hover, [data-testid="stFormSubmitButton"] > button:hover, [data-testid="stPopover"] > button:hover {{
          background: {hov} !important;
          border-color: {acc} !important;
      }}
      </style>""",
      unsafe_allow_html=True,
  )
