import auth_db
import pandas as pd
import streamlit as st
import ui_theme


def _normalize_records(raw, kind: str) -> list:
  if raw is None:
    return list()
  if isinstance(raw, pd.DataFrame):
    records = raw.to_dict(orient="records")
  elif isinstance(raw, list):
    records = list(raw)
  else:
    return list()

  cleaned = list()
  for r in records:
    if not isinstance(r, dict):
      continue
    if kind == "expenses":
      desc = str(r.get("description") or r.get("Notes") or r.get("Description") or "Expense").strip()
      cat = str(r.get("category") or r.get("Category") or "Other").strip()
      try:
        amt = float(r.get("amount") if r.get("amount") is not None else r.get("Amount", 0.0))
      except (TypeError, ValueError):
        amt = 0.0
      cleaned.append({"description": desc, "category": cat, "amount": amt})
    else:
      cleaned.append(r)
  return cleaned


def init_ops_finance_state():
  st.session_state.products = _normalize_records(st.session_state.get("products"), "products")
  st.session_state.orders = _normalize_records(st.session_state.get("orders"), "orders")
  st.session_state.expenses = _normalize_records(st.session_state.get("expenses"), "expenses")
  if "editing_sku" not in st.session_state:
    st.session_state.editing_sku = None
  if "confirm_delete_sku" not in st.session_state:
    st.session_state.confirm_delete_sku = None


def render_products_page(guided: bool = True):
  init_ops_finance_state()
  ui_theme.page_header("📦 Products & Inventory Catalog", "Add physical or digital SKUs, monitor stock, and update prices or costs via the ⋮ menu.", guided)

  left_form, right_table = st.columns((1, 2.2))

  with left_form:
    with st.container(border=True):
      st.markdown("**➕ Add Product / SKU**")
      with st.form("add_product_form", clear_on_submit=True):
        sku = st.text_input("SKU / Part ID", placeholder="e.g., PL-001")
        name = st.text_input("Product Name", placeholder="e.g., Bamboo Travel Bowl")
        channel = st.selectbox("Primary Channel", ("Shopify", "Amazon", "Etsy", "eBay", "WooCommerce", "Social"))
        c1, c2 = st.columns(2)
        price = c1.number_input("Price ($)", min_value=0.0, value=29.99, step=0.50)
        cost = c2.number_input("Unit Cost ($)", min_value=0.0, value=6.50, step=0.25)
        stock = st.number_input("Stock On Hand", min_value=0, value=100, step=1)

        if st.form_submit_button("Save SKU", use_container_width=True):
          if not sku.strip() or not name.strip():
            st.warning("Enter both a SKU and Product Name.")
          elif any(p["sku"] == sku.strip() for p in st.session_state.products):
            st.error("That SKU already exists.")
          else:
            margin = ((price - cost) / price * 100) if price > 0 else 0.0
            st.session_state.products.append({
                "sku": sku.strip(),
                "name": name.strip(),
                "channel": channel,
                "price": float(price),
                "cost": float(cost),
                "margin": round(margin, 1),
                "stock": int(stock),
            })
            auth_db.save_user_workspace()
            st.rerun()

  with right_table:
    if not st.session_state.products:
      with st.container(border=True):
        st.info("No products in your catalog yet. Use the form on the left to add your first SKU.")
      return

    with st.container(border=True):
      h1, h2, h3, h4, h5, h6, h7 = st.columns((1.1, 2.2, 1.1, 1.0, 1.0, 1.0, 0.6))
      h1.markdown("**SKU**")
      h2.markdown("**Product & Stock**")
      h3.markdown("**Channel**")
      h4.markdown("**Price**")
      h5.markdown("**Cost**")
      h6.markdown("**Margin**")
      h7.markdown("**⋮**")
      st.divider()

      for idx, item in enumerate(st.session_state.products):
        r1, r2, r3, r4, r5, r6, r7 = st.columns((1.1, 2.2, 1.1, 1.0, 1.0, 1.0, 0.6))
        r1.write(item["sku"])
        badge = " ⚠️" if int(item.get("stock", 0)) <= 15 else ""
        r2.write(f"{item['name']} ({item['stock']}{badge})")
        r3.write(item["channel"])
        r4.write(f"${float(item['price']):,.2f}")
        r5.write(f"${float(item['cost']):,.2f}")
        r6.write(f"{float(item['margin']):.1f}%")

        with r7.popover("⋮"):
          if st.button("✏️ Edit", key=f"ed_{item['sku']}", use_container_width=True):
            st.session_state.editing_sku = item["sku"]
            st.session_state.confirm_delete_sku = None
            st.rerun()
          if st.button("🗑️ Delete", key=f"dl_{item['sku']}", use_container_width=True):
            st.session_state.confirm_delete_sku = item["sku"]
            st.session_state.editing_sku = None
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
            new_name = ec1.text_input("Name", value=item["name"], key=f"en_{idx}")
            new_price = ec2.number_input("Price ($)", min_value=0.0, value=float(item["price"]), step=0.50, key=f"ep_{idx}")
            new_cost = ec3.number_input("Cost ($)", min_value=0.0, value=float(item["cost"]), step=0.25, key=f"ec_{idx}")
            ec4, ec5, ec6 = st.columns(3)
            ch_opts = ("Shopify", "Amazon", "Etsy", "eBay", "WooCommerce", "Social")
            ch_idx = ch_opts.index(item["channel"]) if item["channel"] in ch_opts else 0
            new_ch = ec4.selectbox("Channel", ch_opts, index=ch_idx, key=f"ech_{idx}")
            new_stock = ec5.number_input("Stock", min_value=0, value=int(item["stock"]), step=1, key=f"es_{idx}")
            prev_m = ((new_price - new_cost) / new_price * 100) if new_price > 0 else 0.0
            ec6.metric("Updated Margin", f"{prev_m:.1f}%")

            b1, b2, _ = st.columns((1, 1, 2))
            if b1.button("💾 Save", key=f"sv_{idx}", use_container_width=True):
              st.session_state.products[idx]["name"] = new_name.strip() or item["name"]
              st.session_state.products[idx]["channel"] = new_ch
              st.session_state.products[idx]["price"] = float(new_price)
              st.session_state.products[idx]["cost"] = float(new_cost)
              st.session_state.products[idx]["stock"] = int(new_stock)
              st.session_state.products[idx]["margin"] = round(prev_m, 1)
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

  left_ord, right_ord = st.columns((1, 2.2))
  with left_ord:
    with st.container(border=True):
      st.markdown("**➕ Log Customer Order**")
      with st.form("record_order_form", clear_on_submit=True):
        sku_opts = tuple(f"{p['sku']} | {p['name']}" for p in st.session_state.products)
        sel = st.selectbox("Product Sold", sku_opts)
        qty = st.number_input("Units Sold", min_value=1, value=1, step=1)
        status = st.selectbox("Status", ("Completed", "Pending", "Shipped", "Returned"))
        ref = st.text_input("Order Ref", placeholder="e.g., #1042")

        if st.form_submit_button("Record Order", use_container_width=True):
          chosen_sku = sel.split(" | ")[0]
          for p in st.session_state.products:
            if p["sku"] == chosen_sku:
              rev = round(float(p["price"]) * qty, 2)
              cogs = round(float(p["cost"]) * qty, 2)
              if status != "Returned":
                p["stock"] = max(0, int(p["stock"]) - int(qty))
              st.session_state.orders.append({
                  "ref": ref.strip() or f"ORD-{len(st.session_state.orders) + 1001}",
                  "sku": chosen_sku,
                  "product": p["name"],
                  "channel": p["channel"],
                  "qty": int(qty),
                  "revenue": rev,
                  "cogs": cogs,
                  "status": status,
              })
              auth_db.save_user_workspace()
              st.rerun()

  with right_ord:
    with st.container(border=True):
      if st.session_state.orders:
        st.dataframe(pd.DataFrame(st.session_state.orders), use_container_width=True, hide_index=True)
      else:
        st.info("No orders recorded yet. Log your first sale on the left.")


def render_profit_page(guided: bool = True):
  init_ops_finance_state()
  ui_theme.page_header("💰 Money & Profit Centre", "Real-time Profit & Loss metrics plus a unit pricing & margin simulator.", guided)

  active = list(o for o in st.session_state.orders if o.get("status") != "Returned")
  rev = sum(float(o.get("revenue", 0.0)) for o in active)
  cogs = sum(float(o.get("cogs", 0.0)) for o in active)
  opex = sum(float(e.get("amount", 0.0)) for e in st.session_state.expenses)
  net = rev - cogs - opex
  margin = (net / rev * 100) if rev > 0 else 0.0

  m1, m2, m3, m4 = st.columns(4)
