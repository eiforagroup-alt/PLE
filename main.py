from datetime import date
import json
import re
import time
import pandas as pd
import requests
import streamlit as st
from google import genai

st.set_page_config(page_title="CommerceOS", page_icon="💠", layout="wide")

# --- STATE ---
defaults = {
    "theme": "Light",
    "profile": {"name": "", "niche": "", "channels": ["Shopify", "Amazon"], "audience": ""},
    "products": pd.DataFrame(columns=["SKU", "Product", "Channel", "Price", "Cost", "Stock", "Reorder"]),
    "orders": pd.DataFrame(columns=["Date", "Order_ID", "Channel", "Product", "Qty", "Revenue", "Status"]),
    "expenses": pd.DataFrame(columns=["Date", "Category", "SKU", "Amount", "Notes"]),
    "gallery": [],
}
for k, v in defaults.items():
  if k not in st.session_state:
    st.session_state[k] = v


# --- THEME ---
def set_theme(mode):
  if mode == "Dark":
    bg, card, txt, sub, brd, acc = "#0b0f19", "#131a2a", "#f9fafb", "#9ca3af", "#1f2937", "#10b981"
  else:
    bg, card, txt, sub, brd, acc = "#f6f7f9", "#ffffff", "#111827", "#4b5563", "#e5e7eb", "#047857"
  st.markdown(
      f"""<style>
      .stApp {{ background:{bg} !important; color:{txt} !important; }}
      .stApp p, .stApp label, .stApp h1, .stApp h2, .stApp h3, .stApp h4 {{ color:{txt} !important; }}
      section[data-testid="stSidebar"] {{ background:{card} !important; border-right:1px solid {brd}; }}
      .card {{ background:{card}; border:1px solid {brd}; border-radius:12px; padding:15px; margin-bottom:10px; }}
      .card-t {{ font-weight:700; font-size:1rem; color:{txt}; }}
      .card-d {{ font-size:0.84rem; color:{sub}; margin-top:3px; }}
      div[data-testid="stMetric"] {{ background:{card} !important; border:1px solid {brd} !important; border-radius:12px; padding:12px; }}
      div[data-testid="stMetricValue"] > div {{ color:{acc} !important; font-weight:800 !important; }}
      .stButton > button {{ background:{acc} !important; color:#fff !important; font-weight:600; border-radius:8px; border:none; }}
      .stButton > button p {{ color:#fff !important; }}
      </style>""",
      unsafe_allow_html=True,
  )


def card(icon, title, desc):
  st.markdown(f'<div class="card"><div class="card-t">{icon} {title}</div><div class="card-d">{desc}</div></div>', unsafe_allow_html=True)


def ask_ai(key, prompt, as_json=False):
  client = genai.Client(api_key=key)
  cfg = {"response_mime_type": "application/json"} if as_json else None
  for m in ["gemini-3.5-flash-lite", "gemini-2.5-flash-lite"]:
    for _ in range(2):
      try:
        return client.models.generate_content(model=m, contents=prompt, config=cfg).text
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
    r = requests.get(f"https://jina.ai{url}", headers={"User-Agent": "Mozilla/5.0"}, timeout=18)
    if r.status_code == 200 and len(r.text) > 500 and "Robot Check" not in r.text:
      return url, r.text[:14000]
  except Exception:
    pass
  return url, ""


# --- SIDEBAR ---
with st.sidebar:
  st.markdown("## 💠 CommerceOS")
  st.session_state.theme = st.selectbox("🎨 Appearance", ["Light", "Dark"], index=["Light", "Dark"].index(st.session_state.theme))
  set_theme(st.session_state.theme)
  api_key = st.text_input("🔑 Google AI Studio Key", type="password").strip()
  st.success("AI Armed") if api_key else st.info("Paste Gemini key above")
  with st.expander("🏢 Business Profile"):
    bp = st.session_state.profile
    bp["name"] = st.text_input("Brand Name", bp["name"])
    bp["niche"] = st.text_input("Niche", bp["niche"])
    bp["audience"] = st.text_input("Target Buyer", bp["audience"])
    bp["channels"] = st.multiselect("Channels", ["Shopify", "Amazon", "Etsy", "eBay", "WooCommerce", "Social"], bp["channels"])
  with st.expander("🔌 Integrations"):
    st.caption("🟢 Live: Gemini AI, Photo Gallery, CSV Ledger")
    st.caption("🟡 Next: Supabase Auth & Cloud DB")
    st.caption("⚪ Planned: Shopify, Amazon, Etsy & eBay APIs")

st.markdown(f"### 💠 {st.session_state.profile['name'] or 'CommerceOS Workspace'}")
tabs = st.tabs(["🏠 Home & Gallery", "🚀 Business Studio", "🔍 Product Spy & RFQ", "🎬 AI Video & Ads", "📦 Operations", "💰 Finance", "📑 Docs & Advisor"])

# --- TAB 0: HOME ---
with tabs[0]:
  ords, exps, prods = st.session_state.orders, st.session_state.expenses, st.session_state.products
  rev = float(ords["Revenue"].sum()) if not ords.empty else 0.0
  exp = float(exps["Amount"].sum()) if not exps.empty else 0.0
  pend = int((ords["Status"] == "Pending").sum()) if not ords.empty else 0
  stk = int(prods["Stock"].sum()) if not prods.empty else 0
  c1, c2, c3, c4, c5 = st.columns(5)
  c1.metric("Total Revenue", f"${rev:,.2f}")
  c2.metric("Total Expenses", f"${exp:,.2f}")
  c3.metric("Net Profit", f"${rev - exp:,.2f}")
  c4.metric("Pending Orders", f"{pend}")
  c5.metric("Inventory Units", f"{stk:,}")

  st.markdown("#### Run your business")
  g1, g2, g3 = st.columns(3)
  with g1:
    card("🏭", "Supplier Finder & RFQ", "Generate factory quotes & MOQ inquiries.")
    card("📊", "Product Profit Engine", "Calculate unit economics & batch capital.")
  with g2:
    card("🔍", "Product Research & Spy", "Extract competitor pricing, flaws & margins.")
    card("💰", "Track Expenses & Ledger", "Manage store costs & export CSV reports.")
  with g3:
    card("✨", "Listing Optimizer", "SEO titles, 5 bullets & marketplace copy.")
    card("📑", "Contract & Doc Builder", "Supplier agreements, POs, invoices & policies.")

  st.markdown("#### AI Studio")
  s1, s2, s3 = st.columns(3)
  with s1:
    card("🎬", "AI Video Prompts", "Generate scene prompts for Kling, CapCut & Veo.")
  with s2:
    card("📱", "UGC Ads & Hooks", "Scroll-stopping TikTok & Reels scripts.")
  with s3:
    card("🖼️", "Studio Mockup Prompts", "Place products in studio & lifestyle scenes.")

  st.divider()
  st.markdown("#### Product photo gallery")
  u1, u2 = st.columns([1, 2])
  with u1:
    files = st.file_uploader("Upload Product Photos", type=["png", "jpg", "jpeg", "webp"], accept_multiple_files=True)
    if files:
      for f in files:
        if not any(x["name"] == f.name for x in st.session_state.gallery):
          st.session_state.gallery.append({"name": f.name, "bytes": f.getvalue()})
  with u2:
    if st.session_state.gallery:
      cols = st.columns(3)
      for i, item in enumerate(st.session_state.gallery):
        cols[i % 3].image(item["bytes"], caption=item["name"], use_container_width=True)
    else:
      st.info("Upload product shots on the left to build your visual library.")

# --- TAB 1: BUSINESS STUDIO ---
with tabs[1]:
  c1, c2 = st.columns(2)
  bniche = c1.text_input("Niche / Category", placeholder="e.g., Ergonomic desk gear")
  bcap = c1.selectbox("Capital", ["$0-$500 (Digital/Pre-Sell)", "$500-$2,500 (Lean Private Label)", "$2,500+ (Full Brand)"])
  bch = c2.multiselect("Platforms", ["Shopify", "Amazon", "Etsy", "eBay", "WooCommerce", "TikTok Shop"], default=["Shopify", "Amazon"])
  bout = c2.selectbox("Output", ["Brand Names + Hex Palette", "1-Page Business Plan", "Launch Checklist"])
  if st.button("⚡ Generate Blueprint", use_container_width=True) and api_key and bniche:
    with st.spinner("Building..."):
      st.markdown(ask_ai(api_key, f"Create a concise {bout} for Niche: {bniche} | Capital: {bcap} | Channels: {bch}. Tight bullets & numbers only."))

# --- TAB 2: PRODUCT SPY, LISTING & RFQ ---
with tabs[2]:
  sub1, sub2, sub3 = st.tabs(["🔍 Competitor Spy", "✨ Listing Optimizer", "🏭 Supplier RFQ"])
  with sub1:
    a, b = st.columns([2, 1])
    url_in = a.text_input("Product URL (Amazon, Shopify, Etsy, eBay, AliExpress)")
    daily_in = b.number_input("Est. Daily Units", 1, 1000, 12)
    notes_in = st.text_area("Product Title, Price & Reviews (Paste here if site blocks auto-read)", height=85)
    if st.button("⚡ Run Numbers Analysis", use_container_width=True) and api_key:
      clean_u, scraped = fetch_url(url_in)
      if not scraped and not notes_in.strip():
        st.error("🚫 Site blocked auto-reading. Paste the product title & price in the box above so AI uses real data.")
      else:
        with st.spinner("Analyzing..."):
          p_txt = f'Analyze ONLY provided data (never guess). Return JSON: {{"name":"short name","price":29.99,"cogs":4.5,"score":8,"flaws":["f1","f2","f3"],"upgrades":["u1","u2","u3"],"verdict":"12-word max summary"}} Data: {clean_u} {scraped} {notes_in}'
          d = json.loads(ask_ai(api_key, p_txt, as_json=True))
          pr, co = float(d.get("price", 25)), float(d.get("cogs", 4))
          net = pr - co - 1.5 - (pr * 0.3)
          m1, m2, m3, m4 = st.columns(4)
          m1.metric("Retail Price", f"${pr:,.2f}")
          m2.metric("Est. Monthly Rev", f"${pr * daily_in * 30:,.0f}")
          m3.metric("Est. Net Margin", f"{(net/pr*100) if pr else 0:.1f}%", f"${net:,.2f}/unit")
          m4.metric("Opportunity Score", f"{d.get('score', 7)}/10")
          ca, cb = st.columns(2)
          ca.markdown("**❌ Buyer Flaws**\n" + "\n".join(f"- {x}" for x in d.get("flaws", [])))
          cb.markdown("**✅ Upgrades**\n" + "\n".join(f"- {x}" for x in d.get("upgrades", [])))
          st.info(f"**Verdict:** {d.get('verdict', '')}")
  with sub2:
    lp = st.text_input("Product Name & Key Features")
    st_plat = st.selectbox("Storefront", ["Shopify / WooCommerce", "Amazon", "Etsy", "eBay"])
    if st.button("✨ Generate Listing & Photo Prompts", use_container_width=True) and api_key and lp:
      st.markdown(ask_ai(api_key, f"Write {st_plat} listing for {lp}: 1) SEO Title, 2) 5 short bullets, 3) 60-word description, 4) 3 AI product photo prompts."))
  with sub3:
    x1, x2, x3 = st.columns(3)
