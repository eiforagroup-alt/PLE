from datetime import date
import json
import re
import time
import pandas as pd
import requests
import streamlit as st
from google import genai


def ask_ai(key, prompt, as_json=False):
  client = genai.Client(api_key=key)
  cfg = {"response_mime_type": "application/json"} if as_json else None
  for m in ("gemini-3.5-flash-lite", "gemini-2.5-flash-lite"):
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


def render_business_studio(api_key):
  c1, c2 = st.columns(2)
  niche = c1.text_input(
      "Niche / Product Category", placeholder="e.g., Pet travel gear"
  )
  cap = c1.selectbox(
      "Capital",
      ("$0-$500 (Lean)", "$500-$2,500 (Private Label)", "$2,500+"),
  )
  ch = c2.multiselect(
      "Channels",
      ("Shopify", "Amazon", "Etsy", "eBay", "WooCommerce", "Social"),
      default=("Shopify", "Amazon"),
  )
  out = c2.selectbox(
      "Output",
      ("Brand Names + Hex Colors", "1-Page Business Plan", "Launch Checklist"),
  )
  if st.button("⚡ Generate Blueprint", use_container_width=True):
    if not api_key or not niche:
      st.warning("Paste your Gemini API key in the sidebar and enter a niche.")
    else:
      with st.spinner("Generating..."):
        st.markdown(
            ask_ai(
                api_key,
                f"Create concise {out} for Niche: {niche} | Capital: {cap} |"
                f" Channels: {ch}. Tight bullets & numbers only.",
            )
        )


def render_product_spy(api_key):
  t1, t2, t3 = st.tabs(
      ("🔍 Competitor Spy", "✨ Listing Optimizer", "🏭 Alibaba RFQ")
  )
  with t1:
    a, b = st.columns((2, 1))
    url_in = a.text_input("Product URL (Amazon, Shopify, Etsy, eBay, AliExpress)")
    daily_in = b.number_input("Est. Daily Units", 1, 1000, 12)
    notes_in = st.text_area(
        "Product Title, Price & Reviews (Paste here if site blocks auto-read)",
        height=85,
    )
    if st.button("⚡ Run Numbers Analysis", use_container_width=True):
      if not api_key:
        st.error("Paste your Gemini API key in the sidebar first.")
      else:
        clean_u, scraped = fetch_url(url_in)
        if not scraped and not notes_in.strip():
          st.error(
              "🚫 Site blocked auto-reading. Paste the product title & price in"
              " the box above so AI uses real data."
          )
        else:
          with st.spinner("Analyzing..."):
            p_txt = (
                'Analyze ONLY provided data (never guess). Return JSON:'
                ' {"name": "short name", "price": 29.99, "cogs": 4.5,'
                ' "score": 8, "flaws": ["f1","f2","f3"], "upgrades":'
                ' ["u1","u2","u3"], "verdict": "12-word max"} Data:'
                f" {clean_u} {scraped} {notes_in}"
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
                "**❌ Buyer Flaws**\n"
                + "\n".join(f"- {x}" for x in d.get("flaws", ()))
            )
            cb.markdown(
                "**✅ Product Upgrades**\n"
                + "\n".join(f"- {x}" for x in d.get("upgrades", ()))
            )
            st.info(f"**Verdict:** {d.get('verdict', '')}")

  with t2:
    lp = st.text_input("Product Name & Key Features")
    plat = st.selectbox(
        "Platform", ("Shopify / WooCommerce", "Amazon", "Etsy", "eBay")
    )
    if st.button("✨ Generate Listing & Photo Prompts", use_container_width=True):
      if not api_key or not lp:
        st.warning("Enter API key and product info.")
      else:
        with st.spinner("Writing..."):
          st.markdown(
              ask_ai(
                  api_key,
                  f"Write {plat} listing for {lp}: 1) SEO Title, 2) 5 short"
                  " bullets, 3) 60-word description, 4) 3 AI product photo"
                  " prompts.",
              )
          )

  with t3:
    x1, x2, x3 = st.columns(3)
    sp_n = x1.text_input("Product to Source")
    sp_c = x2.text_input("Custom Logo / Box")
    sp_m = x3.number_input("MOQ", 50, 10000, 200, 50)
    if st.button("⚡ Generate Alibaba RFQ", use_container_width=True):
      if not api_key or not sp_n:
        st.warning("Enter API key and product.")
      else:
        st.code(
            ask_ai(
                api_key,
                f"Write crisp 100-word Alibaba RFQ for {sp_m} units of {sp_n}"
                f" ({sp_c}). Ask EXW/DDP USA, sample shipping to Trinidad &"
                " Tobago, lead time. Bullets only.",
            )
        )


def render_marketing_studio(api_key):
  c1, c2 = st.columns(2)
  vp = c1.text_input("Product & Main Benefit")
  vf = c1.selectbox(
      "Format",
      (
          "TikTok/Reels 15s Script",
          "AI Virtual Presenter Demo",
          "7-Day Launch Calendar",
          "Meta/Google Ad Copy",
      ),
  )
  va = c2.text_input("Target Audience", st.session_state.profile["audience"])
  c2.caption(
      "ℹ️ Paste generated scene prompts into Kling, CapCut, or Veo to render MP4"
      " videos."
  )
  if st.button("🎬 Generate Ad Assets", use_container_width=True):
    if not api_key or not vp:
      st.warning("Enter API key and product.")
    else:
      with st.spinner("Generating..."):
        st.markdown(
            ask_ai(
                api_key,
                f"Create {vf} for {vp} (Audience: {va}): 3 3-second hooks, tight"
                " script, and AI video generator prompts. No fluff.",
            )
        )


def render_operations():
  o1, o2 = st.tabs(("📦 Product Catalogue", "🛒 Multi-Channel Orders"))
  with o1:
    with st.form("f_sku", clear_on_submit=True):
      c1, c2, c3, c4, c5, c6 = st.columns(6)
      sku, pn = c1.text_input("SKU"), c2.text_input("Product")
      ch = c3.selectbox(
          "Channel", ("Shopify", "Amazon", "Etsy", "eBay", "WooCommerce")
      )
      pr = c4.number_input("Price ($)", 0.0, 9999.0, 25.0)
      co = c5.number_input("Cost ($)", 0.0, 9999.0, 5.0)
      sk = c6.number_input("Stock", 0, 99999, 100)
      if st.form_submit_button("➕ Add SKU") and sku and pn:
        row = pd.DataFrame([{
            "SKU": sku,
            "Product": pn,
            "Channel": ch,
            "Price": pr,
            "Cost": co,
            "Stock": sk,
        }])
        st.session_state.products = pd.concat(
            (st.session_state.products, row), ignore_index=True
        )
        st.rerun()
    st.dataframe(st.session_state.products, use_container_width=True)

  with o2:
    with st.form("f_ord", clear_on_submit=True):
      c1, c2, c3, c4, c5 = st.columns(5)
      oid = c1.text_input("Order ID")
      och = c2.selectbox(
          "Platform", ("Shopify", "Amazon", "Etsy", "eBay", "Social")
      )
      opn = c3.text_input("Product")
      orv = c4.number_input("Total ($)", 0.0, 99999.0, 25.0)
      ost = c5.selectbox("Status", ("Pending", "Completed", "Returned"))
      if st.form_submit_button("➕ Add Order") and oid and opn:
        row = pd.DataFrame([{
            "Date": str(date.today()),
            "Order_ID": oid,
            "Channel": och,
            "Product": opn,
            "Revenue": orv,
            "Status": ost,
        }])
        st.session_state.orders = pd.concat(
            (st.session_state.orders, row), ignore_index=True
        )
        st.rerun()
    st.dataframe(st.session_state.orders, use_container_width=True)


def render_finance():
  st.caption(
      "⚠️ Organizes operational records and estimates only; not a substitute"
      " for a licensed accountant."
  )
  fc, fe = st.tabs(("📊 Unit Profit Calculator", "🧾 Expense Ledger"))
  with fc:
    l, r = st.columns(2)
    sp = l.number_input("Selling Price ($)", 1.0, 9999.0, 34.99)
    ds = l.number_input("Daily Units", 1, 5000, 15)
    ug = l.number_input("Unit + Box Cost ($)", 0.1, 5000.0, 4.80)
    fr = l.number_input("US Freight ($)", 0.1, 5000.0, 1.60)
    fee = l.slider("Platform Fees (%)", 5, 50, 30)
    ads = l.slider("Ad Spend (%)", 0, 40, 15)
    net_u = sp - ug - fr - (sp * fee / 100) - (sp * ads / 100)
    r.metric("Net Profit / Unit", f"${net_u:,.2f}", f"{(net_u / sp * 100):.1f}%")
    r.metric("Est. Monthly Net Profit", f"${net_u * ds * 30:,.0f}")
    r.bar_chart(
        pd.DataFrame(
            {
                "USD": [
                    max(net_u, 0),
                    sp * fee / 100,
                    sp * ads / 100,
                    ug,
                    fr,
                ]
            },
            index=("Profit", "Fees", "Ads", "COGS", "Freight"),
        ),
        height=200,
    )

  with fe:
    with st.form("f_exp", clear_on_submit=True):
      c1, c2, c3, c4 = st.columns(4)
