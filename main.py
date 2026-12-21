from datetime import date
import json
import re
import time
import pandas as pd
import requests
import streamlit as st
from google import genai

st.set_page_config(page_title="CommerceOS", page_icon="💠", layout="wide")

PAGES = [
    "🏠 Command Centre",
    "🚀 Business Creation",
    "🔍 Product Spy & RFQ",
    "🎬 AI Video & Ads",
    "📦 Operations & Orders",
    "💰 Finance & Profit",
    "📑 Docs & AI Advisor",
]

defaults = {
    "page": "🏠 Command Centre",
    "theme": "Light",
    "profile": {
        "name": "",
        "niche": "",
        "channels": ["Shopify", "Amazon"],
        "audience": "",
    },
    "products": pd.DataFrame(
        columns=["SKU", "Product", "Channel", "Price", "Cost", "Stock"]
    ),
    "orders": pd.DataFrame(
        columns=["Date", "Order_ID", "Channel", "Product", "Revenue", "Status"]
    ),
    "expenses": pd.DataFrame(
        columns=["Date", "Category", "SKU", "Amount", "Notes"]
    ),
    "gallery": [],
}
for k, v in defaults.items():
  if k not in st.session_state:
    st.session_state[k] = v


def go(target_page):
  st.session_state.page = target_page


def set_theme(mode):
  if mode == "Dark":
    bg, card, txt, sub, brd, acc = (
        "#0b0f19",
        "#131a2a",
        "#f9fafb",
        "#9ca3af",
        "#1f2937",
        "#10b981",
    )
  else:
    bg, card, txt, sub, brd, acc = (
        "#f6f7f9",
        "#ffffff",
        "#111827",
        "#4b5563",
        "#e5e7eb",
        "#047857",
    )
  st.markdown(
      f"""<style>
      .stApp {{ background:{bg} !important; color:{txt} !important; }}
      .stApp p, .stApp label, .stApp h1, .stApp h2, .stApp h3, .stApp h4 {{ color:{txt} !important; }}
      section[data-testid="stSidebar"] {{ background:{card} !important; border-right:1px solid {brd}; }}
      div[data-testid="stMetric"] {{ background:{card} !important; border:1px solid {brd} !important; border-radius:12px; padding:12px; }}
      div[data-testid="stMetricValue"] > div {{ color:{acc} !important; font-weight:800 !important; }}
      .stButton > button {{ background:{card} !important; color:{txt} !important; border:1px solid {brd} !important; border-radius:10px !important; padding:14px !important; text-align:left !important; font-weight:600 !important; }}
      .stButton > button:hover {{ border-color:{acc} !important; }}
      </style>""",
      unsafe_allow_html=True,
  )


def ask_ai(key, prompt, as_json=False):
  client = genai.Client(api_key=key)
  cfg = {"response_mime_type": "application/json"} if as_json else None
  for m in ["gemini-3.5-flash-lite", "gemini-2.5-flash-lite"]:
    for _ in range(2):
      try:
        return client.models.generate_content(
            model=m, contents=prompt, config=cfg
        ).text
      except Exception as e:
        if "503" in str(e) or "429" in str(e):
          time.sleep(1.5)
          continue
        raise e
  raise RuntimeError("AI servers busy—retry in 10s.")


def fetch_url(url):
  url = url.strip().rstrip("\\/")
  m = re.search(r"/(?:dp|gp/aw/d|gp/product)/([A-Z0-9]{10})", url)
  if "amazon." in url and m:
    url = f"https://amazon.com{m.group(1)}"
  try:
    r = requests.get(
        f"https://jina.ai{url}",
        headers={"User-Agent": "Mozilla/5.0"},
        timeout=18,
    )
    if (
        r.status_code == 200
        and len(r.text) > 500
        and "Robot Check" not in r.text
    ):
      return url, r.text[:14000]
  except Exception:
    pass
  return url, ""


# --- SIDEBAR NAVIGATION ---
with st.sidebar:
  st.markdown("## 💠 CommerceOS")
  st.session_state.page = st.radio(
      "Workspace", PAGES, index=PAGES.index(st.session_state.page)
  )
  st.divider()
  st.session_state.theme = st.selectbox(
      "🎨 Theme", ["Light", "Dark"], index=["Light", "Dark"].index(st.session_state.theme)
  )
  set_theme(st.session_state.theme)
  api_key = st.text_input("🔑 Gemini API Key", type="password").strip()
  st.success("AI Armed") if api_key else st.info("Paste Gemini key above")
  with st.expander("🏢 Business Profile"):
    bp = st.session_state.profile
    bp["name"] = st.text_input("Brand Name", bp["name"])
    bp["niche"] = st.text_input("Niche", bp["niche"])
    bp["audience"] = st.text_input("Target Buyer", bp["audience"])

page = st.session_state.page
st.markdown(
    f"### 💠 {st.session_state.profile['name'] or 'CommerceOS'} — {page}"
)

# --- PAGE 0: COMMAND CENTRE ---
if page == PAGES[0]:
  ords, exps, prods = (
      st.session_state.orders,
      st.session_state.expenses,
      st.session_state.products,
  )
  rev = float(ords["Revenue"].sum()) if not ords.empty else 0.0
  exp = float(exps["Amount"].sum()) if not exps.empty else 0.0
  pend = int((ords["Status"] == "Pending").sum()) if not ords.empty else 0
  stk = int(prods["Stock"].sum()) if not prods.empty else 0

  k1, k2, k3, k4, k5 = st.columns(5)
  k1.metric("Total Revenue", f"${rev:,.2f}")
  k2.metric("Total Expenses", f"${exp:,.2f}")
  k3.metric("Net Profit", f"${rev - exp:,.2f}")
  k4.metric("Pending Orders", f"{pend}")
  k5.metric("Inventory Units", f"{stk:,}")

  st.markdown("#### Run your business (Click any tool to open)")
  c1, c2, c3 = st.columns(3)
  c1.button(
      "🚀 Business Creation Studio\n\nIdeas, brand names & launch plan",
      on_click=go,
      args=(PAGES[1],),
      use_container_width=True,
  )
  c2.button(
      "🔍 Product Spy & Supplier RFQ\n\nAnalyze links, margins & factory quotes",
      on_click=go,
      args=(PAGES[2],),
      use_container_width=True,
  )
  c3.button(
      "📦 Operations & Inventory\n\nManage multi-channel SKUs & orders",
      on_click=go,
      args=(PAGES[4],),
      use_container_width=True,
  )

  c4, c5, c6 = st.columns(3)
  c4.button(
      "🎬 AI Video & Ad Studio\n\nHooks, scripts & presenter prompts",
      on_click=go,
      args=(PAGES[3],),
      use_container_width=True,
  )
  c5.button(
      "💰 Finance & Profit Engine\n\nUnit calculator & expense ledger",
      on_click=go,
      args=(PAGES[5],),
      use_container_width=True,
  )
  c6.button(
      "📑 Admin Docs & AI Advisor\n\nContracts, POs, invoices & strategy",
      on_click=go,
      args=(PAGES[6],),
      use_container_width=True,
  )

  st.divider()
  st.markdown("#### Product photo gallery")
  g1, g2 = st.columns([1, 2])
  with g1:
    files = st.file_uploader(
        "Upload Product Photos",
        type=["png", "jpg", "jpeg", "webp"],
        accept_multiple_files=True,
    )
    if files:
      for f in files:
        if not any(x["name"] == f.name for x in st.session_state.gallery):
          st.session_state.gallery.append(
              {"name": f.name, "bytes": f.getvalue()}
          )
  with g2:
    if st.session_state.gallery:
      cols = st.columns(3)
      for i, item in enumerate(st.session_state.gallery):
        cols[i % 3].image(
            item["bytes"], caption=item["name"], use_container_width=True
        )
    else:
      st.info("Upload product shots on the left to build your visual library.")

# --- PAGE 1: BUSINESS CREATION ---
elif page == PAGES[1]:
  c1, c2 = st.columns(2)
  bniche = c1.text_input("Niche / Product Category")
  bcap = c1.selectbox(
      "Capital", ["$0-$500 (Lean)", "$500-$2,500 (Private Label)", "$2,500+"]
  )
  bch = c2.multiselect(
      "Channels",
      ["Shopify", "Amazon", "Etsy", "eBay", "WooCommerce", "Social"],
      default=["Shopify", "Amazon"],
  )
  bout = c2.selectbox(
      "Output", ["Brand Names + Palette", "1-Page Business Plan", "Launch Checklist"]
  )
  if st.button("Generate Blueprint") and api_key and bniche:
    with st.spinner("Generating..."):
      st.markdown(
          ask_ai(
              api_key,
              f"Create concise {bout} for Niche: {bniche} | Capital: {bcap} |"
              f" Channels: {bch}. Tight bullets & numbers only.",
          )
      )

# --- PAGE 2: PRODUCT SPY, LISTING & RFQ ---
elif page == PAGES[2]:
  t1, t2, t3 = st.tabs(["🔍 Competitor Spy", "✨ Listing Copy", "🏭 Alibaba RFQ"])
  with t1:
    a, b = st.columns([2, 1])
    url_in = a.text_input("Product URL (Amazon, Shopify, Etsy, eBay, AliExpress)")
    daily_in = b.number_input("Est. Daily Units", 1, 1000, 12)
    notes_in = st.text_area(
        "Product Title, Price & Reviews (Paste here if site blocks auto-read)",
        height=85,
    )
    if st.button("Run Numbers Analysis") and api_key:
      clean_u, scraped = fetch_url(url_in)
      if not scraped and not notes_in.strip():
        st.error(
            "🚫 Site blocked auto-reading. Paste the product title & price in"
            " the box above so AI uses real data."
        )
      else:
        with st.spinner("Analyzing..."):
          p_txt = (
              'Analyze ONLY provided data (never guess). Return JSON: {"name":'
              ' "short name", "price": 29.99, "cogs": 4.5, "score": 8,'
              ' "flaws": ["f1","f2","f3"], "upgrades": ["u1","u2","u3"],'
              f' "verdict": "12-word max"}} Data: {clean_u} {scraped} {notes_in}'
          )
          d = json.loads(ask_ai(api_key, p_txt, as_json=True))
          pr, co = float(d.get("price", 25)), float(d.get("cogs", 4))
          net = pr - co - 1.5 - (pr * 0.3)
          m1, m2, m3, m4 = st.columns(4)
          m1.metric("Retail Price", f"${pr:,.2f}")
          m2.metric("Est. Monthly Rev", f"${pr * daily_in * 30:,.0f}")
          m3.metric(
              "Est. Net Margin",
              f"{(net / pr * 100) if pr else 0:.1f}%",
              f"${net:,.2f}/unit",
          )
          m4.metric("Opportunity Score", f"{d.get('score', 7)}/10")
          ca, cb = st.columns(2)
          ca.markdown(
              "**❌ Flaws**\n"
              + "\n".join(f"- {x}" for x in d.get("flaws", []))
          )
          cb.markdown(
              "**✅ Upgrades**\n"
              + "\n".join(f"- {x}" for x in d.get("upgrades", []))
          )
          st.info(f"**Verdict:** {d.get('verdict', '')}")
  with t2:
    lp = st.text_input("Product Name & Key Features")
