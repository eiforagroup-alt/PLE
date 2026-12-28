import auth_db
import pandas as pd
import streamlit as st
import ui_theme


def _norm(raw, kind: str) -> list:
  records = raw.to_dict(orient="records") if isinstance(raw, pd.DataFrame) else (list(raw) if isinstance(raw, list) else list())
  out = list()
  for r in records:
    if not isinstance(r, dict):
      continue
    if kind == "expenses":
      desc = str(r.get("description") or r.get("Notes") or "Expense").strip()
      cat = str(r.get("category") or r.get("Category") or "Other").strip()
      try:
        val = r.get("amount") if r.get("amount") is not None else r.get("Amount", 0.0)
        amt = float(val)
      except (TypeError, ValueError):
        amt = 0.0
      out.append({"description": desc, "category": cat, "amount": amt})
    else:
      out.append(r)
  return out


def init_ops_finance_state():
  st.session_state.products = _norm(st.session_state.get("products"), "products")
  st.session_state.orders = _norm(st.session_state.get("orders"), "orders")
  st.session_state.expenses = _norm(st.session_state.get("expenses"), "expenses")
  st.session_state.setdefault("editing_sku", None)
  st.session_state.setdefault("confirm_delete_sku", None)


def render_products_page(guided: bool = True):
  init_ops_finance_state()
  ui_theme.page_header("📦 Products & Inventory Catalog", "Add SKUs, monitor stock, and update prices or costs via the ⋮ menu.", guided)
  left_f, right_t = st.columns((1, 2.2))

  with left_f:
    with st.container(border=True):
      st.markdown("**➕ Add Product / SKU**")
      with st.form("add_product_form", clear_on_submit=True):
        sku = st.text_input("SKU / Part ID", placeholder="e.g., PL-001")
        name = st.text_input("Product Name", placeholder="e.g., Bamboo Travel Bowl")
        ch = st.selectbox("Primary Channel", ("Shopify", "Amazon", "Etsy", "eBay", "WooCommerce", "Social"))
        c1, c2 = st.columns(2)
        pr = c1.number_input("Price ($)", min_value=0.0, value=29.99, step=0.50)
        co = c2.number_input("Unit Cost ($)", min_value=0.0, value=6.50, step=0.25)
        stk = st.number_input("Stock On Hand", min_value=0, value=100, step=1)

        if st.form_submit_button("Save SKU", use_container_width=True):
          if not sku.strip() or not name.strip():
            st.warning("Enter both a SKU and Product Name.")
          elif any(p["sku"] == sku.strip() for p in st.session_state.products):
            st.error("That SKU already exists.")
          else:
            m = ((pr - co) / pr * 100) if pr > 0 else 0.0
            st.session_state.products.append({"sku": sku.strip(), "name": name.strip(), "channel": ch, "price": float(pr), "cost": float(co), "margin": round(m, 1), "stock": int(stk)})
            auth_db.save_user_workspace()
            st.rerun()

  with right_t:
    if not st.session_state.products:
      with st.container(border=True):
        st.info("No products in your catalog yet. Use the form on the left to add your first SKU.")
      return

    with st.container(border=True):
      cols = st.columns((1.1, 2.2, 1.1, 1.0, 1.0, 1.0, 0.6))
      for col, lbl in zip(cols, ("SKU", "Product & Stock", "Channel", "Price", "Cost", "Margin", "⋮")):
        col.markdown(f"**{lbl}**")
      st.divider()

      for idx, item in enumerate(st.session_state.products):
        r1, r2, r3, r4, r5, r6, r7 = st.columns((1.1, 2.2, 1.1, 1.0, 1.0, 1.0, 0.6))
        r1.write(item["sku"])
        r2.write(f"{item['name']} ({item['stock']}{' ⚠️' if int(item.get('stock', 0)) <= 15 else ''})")
        r3.write(item["channel"])
        r4.write(f"${float(item['price']):,.2f}")
        r5.write(f"${float(item['cost']):,.2f}")
        r6.write(f"{float(item['margin']):.1f}%")

        with r7.popover("⋮"):
          if st.button("✏️ Edit", key=f"ed_{item['sku']}", use_container_width=True):
            st.session_state.editing_sku, st.session_state.confirm_delete_sku = item["sku"], None
            st.rerun()
          if st.button("🗑️ Delete", key=f"dl_{item['sku']}", use_container_width=True):
            st.session_state.confirm_delete_sku, st.session_state.editing_sku = item["sku"], None
            st.rerun()

        if st.session_state.confirm_delete_sku == item["sku"]:
          st.error(f"Delete **{item['sku']} — {item['name']}** permanently?")
          dc1, dc2, _ = st.columns((1, 1, 2))
          if dc1.button("Yes, Delete", key=f"yd_{idx}", use_container_width=True):
            st.session_state.products.pop(idx)
            st.session_state.confirm_delete_sku = None
            auth_db.save_user_workspace()
            st.rerun()
          if dc2.button("Cancel", key=f"nd_{idx}", use_container_width=True):
            st.session_state.confirm_delete_sku = None
            st.rerun()

        if st.session_state.editing_sku == item["sku"]:
          with st.container(border=True):
            st.caption(f"Editing **{item['sku']}**")
            ec1, ec2, ec3 = st.columns(3)
            nn = ec1.text_input("Name", value=item["name"], key=f"en_{idx}")
            np = ec2.number_input("Price ($)", min_value=0.0, value=float(item["price"]), step=0.50, key=f"ep_{idx}")
            nc = ec3.number_input("Cost ($)", min_value=0.0, value=float(item["cost"]), step=0.25, key=f"ec_{idx}")
            ec4, ec5, ec6 = st.columns(3)
            opts = ("Shopify", "Amazon", "Etsy", "eBay", "WooCommerce", "Social")
            nch = ec4.selectbox("Channel", opts, index=(opts.index(item["channel"]) if item["channel"] in opts else 0), key=f"ech_{idx}")
            ns = ec5.number_input("Stock", min_value=0, value=int(item["stock"]), step=1, key=f"es_{idx}")
            pm = ((np - nc) / np * 100) if np > 0 else 0.0
            ec6.metric("Updated Margin", f"{pm:.1f}%")
            b1, b2, _ = st.columns((1, 1, 2))
            if b1.button("💾 Save", key=f"sv_{idx}", use_container_width=True):
              st.session_state.products[idx].update({"name": nn.strip() or item["name"], "channel": nch, "price": float(np), "cost": float(nc), "stock": int(ns), "margin": round(pm, 1)})
              st.session_state.editing_sku = None
              auth_db.save_user_workspace()
              st.rerun()
            if b2.button("Cancel", key=f"cn_{idx}", use_container_width=True):
              st.session_state.editing_sku = None
              st.rerun()


def render_orders_page(guided: bool = True):
  init_ops_finance_state()
  ui_theme.page_header("🛒 Multi-Channel Orders", "Record customer orders across any platform. Revenue, COGS, and stock update automatically.", guided)
  if not st.session_state.products:
    st.warning("Add at least one product in **Products** before recording customer orders.")
    return

  lo, ro = st.columns((1, 2.2))
  with lo:
    with st.container(border=True):
      st.markdown("**➕ Log Customer Order**")
      with st.form("record_order_form", clear_on_submit=True):
        sel = st.selectbox("Product Sold", tuple(f"{p['sku']} | {p['name']}" for p in st.session_state.products))
        qty = st.number_input("Units Sold", min_value=1, value=1, step=1)
        status = st.selectbox("Status", ("Completed", "Pending", "Shipped", "Returned"))
        ref = st.text_input("Order Ref", placeholder="e.g., #1042")
        if st.form_submit_button("Record Order", use_container_width=True):
          c_sku = sel.split(" | ")[0]
          for p in st.session_state.products:
            if p["sku"] == c_sku:
              if status != "Returned":
                p["stock"] = max(0, int(p["stock"]) - int(qty))
              st.session_state.orders.append({"ref": ref.strip() or f"ORD-{len(st.session_state.orders) + 1001}", "sku": c_sku, "product": p["name"], "channel": p["channel"], "qty": int(qty), "revenue": round(float(p["price"]) * qty, 2), "cogs": round(float(p["cost"]) * qty, 2), "status": status})
              auth_db.save_user_workspace()
              st.rerun()
  with ro:
    with st.container(border=True):
      st.dataframe(pd.DataFrame(st.session_state.orders), use_container_width=True, hide_index=True) if st.session_state.orders else st.info("No orders recorded yet. Log your first sale on the left.")


def render_profit_page(guided: bool = True):
  init_ops_finance_state()
  ui_theme.page_header("💰 Money & Profit Centre", "Real-time Profit & Loss metrics plus a unit pricing & margin simulator.", guided)
  active = list(o for o in st.session_state.orders if o.get("status") != "Returned")
  rev = sum(float(o.get("revenue", 0.0)) for o in active)
  cogs = sum(float(o.get("cogs", 0.0)) for o in active)
  opex = sum(float(e.get("amount", 0.0)) for e in st.session_state.expenses)
  net = rev - cogs - opex
  m1, m2, m3, m4 = st.columns(4)
  m1.metric("Gross Revenue", f"${rev:,.2f}")
  m2.metric("Product COGS", f"${cogs:,.2f}")
  m3.metric("Operating Expenses", f"${opex:,.2f}")
  m4.metric("Net Profit", f"${net:,.2f}", f"{(net / rev * 100) if rev > 0 else 0.0:.1f}% margin")

  st.write("")
  with st.container(border=True):
    st.markdown("#### 🧮 Unit Margin & Pricing Simulator")
    c1, c2 = st.columns(2)
    sp = c1.number_input("Target Retail Price ($)", 1.0, 9999.0, 29.99)
    uc = c1.number_input("Landed Unit Cost ($)", 0.1, 9999.0, 6.50)
    fp = c1.slider("Platform & Payment Fees (%)", 0.0, 40.0, 15.0)
    ap = c1.slider("Target Ad Spend (%)", 0.0, 40.0, 10.0)
    nu = sp - uc - (sp * fp / 100) - (sp * ap / 100)
    c2.metric("Net Profit / Unit", f"${nu:,.2f}", f"{(nu / sp * 100) if sp > 0 else 0.0:.1f}% Net Margin")
    c2.bar_chart(pd.DataFrame({"USD": (max(nu, 0), uc, sp * fp / 100, sp * ap / 100)}, index=("Net Profit", "Unit Cost", "Platform Fees", "Ad Spend")), height=200)


def render_expenses_page(guided: bool = True):
  init_ops_finance_state()
  ui_theme.page_header("🧾 Expense Ledger", "Track marketing, shipping, software, and sample costs with 1-click CSV export.", guided)
  le, re_col = st.columns((1, 2.2))
  with le:
    with st.container(border=True):
      st.markdown("**➕ Log Expense**")
