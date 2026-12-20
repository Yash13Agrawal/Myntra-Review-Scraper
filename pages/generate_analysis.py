import os
import pandas as pd
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

from src.cloud_io import MongoIO
from src.constants import SESSION_PRODUCT_KEY
from src.data_report.generate_data_report import DashboardGenerator
from src.ui_theme import inject_theme
from src.utils import fetch_product_names_from_cloud

SAMPLE_CSV_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "data.csv",
)
SAMPLE_LABEL = "Sample Dataset (Titan Watches — data.csv)"

st.set_page_config(
    page_title="Review Analytics · Myntra Review Studio",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_theme()

st.markdown(
    """
    <div class="mrs-hero">
        <span class="mrs-pill">Analytics Dashboard</span>
        <h1>Price &amp; Sentiment Breakdown</h1>
        <p>Compare average prices, overall ratings, star distributions, and standout customer feedback across scraped products.</p>
    </div>
    """,
    unsafe_allow_html=True,
)


def load_sample_data() -> pd.DataFrame | None:
    if os.path.exists(SAMPLE_CSV_PATH):
        return pd.read_csv(SAMPLE_CSV_PATH)
    return None


def render_analysis(review_data: pd.DataFrame, source_label: str) -> None:
    if review_data is None or review_data.empty:
        st.warning("No review rows available for this selection.")
        return

    dashboard = DashboardGenerator(review_data)
    dashboard.display_general_info()
    dashboard.display_product_sections()

    st.markdown("---")
    with st.expander("View Raw Review Table & Download CSV"):
        st.dataframe(review_data, use_container_width=True)
        safe_name = source_label.lower().replace(" ", "_").replace("(", "").replace(")", "")
        st.download_button(
            "Download CSV",
            data=review_data.to_csv(index=False).encode("utf-8"),
            file_name=f"{safe_name}.csv",
            mime="text/csv",
        )


mongo_error = None
product_names = []
try:
    product_names = fetch_product_names_from_cloud()
except Exception as exc:
    mongo_error = str(exc)

options = []
if product_names:
    options.extend(sorted(set(product_names)))
if os.path.exists(SAMPLE_CSV_PATH):
    options.append(SAMPLE_LABEL)

with st.sidebar:
    st.markdown("### 📊 Data Source")
    if mongo_error:
        st.warning(
            "MongoDB Atlas isn't reachable right now — showing the local sample dataset so you can still explore the dashboard.",
            icon="⚠️",
        )
    elif product_names:
        st.success(f"Connected to MongoDB ({len(product_names)} product collection(s))", icon="✅")
    else:
        st.info("No MongoDB collections yet. Using the sample dataset or scrape a product first.")

default_product = st.session_state.get(SESSION_PRODUCT_KEY)
default_index = 0
if default_product in options:
    default_index = options.index(default_product)

if not options:
    st.warning("No MongoDB collections or local `data.csv` found. Scrape a product first from the main page.")
else:
    selected_source = st.selectbox(
        "Choose a product dataset to analyze",
        options=options,
        index=default_index,
    )

    if selected_source == SAMPLE_LABEL:
        data = load_sample_data()
        st.caption("Showing built-in sample dataset (`data.csv`) — connect MongoDB Atlas to analyze live scraped collections.")
        render_analysis(data, "sample_myntra_reviews")
    else:
        try:
            mongo_con = MongoIO()
            data = mongo_con.get_reviews(product_name=selected_source)
            st.caption("Showing previously saved reviews from MongoDB Atlas.")
            render_analysis(data, selected_source)
        except Exception as exc:
            st.error(f"Could not load reviews for '{selected_source}' from MongoDB: {exc}")
