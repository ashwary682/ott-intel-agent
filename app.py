"""
app.py — OTT Competitive Intelligence Agent
Main Streamlit dashboard.

Run with: python -m streamlit run app.py
"""

import streamlit as st
import pandas as pd

from dataset  import OTT_DATASET, get_all_platforms, get_price_comparison
from analyzer import analyze_platform, generate_battlecard, quick_summary
from alerts   import load_alerts, save_alert, mark_as_read, get_stats
from memory   import retain_alert, get_platform_history, get_trend_analysis, check_memory_connection

# ── Page Configuration ───────────────────────────────────────
st.set_page_config(
    page_title="OTT Intel Agent",
    page_icon="📺",
    layout="wide"
)

# ── Header ───────────────────────────────────────────────────
st.title("📺 OTT Competitive Intelligence Agent")
st.caption("Tracking: Netflix · Hotstar · Amazon Prime · Zee5 · SonyLIV  |  Powered by Hindsight Memory + Groq AI")

# ── Memory Status Check ──────────────────────────────────────
mem_ok = check_memory_connection()
if mem_ok:
    st.sidebar.success("🧠 Hindsight Memory: Connected")
else:
    st.sidebar.warning("🧠 Hindsight Memory: Not connected — check API key")

# ── Sidebar Controls ─────────────────────────────────────────
st.sidebar.title("Controls")

scan_type = st.sidebar.radio(
    "Analysis scope",
    ["All platforms (5)", "Single platform"]
)

selected_platform = None
if scan_type == "Single platform":
    selected_platform = st.sidebar.selectbox(
        "Select platform",
        get_all_platforms()
    )

# ── Run Analysis ─────────────────────────────────────────────
if st.sidebar.button("🔍 Run Analysis", type="primary"):

    platforms_to_scan = (
        get_all_platforms()
        if scan_type == "All platforms (5)"
        else [selected_platform]
    )

    progress = st.sidebar.progress(0)
    status   = st.sidebar.empty()

    for i, platform in enumerate(platforms_to_scan):
        status.caption(f"Analyzing {platform}...")

        # Get data from dataset
        platform_data = OTT_DATASET[platform]

        # Groq AI analysis
        alert = analyze_platform(platform, platform_data)
        save_alert(alert)

        # Store in Hindsight memory — agent will remember this
        if mem_ok:
            retain_alert(
                platform=alert["platform"],
                title=alert["title"],
                summary=alert["summary"],
                impact=alert["impact"],
                category=alert["category"]
            )

        progress.progress((i + 1) / len(platforms_to_scan))

    status.empty()
    st.sidebar.success(f"Done! {len(platforms_to_scan)} platform(s) analyzed.")
    st.rerun()

# ── Filters ──────────────────────────────────────────────────
st.sidebar.divider()
st.sidebar.subheader("Filters")

impact_filter   = st.sidebar.selectbox("Impact level", ["All", "high", "medium", "low"])
platform_filter = st.sidebar.selectbox("Platform", ["All"] + get_all_platforms())

# ── Main Tabs ────────────────────────────────────────────────
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📢 Alert Feed",
    "⚔️ Battlecards",
    "📊 Market Data",
    "🧠 Agent Memory",
    "🤖 AI Summary"
])

# ════════════════════════════════════════════════════════════
# TAB 1 — ALERT FEED
# ════════════════════════════════════════════════════════════
with tab1:

    # Metrics row
    stats = get_stats()
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Alerts",   stats["total"])
    c2.metric("High Impact",    stats["high_impact"])
    c3.metric("Unread",         stats["unread"])
    c4.metric("Platforms Tracked", stats["platforms"])

    st.divider()

    # Load and filter alerts
    df = load_alerts()

    if impact_filter != "All":
        df = df[df["impact"] == impact_filter]
    if platform_filter != "All":
        df = df[df["platform"] == platform_filter]

    if df.empty:
        st.info("No alerts yet. Click **Run Analysis** in the sidebar to get started.")
    else:
        for _, row in df.iterrows():
            emoji = {"high": "🔴", "medium": "🟡", "low": "🟢"}.get(str(row["impact"]), "⚪")
            unread_indicator = "" if row["read"] else " 🔵"

            with st.expander(
                f"{emoji} **{row['platform']}** — {row['title']}{unread_indicator}  `{row['time']}`"
            ):
                st.write(f"**What happened:** {row['summary']}")
                st.info(f"💡 **Recommended Action:** {row['action']}")

                col_a, col_b, col_c = st.columns(3)
                col_a.write(f"Category: `{row['category']}`")
                col_b.write(f"Impact: `{row['impact']}`")
                col_c.write(f"Confidence: `{row.get('confidence', 'medium')}`")

                if not row["read"]:
                    key = f"read_{row['id']}_{str(row['time']).replace(' ', '').replace(':', '')}"
                    if st.button("Mark as Read", key=key):
                        mark_as_read(row["id"])
                        st.rerun()

# ════════════════════════════════════════════════════════════
# TAB 2 — BATTLECARDS
# ════════════════════════════════════════════════════════════
with tab2:

    st.subheader("⚔️ Competitor Battlecards")
    st.caption("AI-generated competitive positioning against any OTT platform")

    bc_platform = st.selectbox("Select competitor", get_all_platforms(), key="bc")

    if st.button("Generate Battlecard", type="primary"):
        with st.spinner(f"Building battlecard for {bc_platform}..."):
            bc = generate_battlecard(bc_platform, OTT_DATASET[bc_platform])

        if bc:
            st.success("Battlecard ready!")
            st.markdown(f"### vs {bc_platform}")
            st.markdown(f"*{bc.get('tagline', '')}*")
            st.divider()

            col1, col2 = st.columns(2)

            with col1:
                st.markdown("#### ✅ Their Strengths")
                for s in bc.get("strengths", []):
                    st.write(f"+ {s}")

                st.markdown("#### 💰 Pricing")
                st.write(bc.get("pricing_summary", "N/A"))

                st.markdown("#### 🎯 Target Audience")
                st.write(bc.get("target_audience", "N/A"))

            with col2:
                st.markdown("#### ❌ Their Weaknesses")
                for w in bc.get("weaknesses", []):
                    st.write(f"- {w}")

                st.markdown("#### 🚀 Our Opportunity")
                st.info(bc.get("opportunity", "N/A"))

            st.divider()
            st.markdown("#### 📣 Sales Talking Points")
            for i, tp in enumerate(bc.get("talking_points", []), 1):
                st.write(f"**{i}.** {tp}")

# ════════════════════════════════════════════════════════════
# TAB 3 — MARKET DATA
# ════════════════════════════════════════════════════════════
with tab3:

    st.subheader("📊 India OTT Market Data")
    st.caption("Verified dataset — real pricing and statistics")

    # Pricing comparison table
    st.markdown("#### Pricing Comparison — All Platforms")
    price_df = get_price_comparison()
    st.dataframe(price_df, use_container_width=True, hide_index=True)

    st.divider()

    # Users bar chart
    st.markdown("#### Users in India (Millions)")
    users_series = pd.Series(
        {p: OTT_DATASET[p]["users_india_million"] for p in get_all_platforms()}
    )
    st.bar_chart(users_series)

    st.divider()

    # Platform deep dive
    st.markdown("#### Platform Deep Dive")
    detail_platform = st.selectbox("Select platform", get_all_platforms(), key="detail")
    pdata = OTT_DATASET[detail_platform]

    col1, col2, col3 = st.columns(3)
    col1.metric("Users in India", f"{pdata['users_india_million']}M")
    col2.metric("Live Sports",    "Yes" if pdata["has_live_sports"] else "No")
    col3.metric("Ads on Paid",    "Yes" if pdata["has_ads"] else "No")

    st.markdown("**Plans:**")
    plans_df = pd.DataFrame(pdata["plans"]).T
    st.dataframe(plans_df, use_container_width=True)

    col_s, col_w = st.columns(2)
    with col_s:
        st.markdown("**Strengths:**")
        for s in pdata["strengths"]:
            st.write(f"+ {s}")
    with col_w:
        st.markdown("**Weaknesses:**")
        for w in pdata["weaknesses"]:
            st.write(f"- {w}")

    st.markdown("**Recent Strategic Moves:**")
    for m in pdata["recent_moves"]:
        st.write(f"→ {m}")

# ════════════════════════════════════════════════════════════
# TAB 4 — AGENT MEMORY (HINDSIGHT)
# ════════════════════════════════════════════════════════════
with tab4:

    st.subheader("🧠 Agent Memory — Powered by Hindsight")
    st.caption("The agent remembers every scan. Retrieve any platform's full history at any time.")

    if not mem_ok:
        st.error(
            "Hindsight is not connected. "
            "Check your HINDSIGHT_API_KEY and HINDSIGHT_BANK_ID in the .env file."
        )
    else:
        st.success("Memory system is active and connected.")

        # Platform history recall
        st.markdown("#### Recall Platform History")
        st.caption("Retrieve everything the agent has stored about a specific platform.")

        recall_platform = st.selectbox("Select platform", get_all_platforms(), key="recall")

        if st.button("Retrieve History", type="primary"):
            with st.spinner(f"Searching Hindsight memory for {recall_platform}..."):
                history = get_platform_history(recall_platform)

            if history:
                st.success(f"Found {len(history)} memories.")
                for i, mem in enumerate(history, 1):
                    st.write(f"**{i}.** {mem}")
            else:
                st.info("No memories found yet. Run an analysis first to populate memory.")

        st.divider()

        # Market trend reflection
        st.markdown("#### AI Trend Analysis from Memory")
        st.caption("Uses Hindsight reflect() — reasons over all stored memories to find patterns.")

        if st.button("Generate Trend Analysis", type="secondary"):
            with st.spinner("Hindsight is analyzing stored memories for trends..."):
                trend = get_trend_analysis()

            if trend["success"]:
                st.info(f"Memories used in this analysis: **{trend['memories_used']}**")
                st.write(trend["answer"])
            else:
                st.error(trend["answer"])

        st.divider()

        # Manual memory entry
        st.markdown("#### Add Custom Memory")
        st.caption("Manually store any piece of information into the agent's long-term memory.")

        custom_memory = st.text_area(
            "What should the agent remember?",
            placeholder="e.g., Netflix enforced password sharing restrictions in India starting March 2025"
        )

        if st.button("Save to Memory"):
            if custom_memory.strip():
                from memory import retain
                result = retain(custom_memory)
                if result["success"]:
                    st.success("Memory saved. The agent will remember this going forward.")
                else:
                    st.error(f"Failed to save: {result['message']}")
            else:
                st.warning("Please enter something to remember.")

# ════════════════════════════════════════════════════════════
# TAB 5 — AI SUMMARY
# ════════════════════════════════════════════════════════════
with tab5:

    st.subheader("🤖 AI Executive Summary")
    st.caption("Groq AI generates a concise brief from all current alerts.")

    df_all = load_alerts()

    if df_all.empty:
        st.info("No data yet. Run an analysis first.")
    else:
        if st.button("Generate Summary", type="primary"):
            with st.spinner("Groq AI is analyzing alerts..."):
                summary = quick_summary(df_all)
            st.success("Summary ready.")
            st.write(summary)

        st.divider()

        st.markdown("**High Impact Alerts**")
        high_df = df_all[df_all["impact"] == "high"][["platform", "title", "time"]]
        if not high_df.empty:
            st.dataframe(high_df, use_container_width=True, hide_index=True)
        else:
            st.write("No high impact alerts at this time.")

        # CSV export
        csv = df_all.to_csv(index=False)
        st.download_button(
            label="Download Alerts as CSV",
            data=csv,
            file_name="ott_alerts.csv",
            mime="text/csv"
        )
