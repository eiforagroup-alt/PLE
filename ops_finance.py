from datetime import date
import pandas as pd
import streamlit as st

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
          e_sk = ec6.number_input("Stock", 0, 99999, int(target["Stock"]))

          b_save, b_cancel, _ = st.columns((1, 1, 4))
          if b_save.form_submit_button("💾 Save", use_container_width=True):
            new_p = round(e_pr - e_co, 2)
            new_m = round((new_p / e_pr * 100), 1) if e_pr > 0 else 0.0
            st.session_state.products.loc[edit_idx] = {
                "SKU": e_sku,
                "Product": e_pn,
                "Channel": e_ch,
                "Price": e_pr,
                "Cost": e_co,
                "Profit": new_p,
                "Margin": new_m,
                "Stock": e_sk,
            }
            st.session_state.edit_sku_idx = None
            st.rerun()
          if b_cancel.form_submit_button("✖ Cancel", use_container_width=True):
            st.session_state.edit_sku_idx = None
            st.rerun()
        st.divider()

      widths = (1.1, 2, 1.2, 1, 1, 1.1, 1, 0.9, 0.6)
      titles = (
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
      for col, t in zip(st.columns(widths), titles):
        col.markdown(f"**{t}**")
      st.markdown("---")

      for idx, row in df.iterrows():
        c1, c2, c3, c4, c5, c6, c7, c8, c9 = st.columns(widths)
        c1.write(row["SKU"])
        c2.write(row["Product"])
        c3.write(row["Channel"])
        c4.write(f"${float(row['Price']):,.2f}")
        c5.write(f"${float(row['Cost']):,.2f}")
        c6.write(f"${float(row['Profit']):,.2f}")
        c7.write(f"{float(row['Margin']):.1f}%")
        c8.write(f"{int(row['Stock'])}")
        with c9:
          with st.popover("⋮"):
            if st.button("✏️ Edit", key=f"ed_{idx}", use_container_width=True):
              st.session_state.edit_sku_idx = idx
              st.rerun()
            if st.button("🗑️ Delete", key=f"dl_{idx}", use_container_width=True):
              st.session_state.products = (
                  st.session_state.products.drop(index=idx).reset_index(
                      drop=True
                  )
              )
              st.session_state.edit_sku_idx = None
              st.rerun()
    else:
      st.info("No products in your catalogue yet. Add your first SKU above.")

  with o2:
    with st.form("f_ord", clear_on_submit=True):
      c1, c2, c3, c4, c5 = st.columns(5)
      oid, och, opn = (
          c1.text_input("Order ID"),
          c2.selectbox(
              "Platform", ("Shopify", "Amazon", "Etsy", "eBay", "Social")
          ),
          c3.text_input("Product"),
      )
      orv, ost = (
          c4.number_input("Total ($)", 0.0, 99999.0, 25.0),
          c5.selectbox("Status", ("Pending", "Completed", "Returned")),
      )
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
      ec = c1.selectbox(
          "Category", ("Inventory", "Shipping", "Marketing", "Software", "Legal")
      )
      es, ea, en = (
          c2.text_input("SKU"),
          c3.number_input("Amount ($)", 0.0, 99999.0, 50.0),
          c4.text_input("Notes"),
      )
      if st.form_submit_button("➕ Log Expense"):
        row = pd.DataFrame([{
            "Date": str(date.today()),
            "Category": ec,
            "SKU": es,
            "Amount": ea,
            "Notes": en,
        }])
        st.session_state.expenses = pd.concat(
            (st.session_state.expenses, row), ignore_index=True
        )
        st.rerun()
    if not st.session_state.expenses.empty:
      st.dataframe(st.session_state.expenses, use_container_width=True)
      st.download_button(
          "⬇️ Export CSV",
          st.session_state.expenses.to_csv(index=False).encode("utf-8"),
          "expenses.csv",
          "text/csv",
      )
