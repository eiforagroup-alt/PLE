import time
import streamlit as st
from google import genai
from google.genai import types


def generate_3_scripts(api_key, product_name, benefit, audience, presenter_desc, voice_style):
  client = genai.Client(api_key=api_key)
  prompt = f"""
  Create 3 distinct, high-converting 15-second UGC video ad scripts for:
  Product: {product_name} | Benefit: {benefit} | Audience: {audience}
  Presenter: {presenter_desc} | Voice: {voice_style}

  Format strictly with '---' between the 3 options so each option is clearly separated:
  OPTION 1: [Angle Name]
  Hook (0-3s): ...
  Spoken Voiceover (Exact words): ...
  Visual Action: ...
  ---
  OPTION 2: [Angle Name]
  Hook (0-3s): ...
  Spoken Voiceover (Exact words): ...
  Visual Action: ...
  ---
  OPTION 3: [Angle Name]
  Hook (0-3s): ...
  Spoken Voiceover (Exact words): ...
  Visual Action: ...
  """
  for m in ("gemini-3.5-flash-lite", "gemini-2.5-flash-lite"):
    try:
      return client.models.generate_content(model=m, contents=prompt).text
    except Exception:
      time.sleep(1)
  raise RuntimeError("AI text engine busy—try again in a few seconds.")


def render_video_studio(api_key):
  st.subheader("🎬 AI Presenter & Product Video Ad Studio")
  st.caption(
      "Upload your product photo, customize your AI presenter & voice, pick"
      " from 3 generated scripts, and render your video."
  )

  if "video_scripts" not in st.session_state:
    st.session_state.video_scripts = list()
  if "selected_script" not in st.session_state:
    st.session_state.selected_script = ""

  # --- STEP 1: PRODUCT UPLOAD & PRESENTER DESIGNER ---
  col_prod, col_pres = st.columns((1, 1.3))

  with col_prod:
    st.markdown("#### 1️⃣ Product & Offer")
    prod_img = st.file_uploader(
        "Upload Product Photo (PNG/JPG)", type=("png", "jpg", "jpeg", "webp")
    )
    if prod_img:
      st.image(prod_img, caption="Product Reference Image", width=220)
    prod_name = st.text_input("Product Name", placeholder="e.g., GlowMist Portable Humidifier")
    prod_fix = st.text_input("Core Benefit / Fix", placeholder="e.g., Eliminates dry office skin in 60 seconds")
    prod_aud = st.text_input("Target Buyer", placeholder="e.g., Remote workers & skincare lovers")

  with col_pres:
    st.markdown("#### 2️⃣ AI Presenter & Realistic Voice")
    p1, p2 = st.columns(2)
    gender_age = p1.selectbox(
        "Gender & Age",
        ("Woman, mid-20s", "Man, late-20s", "Woman, mid-30s", "Man, late-30s", "Woman, 40s"),
    )
    skin_tone = p1.selectbox(
        "Skin Tone",
        ("Deep rich brown", "Warm caramel / medium-deep", "Olive / tan", "Light / fair", "Warm beige"),
    )
    hair_style = p1.text_input(
        "Hair Style & Color", value="Shoulder-length dark curly hair"
    )
    outfit_env = p2.text_input(
        "Outfit & Setting", value="Casual neutral sweater in a bright modern bedroom"
    )
    voice_tone = p2.selectbox(
        "Realistic Voice Style",
        (
            "Warm, natural conversational UGC (Female)",
            "Confident, energetic creator (Male)",
            "Calm, trustworthy product reviewer (Female)",
            "Upbeat, friendly storytelling (Male)",
        ),
    )
    aspect = p2.selectbox("Video Aspect Ratio", ("9:16", "16:9"))

  presenter_summary = (
      f"{gender_age}, {skin_tone} skin tone, {hair_style}, wearing/in {outfit_env}"
  )

  # --- STEP 2: GENERATE 3 SCRIPTS ---
  st.divider()
  st.markdown("#### 3️⃣ Generate & Select Your Script")
  if st.button("✨ Generate 3 Video Script Options", use_container_width=True):
    if not api_key or not prod_name:
      st.warning("Paste your Google AI Studio key in the sidebar and enter a Product Name first.")
    else:
      with st.spinner("Writing 3 high-converting scripts..."):
        raw = generate_3_scripts(
            api_key, prod_name, prod_fix, prod_aud, presenter_summary, voice_tone
        )
        parts = tuple(p.strip() for p in raw.split("---") if p.strip())
        st.session_state.video_scripts = parts
        if parts:
          st.session_state.selected_script = parts[0]

  if st.session_state.video_scripts:
    sc_cols = st.columns(len(st.session_state.video_scripts))
    for idx, script_txt in enumerate(st.session_state.video_scripts):
      with sc_cols[idx]:
        st.info(script_txt)
        if st.button(f"✅ Select Option {idx + 1}", key=f"sel_sc_{idx}", use_container_width=True):
          st.session_state.selected_script = script_txt

  # --- STEP 3: EDIT FINAL SCRIPT & RENDER VIDEO ---
  st.divider()
  st.markdown("#### 4️⃣ Render Final Video")
  final_script = st.text_area(
      "Selected Script (You can tweak any words before rendering):",
      value=st.session_state.selected_script,
      height=130,
  )

  master_video_prompt = (
      f"Photorealistic UGC smartphone commercial video. Presenter: {presenter_summary}. "
      f"The presenter is holding and demonstrating {prod_name} ({prod_fix}) naturally to the camera. "
      f"Voiceover / Lip-sync ({voice_tone}): {final_script} "
      "Natural studio-lit home lighting, crisp focus on product label, authentic hand movements, 4K realistic skin texture."
  )

  with st.expander("📋 View Master AI Video & Voice Prompt (For External Free Trials)"):
    st.code(master_video_prompt)

  st.info(
      "💳 **Billing Note:** Direct MP4 rendering inside this app uses Google's"
      " **Veo Video API** (~$0.80–$3.20/clip), which requires a paid billing"
      " account linked to your Google AI Studio key. If you are on the $0 free"
      " tier, copy the Master Prompt above into free trials like Kling or CapCut."
  )

  if st.button("🎬 Render Video Now (Google Veo Engine)", use_container_width=True):
    if not api_key:
      st.error("Paste your Google AI Studio key in the sidebar first.")
    elif not final_script.strip():
      st.warning("Generate and select a script option first.")
    else:
      with st.spinner("Rendering video via Google Veo (this takes 45–90 seconds)..."):
        try:
          client = genai.Client(api_key=api_key)
          video_cfg = types.GenerateVideosConfig(
              aspect_ratio=aspect,
              person_generation="allow_adult",
          )
          if prod_img:
            img_obj = types.Image(
                image_bytes=prod_img.getvalue(),
                mime_type=prod_img.type,
            )
            op = client.models.generate_videos(
                model="veo-2.0-generate-001",
                prompt=master_video_prompt,
                image=img_obj,
                config=video_cfg,
            )
          else:
            op = client.models.generate_videos(
                model="veo-2.0-generate-001",
                prompt=master_video_prompt,
                config=video_cfg,
            )

          while not op.done:
            time.sleep(8)
            op = client.operations.get(op)

          if op.response and op.response.generated_videos:
            vid = op.response.generated_videos[0]
            vid_bytes = client.files.download(file=vid.video)
            st.success("🎉 Video Rendered!")
            st.video(vid_bytes)
            st.download_button(
                "⬇️ Download MP4 Video",
                data=vid_bytes,
                file_name=f"{prod_name.replace(' ', '_')}_ad.mp4",
                mime="video/mp4",
                use_container_width=True,
            )
          else:
            st.error("Video generation returned no file—check your Google Cloud Veo quota/billing.")
        except Exception as e:
          st.error(
              f"Veo Render Notice: {e}\n\n(If you see a quota/billing error, your"
              " Google AI key is still on the $0 text-only tier. Enable billing in"
              " Google AI Studio to unlock direct MP4 rendering, or use the Master"
              " Prompt above in free video tools.)"
          )
