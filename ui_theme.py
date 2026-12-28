import streamlit as st


def apply_theme(mode: str):
  if mode == "Light":
    bg, card, inp, txt, sub, brd, acc, soft, hov, sch = (
        "#F4F7FB",
        "#FFFFFF",
        "#F8FAFC",
        "#0F172A",
        "#475569",
        "#CBD5E1",
        "#2563EB",
        "#EFF6FF",
        "#E2E8F0",
        "light",
    )
    shd = "0 2px 8px rgba(15, 23, 42, 0.05)"
  else:
    bg, card, inp, txt, sub, brd, acc, soft, hov, sch = (
        "#0A0F1E",
        "#111827",
        "#1E293B",
        "#F8FAFC",
        "#94A3B8",
        "#1E293B",
        "#3B82F6",
        "rgba(59, 130, 246, 0.14)",
        "#1E293B",
        "dark",
    )
    shd = "0 4px 14px rgba(0, 0, 0, 0.30)"

  st.markdown(
      f"""<style>
      :root {{
          color-scheme: {sch};
          --background-color: {bg};
          --secondary-background-color: {card};
          --text-color: {txt};
          --primary-color: {acc};
      }}
      *:focus, *:focus-visible {{ outline: none !important; box-shadow: none !important; }}
      header[data-testid="stHeader"] {{ background-color: transparent !important; }}
      .block-container {{ padding-top: 3.4rem !important; padding-bottom: 2.5rem !important; max-width: 1280px !important; }}

      .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {{ background-color: {bg} !important; color: {txt} !important; }}
      .stApp p, .stApp label, .stApp h1, .stApp h2, .stApp h3, .stApp h4,
      [data-testid="stMarkdownContainer"] p, [data-testid="stWidgetLabel"] p {{
          color: {txt} !important;
          background-color: transparent !important;
      }}
      .stApp small, [data-testid="stCaptionContainer"] p {{ color: {sub} !important; background-color: transparent !important; }}

      /* Sidebar */
      section[data-testid="stSidebar"] {{
          background-color: {card} !important;
          border-right: 1px solid {brd} !important;
          user-select: none !important;
          -webkit-user-select: none !important;
      }}
      section[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] > label {{
          background-color: transparent !important;
          border-radius: 10px !important;
          padding: 8px 12px !important;
          margin-bottom: 3px !important;
          border: 1px solid transparent !important;
      }}
      section[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] > label:hover {{ background-color: {hov} !important; }}
      section[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] > label:has(input:checked) {{
          background-color: {soft} !important;
          border-left: 3px solid {acc} !important;
          border-color: {acc} !important;
      }}
      section[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] > label:has(input:checked) p {{
          color: {acc} !important;
          font-weight: 700 !important;
      }}

      /* Target ONLY the actual input boxes & dropdown menus, never labels */
      [data-baseweb="input"], [data-baseweb="input"] > div,
      [data-baseweb="base-input"], [data-baseweb="select"] > div,
      [data-testid="stPopoverBody"], [data-testid="stPopoverBody"] > div,
      ul[data-baseweb="menu"], ul[data-baseweb="menu"] li {{
          background-color: {inp} !important;
          color: {txt} !important;
          border-color: {brd} !important;
      }}
      [data-baseweb="input"] > div, [data-baseweb="select"] > div, textarea {{
          background-color: {inp} !important;
          border: 1px solid {brd} !important;
          border-radius: 10px !important;
      }}
      input, textarea, [data-baseweb="select"] span {{
          background-color: transparent !important;
          color: {txt} !important;
          -webkit-text-fill-color: {txt} !important;
      }}

      /* Alerts, Headers, Metric Cards & Buttons */
      [data-testid="stAlert"], [data-testid="stAlert"] > div {{ background-color: {inp} !important; color: {txt} !important; border: 1px solid {brd} !important; border-radius: 10px !important; }}
      .cos-banner {{ background: {card}; border: 1px solid {brd}; border-left: 4px solid {acc}; border-radius: 12px; padding: 16px 20px; margin-bottom: 18px; box-shadow: {shd}; user-select: none; }}
      .cos-banner-title {{ font-size: 1.35rem; font-weight: 800; color: {txt}; margin: 0; }}
      .cos-banner-sub {{ font-size: 0.88rem; color: {sub}; margin-top: 4px; }}

      [data-testid="stMetric"] {{ background: {card} !important; border: 1px solid {brd} !important; border-radius: 12px !important; padding: 16px 18px !important; box-shadow: {shd} !important; user-select: none !important; }}
      [data-testid="stMetricLabel"] p {{ color: {sub} !important; font-size: 0.76rem !important; font-weight: 700 !important; text-transform: uppercase; }}
      [data-testid="stMetricValue"] > div {{ color: {txt} !important; font-size: 1.6rem !important; font-weight: 800 !important; }}
      [data-testid="stMetricDelta"], [data-testid="stMetricDelta"] > div {{ background-color: {soft} !important; color: {acc} !important; border-radius: 999px !important; padding: 2px 10px !important; width: fit-content !important; margin-top: 6px !important; }}
      [data-testid="stMetricDelta"] svg {{ fill: {acc} !important; }}

      [data-testid="stVerticalBlockBorderWrapper"] {{ background: {card} !important; border: 1px solid {brd} !important; border-radius: 12px !important; padding: 8px !important; box-shadow: {shd} !important; }}
      .stButton > button, [data-testid="stFormSubmitButton"] > button, [data-testid="stPopover"] > button {{
          background: {card} !important;
          color: {txt} !important;
          border: 1px solid {brd} !important;
          border-radius: 10px !important;
          font-weight: 600 !important;
          font-size: 0.85rem !important;
          padding: 8px 14px !important;
          user-select: none !important;
          -webkit-user-select: none !important;
      }}
      .stButton > button:hover, [data-testid="stFormSubmitButton"] > button:hover, [data-testid="stPopover"] > button:hover {{
          background: {soft} !important;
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
