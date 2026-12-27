import streamlit as st
from supabase import Client, create_client

def get_supabase():
  try:
    raw_url = str(st.secrets.get("SUPABASE_URL", "")).strip()
    key = str(st.secrets.get("SUPABASE_KEY", "")).strip()
    if not raw_url or not key:
      return None
    # Automatically strip /rest/v1 or any trailing path so only base URL remains
    if "/rest/" in raw_url:
      raw_url = raw_url.split("/rest/")[0]
    raw_url = raw_url.rstrip("/")
    if not raw_url.startswith("http"):
      raw_url = f"https://{raw_url}"
    return create_client(raw_url, key)
  except Exception as e:
    st.error(f"Supabase config error: {e}")
    return None

def load_user_workspace(sb: Client, user_id: str):
  try:
    res = sb.table("user_data").select("*").eq("user_id", user_id).execute()
    if res.data:
      row = res.data[0]
      prof = row.get("profile") or {}
      st.session_state.profile = {
          "name": prof.get("name", ""),
          "niche": prof.get("niche", ""),
          "channels": prof.get("channels", ["Shopify", "Amazon"]),
          "audience": prof.get("audience", ""),
      }
      if prof.get("user_plan"):
        st.session_state.user_plan = prof["user_plan"]
      st.session_state.products = row.get("products") or list()
      st.session_state.orders = row.get("orders") or list()
      st.session_state.expenses = row.get("expenses") or list()
    else:
      sb.table("user_data").insert({"user_id": user_id}).execute()
  except Exception as e:
    st.warning(f"Database sync notice: {e}")

def save_user_workspace():
  sb = get_supabase()
  user = st.session_state.get("auth_user")
  if not sb or not user:
    return
  try:
    prof_to_save = dict(st.session_state.get("profile", {}))
    prof_to_save["user_plan"] = st.session_state.get(
        "user_plan", "Starter (Free)"
    )
    sb.table("user_data").upsert({
        "user_id": user.id,
        "profile": prof_to_save,
        "products": st.session_state.get("products", list()),
        "orders": st.session_state.get("orders", list()),
        "expenses": st.session_state.get("expenses", list()),
    }).execute()
  except Exception:
    pass

def render_auth_gate() -> bool:
  sb = get_supabase()
  if not sb:
    return True

  if "auth_user" not in st.session_state:
    st.session_state.auth_user = None

  if st.session_state.auth_user:
    return True

  _, center, _ = st.columns((1, 1.4, 1))
  with center:
    st.markdown("## 💠 Welcome to CommerceOS")
    st.caption(
        "Sign in to access your private multi-channel business workspace."
    )
    t_in, t_up = st.tabs(("🔐 Sign In", "✨ Create Account"))

    with t_in:
      with st.form("login_form"):
        email = st.text_input("Email")
        pw = st.text_input("Password", type="password")
        if st.form_submit_button("Sign In", use_container_width=True):
          try:
            res = sb.auth.sign_in_with_password(
                {"email": email.strip(), "password": pw}
            )
            st.session_state.auth_user = res.user
            load_user_workspace(sb, res.user.id)
            st.rerun()
          except Exception as e:
            st.error(f"Login failed: {e}")

    with t_up:
      with st.form("signup_form"):
        new_email = st.text_input("Email Address")
        new_pw = st.text_input(
            "Choose Password (min 6 chars)", type="password"
        )
        if st.form_submit_button(
            "Create Free Account", use_container_width=True
        ):
          try:
            res = sb.auth.sign_up(
                {"email": new_email.strip(), "password": new_pw}
            )
            if res.user:
              st.success(
                  "Account created! Switch to Sign In to enter your workspace."
              )
          except Exception as e:
            st.error(f"Sign up error: {e}")
  return False
