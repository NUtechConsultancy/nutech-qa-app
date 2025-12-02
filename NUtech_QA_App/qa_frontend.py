# qa_frontend.py

import time
import streamlit as st
from PIL import Image

from qa_engine import run_qa_on_workbook, write_workbook_to_bytes


# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="NUtech QA Automation",
    page_icon="🤖",
    layout="wide",
)

# ---------------- GLOBAL STYLES ----------------
st.markdown(
    """
    <style>
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}

    /* ---- LIGHT FUTURISTIC BACKGROUND ---- */
    .stApp {
        background: linear-gradient(180deg, #f8fafc 0%, #eef2f7 100%);
        color: #0f172a;
        font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    }

    .block-container {
        max-width: 1150px;
        padding-top: 2.6rem;
        padding-bottom: 2.6rem;
    }

/* ---- SMALL STATUS PILL IN HEADER ---- */
.nutech-status-pill {
    display: inline-flex;
    align-items: center;
    gap: 0.4rem;
    padding: 0.25rem 0.7rem;
    border-radius: 999px;
    background: #ecfdf5;
    border: 1px solid #bbf7d0;
    font-size: 0.8rem;
    color: #166534;
}

.nutech-status-dot {
    width: 8px;
    height: 8px;
    border-radius: 999px;
    background: #22c55e;
    box-shadow: 0 0 6px rgba(34, 197, 94, 0.8);
}


/* ---- ENHANCED UPLOAD AREA ---- */
div[data-testid="stFileUploader"] > section {
    background: #f9fafb;
    border-radius: 16px;
    border: 1px solid #e5e7eb;
    box-shadow: 0 8px 20px rgba(15, 23, 42, 0.04);
    transition: border-color 0.12s ease-out, box-shadow 0.12s ease-out, transform 0.08s ease-out;
}

div[data-testid="stFileUploader"] > section:hover {
    border-color: #93c5fd;
    box-shadow:
        0 14px 30px rgba(37, 99, 235, 0.14),
        0 0 0 1px rgba(147, 197, 253, 0.6);
    transform: translateY(-1px);
}


    /* ---- CLEAN, MINIMAL NU LOGO ---- */
    .nutech-logo-wrap {
        width: 58px;
        height: 58px;
        border-radius: 999px;
        padding: 2px;
        background: linear-gradient(135deg, #2563eb, #8b5cf6);
        display: flex;
        align-items: center;
        justify-content: center;

        /* subtle soft glow */
        box-shadow:
            0 4px 12px rgba(59, 130, 246, 0.25),
            0 0 8px rgba(139, 92, 246, 0.18);
    }

    .nutech-logo-inner {
        background: white;
        border-radius: 999px;
        padding: 8px;
        display: flex;
        align-items: center;
        justify-content: center;

        box-shadow: 
            0 2px 6px rgba(0, 0, 0, 0.08),
            0 0 4px rgba(59, 130, 246, 0.15);
    }

    /* ---- FIX NUtech text (remove forced uppercase) ---- */
    .nutech-badge {
        color: #2563eb !important;
        font-size: 0.78rem;
        letter-spacing: 0.12em;
        text-transform: none !important;   /* <- THIS FIXES IT */
    }


        /* ---- TITLES ---- */
        .nutech-title {
            margin: 0;
            font-size: 2rem;
            font-weight: 750;
            letter-spacing: 0.02em;
            color: #0f172a !important;
            text-shadow: 0 0 20px rgba(59, 130, 246, 0.12);
        }

        .nutech-subtitle {
            color: #475569 !important;
            font-size: 0.97rem;
        }

        .nutech-badge {
            color: #2563eb !important;
            font-size: 0.78rem;
            text-transform: uppercase;
            letter-spacing: 0.14em;
        }

        .nutech-tagline {
            color: #3b82f6 !important;
            font-size: 0.9rem;
        }

        /* ---- LABELS WITH BLUE ACCENTS ---- */
        .nutech-label {
            font-weight: 650;
            font-size: 1.08rem;
            color: #0f172a !important;
            border-left: 4px solid #3b82f6;
            padding-left: 0.55rem;
            margin-bottom: 0.4rem;
        }

        .nutech-step-number {
            font-weight: 800;
            color: #2563eb;
            margin-right: 0.35rem;
        }

        /* ---- HELP TEXT ---- */
        .nutech-help {
            font-size: 0.94rem !important;
            color: #4b5563 !important;
            line-height: 1.45;
        }

        /* ---- DIVIDER ---- */
        hr.nutech-divider {
            border: none;
            border-top: 1px solid #d1d5db;
            margin: 1.1rem 0 1.4rem 0;
        }

        /* ---- BUTTON (BLUE FUTURISTIC) ---- */
        div.stButton > button:first-child {
            background: linear-gradient(135deg, #2563eb, #3b82f6);
            color: white;
            border-radius: 999px;
            padding: 0.75rem 1.45rem;
            font-weight: 600;
            font-size: 1rem;
            border: none;
            box-shadow:
                0 10px 25px rgba(37, 99, 235, 0.3),
                0 0 12px rgba(59, 130, 246, 0.45);
            transition: transform 0.1s ease-out, box-shadow 0.1s ease-out;
        }
        div.stButton > button:first-child:hover {
            transform: translateY(-2px) scale(1.03);
            box-shadow:
                0 16px 35px rgba(37, 99, 235, 0.38),
                0 0 18px rgba(59, 130, 246, 0.6);
        }

        /* ---- METRIC BOXES ---- */
        .stMetric {
            background: #ffffff !important;
            border-radius: 14px;
            padding: 0.75rem 0.95rem;
            border: 1px solid #e5e7eb;
            color: #111827 !important;
            box-shadow: 0 6px 12px rgba(15, 23, 42, 0.05);
        }

        /* ---- FOOTER ---- */
        .nutech-footer {
            margin-top: 1.4rem;
            font-size: 0.8rem;
            text-align: right;
            color: #6b7280 !important;
        }

        </style>
        """,
        unsafe_allow_html=True,
    )



# ---------------- HEADER / HERO ----------------
try:
    logo_img = Image.open("nutech_logo.png")
except FileNotFoundError:
    logo_img = None

st.markdown("<div class='nutech-card'>", unsafe_allow_html=True)



st.markdown("<div class='nutech-header'>", unsafe_allow_html=True)
left, right = st.columns([2.4, 2.0])

with left:
    st.markdown("<div class='nutech-header-left'>", unsafe_allow_html=True)
    if logo_img is not None:
        st.markdown("<div class='nutech-logo-wrap'><div class='nutech-logo-inner'>", unsafe_allow_html=True)
        st.image(logo_img, width=42, use_column_width=False)
        st.markdown("</div></div>", unsafe_allow_html=True)
    else:
        st.markdown(
            """
            <div class='nutech-logo-wrap'>
              <div class='nutech-logo-inner'>
                <span style="font-weight:800;font-size:1.15rem;color:#1e3a8a;">NU</span>

              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown(
    """
    <div>
        <p class="nutech-title">NUtech QA Automation</p>
        <p class="nutech-subtitle">
            Make your asset &amp; facilities spreadsheets reliable in three simple steps:
            <strong>Upload</strong> → <strong>Check</strong> → <strong>Download clean data</strong>.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
    )

    st.markdown("</div>", unsafe_allow_html=True)

with right:
    st.markdown(
        """
        <div style="text-align:right;">
            <div class="nutech-badge">NUtech Consultancy</div>
            <div class="nutech-tagline">Automated data QA for real-estate &amp; facilities teams.</div>
            <div style="margin-top:0.4rem;">
                <span class="nutech-status-pill">
                    <span class="nutech-status-dot"></span>
                    <span>Engine ready · v0.1</span>
                </span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.markdown("</div>", unsafe_allow_html=True)  # close header

# ---------------- HOW IT WORKS + WHAT WE CHECK ----------------
info_left, info_right = st.columns([1.4, 1.3])

with info_left:
    st.markdown("<p class='nutech-label'>How this tool works</p>", unsafe_allow_html=True)
    st.markdown(
        """
        <p class='nutech-help' style='margin-bottom:0.4rem;'>
        <span class='nutech-step-number'>Step 1.</span>Upload your existing QA workbook (no template change needed).<br/>
        <span class='nutech-step-number'>Step 2.</span>Choose which checks you want NUtech to run.<br/>
        <span class='nutech-step-number'>Step 3.</span>Download a new workbook with issues clearly flagged.
        </p>
        <p class='nutech-help' style='margin-top:0.4rem;'>
        Your original file is never modified – NUtech creates a separate processed copy.
        </p>
        """,
        unsafe_allow_html=True,
    )

with info_right:
    st.markdown("<p class='nutech-label'>What NUtech checks for you</p>", unsafe_allow_html=True)
    st.markdown(
        """
        <ul class='nutech-help' style="padding-left:1.1rem;margin-top:0.2rem;">
          <li>Duplicate assets (same Make, description and barcode).</li>
          <li>Spaces that appear more than once (Floor + Space combination).</li>
          <li>Optional: inconsistent manufacturer names (e.g. <em>Daikin</em> vs <em>Daikan</em>).</li>
          <li>Optional: simple spelling mistakes in asset descriptions.</li>
        </ul>
        """,
        unsafe_allow_html=True,
    )

st.markdown("<hr class='nutech-divider' />", unsafe_allow_html=True)

# ---------------- STEP 1 – UPLOAD ----------------
st.markdown(
    "<p class='nutech-label'><span class='nutech-step-number'>1.</span>Upload a QA Excel file</p>",
    unsafe_allow_html=True,
)
st.markdown(
    "<p class='nutech-help'>Multi-sheet workbooks are supported. "
    "Typical tabs: <code>Facilities</code>, <code>Floors</code>, "
    "<code>Spaces</code>, <code>Assets</code>, etc.</p>",
    unsafe_allow_html=True,
)

uploaded_file = st.file_uploader(
    "Choose a QA Excel file",
    type="xlsx",
    label_visibility="collapsed",
)

st.markdown("<hr class='nutech-divider' />", unsafe_allow_html=True)

# ---------------- STEP 2 – OPTIONS ----------------
cols = st.columns([1.5, 1.1])

with cols[0]:
    st.markdown(
        "<p class='nutech-label'><span class='nutech-step-number'>2.</span>Choose QA options</p>",
        unsafe_allow_html=True,
    )
    run_manu = st.checkbox(
        "Normalise manufacturer names (fuzzy match)",
        value=False,
        help="Standardises 'Make' values against NUtech's manufacturer dictionary.",
    )
    run_spell = st.checkbox(
        "Spell-check asset descriptions",
        value=False,
        help="Corrects simple spelling mistakes in 'Asset description' text.",
    )

with cols[1]:
    st.markdown(
        """
        <p class='nutech-help' style='margin-top:1.9rem;'>
        For quick checks or live demos, you can leave these off to keep processing instant.<br/>
        Turn them on when you want deeper text QA on larger files.
        </p>
        """,
        unsafe_allow_html=True,
    )

st.markdown("<hr class='nutech-divider' />", unsafe_allow_html=True)

# ---------------- STEP 3 – RUN ----------------
btn_col = st.columns([1, 1, 1])[1]
with btn_col:
    run_now = st.button("🚀 Run QA", use_container_width=True)

st.markdown("</div>", unsafe_allow_html=True)  # close main card


# ---------------- RESULTS ----------------
if run_now:
    if uploaded_file is None:
        st.warning("Please upload a QA Excel file before running the QA engine.")
    else:
        try:
            t0 = time.time()
            with st.spinner("NUtech engine is validating your workbook..."):
                # getvalue() is safer than read() in Streamlit reruns
                file_bytes = uploaded_file.getvalue()
                processed_sheets = run_qa_on_workbook(
                    file_bytes,
                    run_manu=run_manu,
                    run_spell=run_spell,
                )

            st.markdown("")

            st.markdown(
                """
                <div style="margin-top:1.5rem;">
                    <h3 style="font-size:1.18rem;font-weight:650;
                               background:linear-gradient(120deg,#a5b4fc,#22d3ee);
                               -webkit-background-clip:text;color:transparent;margin-bottom:0.35rem;">
                        ✅ QA processing complete
                    </h3>
                    <p style="font-size:0.9rem;color:#4b5563;margin-top:0;">
                        Below is a high-level summary of what NUtech found in your workbook.
                        Full details are included in the downloaded file.
                    </p>
                </div>
                """,
                unsafe_allow_html=True,
            )

            total_sheets = len(processed_sheets)
            total_rows = sum(len(df) for df in processed_sheets.values())
            total_duplicates = 0
            for df in processed_sheets.values():
                if "Duplicate_Flag" in df.columns:
                    total_duplicates += int(df["Duplicate_Flag"].sum())

            m1, m2, m3 = st.columns(3)
            m1.metric("Sheets processed", total_sheets)
            m2.metric("Rows checked", total_rows)
            m3.metric("Rows flagged as potential duplicates", total_duplicates)

            with st.expander("See sheet names processed"):
                st.write(", ".join(processed_sheets.keys()) or "No sheets found.")

            output_bytes = write_workbook_to_bytes(processed_sheets)
            elapsed = time.time() - t0

            st.success(f"NUtech QA finished in {elapsed:.2f} seconds.")

            st.download_button(
                "⬇️ Download processed QA workbook",
                data=output_bytes,
                file_name="QA_Processed_Output.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
        except Exception as e:
            st.error(f"❌ An error occurred while running the QA engine: {e}")

st.markdown(
    "<div class='nutech-footer'>NUtech QA Engine · v0.1 · Built for real-estate &amp; facilities data</div>",
    unsafe_allow_html=True,
)
