import streamlit as st

def apply_theme(mode: str):
  if mode == "Light":
    bg = "#F4F7FB"
    card = "#FFFFFF"
    inp = "#F8FAFC"
    txt = "#0F172A"
    sub = "#475569"
    brd = "#CBD5E1"
    acc = "#2563EB"
    acc_soft = "#EFF6FF"
    hov = "#E2E8F0"
    scheme = "light"
    shadow = "0 2px 8px rgba(15, 23, 42, 0.05)"
  else:
    bg = "#0A0F1E"
    card = "#111827"
    inp = "#1E293B"
    txt = "#F8FAFC"
    sub = "#94A3B8"
    brd = "#1E293B"
    acc = "#3B82F6"
    acc_soft = "rgba(59, 130, 246, 0.16)"
    hov = "#1E293B"
    scheme = "dark"
    shadow = "0 4px 14px rgba(0, 0, 0, 0.30)"

  st.markdown(
      f"""<style>
      :root {{
          color-scheme: {scheme};
          --background-color: {bg};
          --secondary-background-color: {card};
          --text-color: {txt};
          --primary-color: {acc};
      }}

      /* Keep top header bar visible so mobile/tablet sidebar toggle remains accessible */
      header[data-testid="stHeader"] {{
          background-color: transparent !important;
      }}
      .block-container {{
          padding-top: 2.2rem !important;
          padding-bottom: 2.5rem !important;
          max-width: 1280px !important;
      }}

      /* Global Canvas & Typography */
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

      /* Collapsible Sidebar & Active Section Highlighting */
      section[data-testid="stSidebar"] {{
          background-color: {card} !important;
          border-right: 1px solid {brd} !important;
      }}
      section[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] > label {{
          background-color: transparent !important;
          border-radius: 10px !important;
          padding: 8px 12px !important;
          margin-bottom: 3px !important;
          border: 1px solid transparent !important;
          transition: all 0.15s ease;
      }}
      section[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] > label:hover {{
          background-color: {hov} !important;
      }}
      section[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] > label[data-checked="true"],
      section[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] > label:has(input:checked) {{
          background-color: {acc_soft} !important;
          border: 1px solid {acc} !important;
      }}
      section[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] > label:has(input:checked) p {{
          color: {acc} !important;
          font-weight: 700 !important;
      }}

      /* Inputs, Selectboxes, Textareas, Popovers & Dropdown Menus */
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
          border-radius: 10px !important;
      }}
      input, textarea, [data-baseweb="select"] span {{
          background-color: transparent !important;
          color: {txt} !important;
          -webkit-text-fill-color: {txt} !important;
      }}

      /* Alerts & Info Banners */
      [data-testid="stAlert"], [data-testid="stAlert"] > div {{
          background-color: {inp} !important;
          color: {txt} !important;
          border: 1px solid {brd} !important;
          border-radius: 10px !important;
      }}

      /* Unified Page Header Banner */
      .cos-banner {{
          background: {card};
          border: 1px solid {brd};
          border-left: 4px solid {acc};
          border-radius: 12px;
          padding: 16px 20px;
          margin-bottom: 18px;
          box-shadow: {shadow};
      }}
      .cos-banner-title {{
          font-size: 1.35rem;
          font-weight: 800;
          color: {txt};
          margin: 0;
          letter-spacing: -0.01em;
      }}
      .cos-banner-sub {{
          font-size: 0.88rem;
          color: {sub};
          margin-top: 4px;
      }}

      /* KPI Metric Cards & Delta Pills */
      [data-testid="stMetric"] {{
          background: {card} !important;
          border: 1px solid {brd} !important;
          border-radius: 12px !important;
          padding: 16px 18px !important;
          box-shadow: {shadow} !important;
      }}
      [data-testid="stMetricLabel"] p {{
          color: {sub} !important;
          font-size: 0.76rem !important;
          font-weight: 700 !important;
          text-transform: uppercase;
          letter-spacing: 0.04em;
      }}
      [data-testid="stMetricValue"] > div {{
          color: {txt} !important;
          font-size: 1.6rem !important;
          font-weight: 800 !important;
      }}
      [data-testid="stMetricDelta"], [data-testid="stMetricDelta"] > div {{
          background-color: {acc_soft} !important;
          color: {acc} !important;
          border-radius: 999px !important;
          padding: 2px 10px !important;
          width: fit-content !important;
          margin-top: 6px !important;
      }}
      [data-testid="stMetricDelta"] svg {{
          fill: {acc} !important;
      }}

      /* Bento Containers */
      [data-testid="stVerticalBlockBorderWrapper"] {{
          background: {card} !important;
          border: 1px solid {brd} !important;
          border-radius: 12px !important;
          padding: 8px !important;
          box-shadow: {shadow} !important;
      }}

      /* Buttons & Popover Triggers */
      .stButton > button, [data-testid="stFormSubmitButton"] > button, [data-testid="stPopover"] > button {{
          background: {card} !important;
          color: {txt} !important;
          border: 1px solid {brd} !important;
          border-radius: 10px !important;
          font-weight: 600 !important;
          font-size: 0.85rem !important;
          padding: 8px 14px !important;
          transition: all 0.15s ease !important;
      }}
      .stButton > button:hover, [data-testid="stFormSubmitButton"] > button:hover, [data-testid="stPopover"] > button:hover {{
          background: {acc_soft} !important;
          border-color: {acc} !important;
          color: {acc} !important;
      }}
      </style>""",
      unsafe_allow_html=True,
  )

def page_header(title: str, subtitle: str, guided: bool = True):
  sub_html = f'<div class="cos-banner-sub">{subtitle}</div>' if guided else ""
  st.markdown(
      f'<div class="cos-banner"><div class="cos-banner-title">{title}</div>{sub_html}</div>',
      unsafe_allow_html=True,
  )
