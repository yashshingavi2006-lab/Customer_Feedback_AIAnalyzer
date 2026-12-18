
"""
Frontend: Streamlit dashboard for Customer Feedback AI Analyzer.

Paste customer reviews (one per line), click Analyze,
and see the results.

Streamlit communicates with our FastAPI backend.
Gemini is called only by the backend (api.py).
"""

from collections import Counter

import requests
import streamlit as st


# FastAPI backend address
API_URL = "http://127.0.0.1:8000/analyze"


# Page configuration
st.set_page_config(
    page_title="Customer Feedback AI Analyzer",
    page_icon="📊",
    layout="wide"
)


# Dashboard heading
st.title("📊 Customer Feedback AI Analyzer")

st.write(
    "Analyze customer reviews using AI and understand "
    "what your customers think about your business."
)

st.divider()


# Customer review input
st.subheader("📝 Enter Customer Reviews")

reviews_text = st.text_area(
    "Paste customer reviews (one review per line):",
    height=200,
    placeholder=(
        "The product quality is excellent and delivery was fast.\n"
        "The product stopped working after two days.\n"
        "Customer service was very helpful."
    )
)


# Analyze button
if st.button("🚀 Analyze Reviews", type="primary"):

    reviews = [
        review.strip()
        for review in reviews_text.split("\n")
        if review.strip()
    ]

    if not reviews:
        st.warning("Please enter at least one customer review.")

    else:
        results = []

        progress_bar = st.progress(0)
        status = st.empty()

        # Send each review to our FastAPI backend
        for i, review in enumerate(reviews):

            status.write(
                f"Analyzing review {i + 1} of {len(reviews)}..."
            )

            try:
                response = requests.post(
                    API_URL,
                    json={"text": review},
                    timeout=60
                )

                response.raise_for_status()

                analysis = response.json()

                results.append({
                    "Review": review,
                    "Sentiment": analysis["label"].capitalize(),
                    "Score": analysis["score"],
                    "Theme": analysis["theme"]
                })

            except requests.exceptions.ConnectionError:
                st.error(
                    "Cannot connect to FastAPI. "
                    "Make sure api.py is running."
                )
                results = []
                break

            except requests.exceptions.RequestException as e:
                st.error(f"API request failed: {e}")
                results = []
                break

            except (KeyError, ValueError) as e:
                st.error(f"Invalid API response: {e}")
                results = []
                break

            progress_bar.progress((i + 1) / len(reviews))

        status.empty()
        progress_bar.empty()

        # Display results only if all reviews were analyzed
        if len(results) == len(reviews):

            st.success("All reviews analyzed successfully!")

            st.divider()

            # Calculate statistics
            sentiments = Counter(
                result["Sentiment"] for result in results
            )

            total_reviews = len(results)

            positive = sentiments.get("Positive", 0)
            negative = sentiments.get("Negative", 0)
            neutral = sentiments.get("Neutral", 0)

            average_score = sum(
                result["Score"] for result in results
            ) / total_reviews

            # Dashboard metrics
            st.subheader("📈 Overall Feedback Summary")

            col1, col2, col3, col4 = st.columns(4)

            col1.metric(
                "Total Reviews",
                total_reviews
            )

            col2.metric(
                "Positive Reviews",
                positive
            )

            col3.metric(
                "Negative Reviews",
                negative
            )

            col4.metric(
                "Average Rating",
                f"{average_score:.1f}/5"
            )

            st.divider()

            # Sentiment breakdown
            st.subheader("😊 Sentiment Analysis")

            col1, col2 = st.columns(2)

            with col1:
                st.write("Sentiment Distribution")

                st.bar_chart({
                    "Reviews": {
                        "Positive": positive,
                        "Negative": negative,
                        "Neutral": neutral
                    }
                })

            with col2:
                st.write("Sentiment Percentages")

                for sentiment, count in [
                    ("Positive", positive),
                    ("Negative", negative),
                    ("Neutral", neutral)
                ]:
                    percentage = count / total_reviews * 100

                    st.write(
                        f"**{sentiment}: {percentage:.1f}%**"
                    )

                    st.progress(percentage / 100)

            st.divider()

            # Theme analysis
            st.subheader("🏷️ Common Customer Feedback Themes")

            themes = Counter(
                result["Theme"] for result in results
            )

            st.bar_chart(dict(themes))

            # Detailed review results
            st.divider()

            st.subheader("📋 Detailed Review Analysis")

            st.dataframe(
                results,
                use_container_width=True,
                hide_index=True
            )

            # Download results
            csv_data = "Review,Sentiment,Score,Theme\n"

            import csv
            import io

            output = io.StringIO()
            writer = csv.DictWriter(
                output,
                fieldnames=[
                    "Review",
                    "Sentiment",
                    "Score",
                    "Theme"
                ]
            )

            writer.writeheader()
            writer.writerows(results)

            st.download_button(
                label="⬇️ Download Analysis as CSV",
                data=output.getvalue(),
                file_name="customer_feedback_analysis.csv",
                mime="text/csv"
            )

            st.divider()

            st.caption(
                "Powered by Streamlit, FastAPI and Google Gemini."
            )
