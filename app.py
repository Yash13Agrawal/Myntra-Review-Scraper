import logging
import os
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

from src.cloud_io import MongoIO
from src.constants import SESSION_PRODUCT_KEY
from src.scrapper.scrape import ScrapeReviews, ScrapeStopped
from src.ui_theme import inject_theme

st.set_page_config(
    page_title="Myntra Review Studio",
    page_icon="🛍️",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_theme()

if "data" not in st.session_state:
    st.session_state["data"] = False

st.markdown(
    """
    <div class="mrs-hero">
        <span class="mrs-pill">Selenium · MongoDB Atlas · Plotly</span>
        <h1>Myntra Review Studio</h1>
        <p>Collect live product prices, ratings, and customer reviews from Myntra, archive them in MongoDB Atlas, and compare sentiment &amp; pricing trends in one clean dashboard.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.markdown("### 🛍️ Quick Tips")
    st.caption(
        "Open **generate analysis** in the sidebar to explore previously saved reviews."
    )
    has_mongo = bool(os.getenv("MONGO_DB_URL") or os.getenv("MONGODB_URL"))
    if has_mongo:
        st.success("MongoDB URI detected in `.env`", icon="✅")
    else:
        st.warning("No MongoDB URI found. Scraped reviews can still be downloaded as CSV.", icon="⚠️")

left_col, right_col = st.columns([1.25, 1], gap="large")

with left_col:
    st.markdown(
        '<div class="mrs-card"><h3>Search &amp; Scrape Products</h3>'
        '<p style="margin:0;color:#6B7280;font-size:0.9rem;">Enter a product keyword like '
        '<b>titan watch</b>, <b>sneakers</b>, or <b>kurta</b> to fetch live reviews.</p></div>',
        unsafe_allow_html=True,
    )

    product = st.text_input(
        "Product keyword",
        placeholder="e.g. titan watch, men sneakers, cotton kurta",
        value=st.session_state.get(SESSION_PRODUCT_KEY, ""),
    ).strip()
    no_of_products = st.number_input(
        "Number of products to fetch",
        min_value=1,
        max_value=10,
        value=2,
        step=1,
        help="Fewer products finish faster and reduce rate-limiting.",
    )
    st.session_state[SESSION_PRODUCT_KEY] = product

    scrape_clicked = st.button("Scrape Reviews", type="primary", use_container_width=True)

with right_col:
    st.markdown(
        """
        <div class="mrs-card">
            <h3>How It Works</h3>
            <div class="mrs-step">
                <span class="mrs-step-num">1</span>
                <span><b>Search Myntra:</b> Headless Chrome (Selenium) opens matching product pages and scrolls through customer reviews.</span>
            </div>
            <div class="mrs-step">
                <span class="mrs-step-num">2</span>
                <span><b>Store in MongoDB:</b> Clean review tables are saved to your <code>myntra-reviews</code> database so you don't re-scrape the same items.</span>
            </div>
            <div class="mrs-step">
                <span class="mrs-step-num">3</span>
                <span><b>Compare Visually:</b> Open <b>generate analysis</b> in the sidebar for price charts, rating distributions, and top positive vs. critical quotes.</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

if scrape_clicked:
    if not product:
        st.error("Please enter a product keyword before scraping.")
    else:
        scrapped_data = None
        scrapper = None
        with st.spinner(f"Scraping up to {int(no_of_products)} product(s) for '{product}'…"):
            try:
                scrapper = ScrapeReviews(
                    product_name=product,
                    no_of_products=int(no_of_products),
                )
                scrapped_data = scrapper.get_review_data()
            except ScrapeStopped as exc:
                st.warning(str(exc))
            except Exception:
                if scrapper is None:
                    logging.getLogger(__name__).exception("Could not start the review browser.")
                    st.error("The browser could not start. See the deployment logs for details.")
                else:
                    st.error(f"Collection failed during {scrapper.report.stage.lower()}. See the deployment logs for details.")

        if scrapped_data is None:
            if scrapper is not None:
                with st.expander("Search diagnostics", expanded=True):
                    st.text(scrapper.report.summary())
            st.caption("Open **generate analysis** to explore previously saved reviews.")

        if scrapped_data is not None and not scrapped_data.empty:
            st.session_state["data"] = True
            st.session_state["last_scraped_df"] = scrapped_data

            st.success(f"Collected {len(scrapped_data)} review(s) for **{product}**!")

            try:
                mongoio = MongoIO()
                mongoio.store_reviews(product_name=product, reviews=scrapped_data)
                st.info("Saved reviews to MongoDB Atlas. Open **generate analysis** to view charts.")
            except Exception as exc:
                st.warning(
                    f"Reviews were scraped, but saving to MongoDB failed ({exc}). "
                    "You can download them as CSV below."
                )

            st.dataframe(scrapped_data, use_container_width=True)
            st.download_button(
                "Download Scraped Reviews (CSV)",
                data=scrapped_data.to_csv(index=False).encode("utf-8"),
                file_name=f"{product.replace(' ', '_')}_reviews.csv",
                mime="text/csv",
            )
        elif scrapped_data is not None:
            st.warning("No reviews were returned for that search. Try a different keyword.")
elif "last_scraped_df" in st.session_state:
    st.markdown("#### Latest Scraped Preview")
    st.dataframe(st.session_state["last_scraped_df"], use_container_width=True)
