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


def render_operations():
  o1, o2 = st.tabs(("📦 Product Catalogue", "🛒 Multi-Channel Orders"))
  with o1:
    if "edit_sku_idx" not in st.session_state:
      st.session_state.edit_sku_idx = None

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
        profit = round(pr - co, 2)
        margin = round((profit / pr * 100), 1) if pr > 0 else 0.0
        row = pd.DataFrame([{
            "SKU": sku,
            "Product": pn,
            "Channel": ch,
            "Price": pr,
            "Cost": co,
            "Profit": profit,
            "Margin": margin,
            "Stock": sk,
        }])
        st.session_state.products = pd.concat(
            (st.session_state.products, row), ignore_index=True
        )
        st.rerun()

    df = st.session_state.products.copy()
    if not df.empty:
      df["Profit"] = (
          df["Price"].astype(float) - df["Cost"].astype(float)
      ).round(2)
      df["Margin"] = df.apply(
          lambda r: round((r["Profit"] / r["Price"] * 100), 1)
          if float(r["Price"]) > 0
          else 0.0,
          axis=1,
      )
      st.session_state.products = df

      edit_idx = st.session_state.edit_sku_idx
      if edit_idx is not None and 0 <= edit_idx < len(df):
        target = df.iloc[edit_idx]
        st.markdown(f"#### ✏️ Editing `{target['SKU']}` — {target['Product']}")
        with st.form("f_edit_sku"):
          ec1, ec2, ec3, ec4, ec5, ec6 = st.columns(6)
          channels = ("Shopify", "Amazon", "Etsy", "eBay", "WooCommerce")
          ch_idx = (
              channels.index(target["Channel"])
              if target["Channel"] in channels
              else 0
          )

          e_sku = ec1.text_input("SKU", value=str(target["SKU"]))
          e_pn = ec2.text_input("Product", value=str(target["Product"]))
          e_ch = ec3.selectbox("Channel", channels, index=ch_idx)
          e_pr = ec4.number_input(
              "Price ($)", 0.0, 9999.0, float(target["Price"])
          )
          e_co = ec5.number_input(
              "Cost ($)", 0.0, 9999.0, float(target["Cost"])
          )
          e_sk = ec6.number_input(
              "Stock", 0, 99999, int(target["Stock"])
          )

          b_save, b_cancel, _ = st.columns((1, 1, 4))
          if b_save.form_submit_button(
              "💾 Save Changes", use_container_width=True
          ):
            new_profit = round(e_pr - e_co, 2)
            new_margin = (
                round((new_profit / e_pr * 100), 1) if e_pr > 0 else 0.0
            )
            st.session_state.products.loc[edit_idx] = {
                "SKU": e_sku,
                "Product": e_pn,
                "Channel": e_ch,
                "Price": e_pr,
                "Cost": e_co,
                "Profit": new_profit,
                "Margin": new_margin,
                "Stock": e_sk,
            }
            st.session_state.edit_sku_idx = None
            st.rerun()
          if b_cancel.form_submit_button("✖ Cancel", use_container_width=True):
            st.session_state.edit_sku_idx = None
            st.rerun()
        st.divider()

      h_cols = st.columns((1.1, 2, 1.2, 1, 1, 1.1, 1, 0.9, 0.6))
      headers = (
          "SKU",
          "Product",
          "Channel",
          "Price",
          "Cost",
          "Profit",
          "Margin",
          "Stock",
          "Actions",
      )
      for col, title in zip(h_cols, headers):
        col.markdown(f"**{title}**")
      st.markdown("---")

      for idx, row in df.iterrows():
        r_cols = st.columns((1.1, 2, 1.2, 1, 1, 1.1, 1, 0.9, 0.6))
        r_cols[0].write(row["SKU"])
        r_cols[1].write(row["Product"])
        r_cols[2].write(row["Channel"])
