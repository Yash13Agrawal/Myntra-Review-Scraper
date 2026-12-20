import html
import pandas as pd
import plotly.express as px
import streamlit as st

BRAND_PALETTE = ["#FF3F6C", "#4F46E5", "#10B981", "#F59E0B", "#0EA5E9", "#8B5CF6"]


def _clean_price(value) -> float:
    if pd.isna(value):
        return float("nan")
    text = str(value).replace("₹", "").replace(",", "").replace("Rs.", "").strip()
    try:
        return float(text)
    except ValueError:
        return float("nan")


def _short_name(name: str, limit: int = 34) -> str:
    cleaned = str(name).replace(" | Myntra", "").replace("Buy ", "").strip()
    return cleaned if len(cleaned) <= limit else cleaned[: limit - 1] + "…"


class DashboardGenerator:
    def __init__(self, data: pd.DataFrame):
        self.data = data.copy()
        self.data["Over_All_Rating"] = pd.to_numeric(self.data["Over_All_Rating"], errors="coerce")
        self.data["Price"] = self.data["Price"].apply(_clean_price)
        self.data["Rating"] = pd.to_numeric(self.data["Rating"], errors="coerce")
        self.data["Short_Name"] = self.data["Product Name"].apply(_short_name)

    def _render_kpi(self, col, label: str, value: str) -> None:
        with col:
            st.markdown(
                f"""
                <div class="mrs-kpi">
                    <div class="mrs-kpi-label">{html.escape(label)}</div>
                    <div class="mrs-kpi-value">{html.escape(value)}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    def display_general_info(self) -> None:
        n_products = int(self.data["Product Name"].nunique())
        n_reviews = int(len(self.data))
        avg_rating = self.data["Rating"].mean()
        avg_price = self.data["Price"].mean()

        k1, k2, k3, k4 = st.columns(4, gap="medium")
        self._render_kpi(k1, "Products Compared", str(n_products))
        self._render_kpi(k2, "Total Reviews", f"{n_reviews:,}")
        self._render_kpi(k3, "Average Rating", f"★ {avg_rating:.2f}" if pd.notna(avg_rating) else "N/A")
        self._render_kpi(k4, "Average Price", f"₹{avg_price:,.0f}" if pd.notna(avg_price) else "N/A")

        st.markdown("### Overview Comparison")
        chart_left, chart_right = st.columns(2, gap="large")

        with chart_left:
            avg_prices = (
                self.data.groupby("Short_Name", as_index=False)["Price"]
                .mean()
                .dropna()
                .sort_values("Price", ascending=False)
            )
            if not avg_prices.empty:
                fig_price = px.bar(
                    avg_prices,
                    x="Short_Name",
                    y="Price",
                    color="Short_Name",
                    title="Average Price by Product (₹)",
                    color_discrete_sequence=BRAND_PALETTE,
                )
                fig_price.update_layout(
                    showlegend=False,
                    plot_bgcolor="rgba(0,0,0,0)",
                    paper_bgcolor="#FFFFFF",
                    margin=dict(l=20, r=20, t=50, b=30),
                    xaxis_title="",
                    yaxis_title="Price (₹)",
                    height=330,
                )
                st.plotly_chart(fig_price, use_container_width=True)
            else:
                st.info("No numeric price data available.")

        with chart_right:
            product_ratings = (
                self.data.groupby("Short_Name", as_index=False)["Over_All_Rating"]
                .mean()
                .dropna()
                .sort_values("Over_All_Rating", ascending=False)
            )
            if not product_ratings.empty:
                fig_rating = px.bar(
                    product_ratings,
                    x="Short_Name",
                    y="Over_All_Rating",
                    color="Short_Name",
                    title="Overall Rating by Product (out of 5)",
                    color_discrete_sequence=BRAND_PALETTE,
                )
                fig_rating.update_layout(
                    showlegend=False,
                    plot_bgcolor="rgba(0,0,0,0)",
                    paper_bgcolor="#FFFFFF",
                    margin=dict(l=20, r=20, t=50, b=30),
                    xaxis_title="",
                    yaxis_title="Rating (★)",
                    yaxis=dict(range=[0, 5.3]),
                    height=330,
                )
                st.plotly_chart(fig_rating, use_container_width=True)
            else:
                st.info("No overall rating data available.")

    def _render_review_card(self, row, positive: bool) -> None:
        raw_comment = row.get("Comment", "")
        comment = raw_comment.strip() if isinstance(raw_comment, str) and raw_comment.strip() else "No comment provided."
        if len(comment) > 420:
            comment = comment[:417].rstrip() + "…"
        reviewer = html.escape(str(row.get("Name", "Myntra Customer") or "Myntra Customer"))
        date_val = html.escape(str(row.get("Date", "") or ""))
        rating = row.get("Rating", "")
        rating_str = f"{rating:.1f}" if pd.notna(rating) else "N/A"
        card_cls = "mrs-review-pos" if positive else "mrs-review-neg"
        badge_cls = "mrs-badge-pos" if positive else "mrs-badge-neg"
        date_html = f" &middot; {date_val}" if date_val else ""

        st.markdown(
            f"""
            <div class="mrs-review {card_cls}">
                <div class="mrs-review-meta">
                    <span>{reviewer}{date_html}</span>
                    <span class="{badge_cls}">★ {rating_str}</span>
                </div>
                <div>{html.escape(comment)}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    def display_product_sections(self) -> None:
        st.markdown("### Detailed Product Breakdown")

        for product_name in self.data["Product Name"].unique():
            product_data = self.data[self.data["Product Name"] == product_name]
            avg_price = product_data["Price"].mean()
            avg_rating = product_data["Over_All_Rating"].mean()
            review_count = len(product_data)

            price_tag = f"₹{avg_price:,.0f}" if pd.notna(avg_price) else "Price N/A"
            rating_tag = f"★ {avg_rating:.2f}" if pd.notna(avg_rating) else "Rating N/A"
            title_safe = html.escape(str(product_name).replace(" | Myntra", "").strip())

            st.markdown(
                f"""
                <div class="mrs-product-header">
                    <h3>{title_safe}</h3>
                    <div class="mrs-product-tags">
                        <span class="mrs-tag">{html.escape(price_tag)}</span>
                        <span class="mrs-tag">{html.escape(rating_tag)}</span>
                        <span class="mrs-tag">{review_count} review(s)</span>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            rev_col1, rev_col2 = st.columns(2, gap="large")
            with rev_col1:
                st.markdown("**Top Positive Reviews (★ ≥ 4.0)**")
                positive_reviews = product_data[product_data["Rating"] >= 4.0].nlargest(4, "Rating")
                if not positive_reviews.empty:
                    for _, row in positive_reviews.iterrows():
                        self._render_review_card(row, positive=True)
                else:
                    st.caption("No positive reviews (4.0★ or higher) found.")

            with rev_col2:
                st.markdown("**Critical Reviews (★ ≤ 3.0)**")
                negative_reviews = product_data[product_data["Rating"] <= 3.0].nsmallest(4, "Rating")
                if not negative_reviews.empty:
                    for _, row in negative_reviews.iterrows():
                        self._render_review_card(row, positive=False)
                else:
                    st.caption("No critical reviews (3.0★ or lower) found.")

            with st.expander("View Star Rating Distribution"):
                rating_counts = product_data["Rating"].value_counts().sort_index(ascending=False)
                if not rating_counts.empty:
                    chart_data = pd.DataFrame(
                        {
                            "Rating": [
                                f"★ {int(r)}" if float(r).is_integer() else f"★ {r}"
                                for r in rating_counts.index
                            ],
                            "Reviews": rating_counts.values,
                        }
                    )
                    fig = px.bar(
                        chart_data,
                        x="Reviews",
                        y="Rating",
                        orientation="h",
                        color="Rating",
                        color_discrete_sequence=BRAND_PALETTE,
                    )
                    fig.update_layout(
                        showlegend=False,
                        height=240,
                        plot_bgcolor="rgba(0,0,0,0)",
                        paper_bgcolor="#FFFFFF",
                        margin=dict(l=20, r=20, t=20, b=20),
                        yaxis_title="",
                    )
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.caption("No rating data available.")
