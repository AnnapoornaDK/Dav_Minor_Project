
import streamlit as st
import pandas as pd
import plotly.express as px

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Student Performance Analytics",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --------------------------------------------------
# CUSTOM CSS DESIGN
# --------------------------------------------------

st.markdown("""
<style>

.stApp {
    background: #f4f6fb;
}

.block-container {
    padding-top: 1.5rem;
    padding-bottom: 2rem;
    max-width: 1450px;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #172554, #312e81);
}

[data-testid="stSidebar"] * {
    color: white !important;
}

[data-testid="stMetric"] {
    background: white;
    padding: 20px 18px;
    border-radius: 14px;
    border: 1px solid #e5e7eb;
    box-shadow: 0 3px 12px rgba(0,0,0,0.05);
}

[data-testid="stMetricLabel"] {
    color: #64748b !important;
    font-weight: 600;
}

[data-testid="stMetricValue"] {
    color: #172554 !important;
    font-weight: 800;
}

div[data-testid="stPlotlyChart"] {
    background: white;
    border-radius: 14px;
    padding: 10px;
    border: 1px solid #e5e7eb;
}

h1 {
    color: #172554;
    font-weight: 800;
}

h2, h3 {
    color: #263b70;
    font-weight: 700;
}

[data-testid="stTabs"] button {
    font-weight: 600;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# LOAD DATASET
# --------------------------------------------------

@st.cache_data
def load_data():

    df = pd.read_csv(
        r"C:\Users\User\Downloads\students.csv"
    )

    df.columns = df.columns.str.strip()

    required_columns = [
        "StudentID", "StudyHours", "Attendance",
        "PrevMarks", "Marks", "Branch", "Result"
    ]

    missing = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing:
        raise ValueError(
            f"Missing columns in CSV: {missing}"
        )

    df = df[required_columns].copy()
    df = df.drop_duplicates()

    numeric_columns = [
        "StudyHours", "Attendance", "PrevMarks", "Marks"
    ]

    for col in numeric_columns:
        df[col] = pd.to_numeric(
            df[col], errors="coerce"
        )

    df["Branch"] = df["Branch"].astype(str).str.strip()
    df["Result"] = df["Result"].astype(str).str.strip().str.title()

    df = df.dropna(
        subset=required_columns
    )

    return df


try:
    df = load_data()
except Exception as e:
    st.error(f"Unable to load dataset: {e}")
    st.stop()


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.markdown("""
<div style="
    background: linear-gradient(110deg,#172554,#4338ca,#7c3aed);
    padding: 28px 32px;
    border-radius: 18px;
    margin-bottom: 25px;
">
    <h1 style="color:white; margin:0; font-size:32px;">
        🎓 Student Academic Performance
    </h1>
    <p style="color:#e0e7ff; margin-top:8px; font-size:16px;">
        Data Analytics Dashboard | Explore student performance,
        academic factors and branch-wise results.
    </p>
</div>
""", unsafe_allow_html=True)


# --------------------------------------------------
# SIDEBAR FILTERS
# --------------------------------------------------

st.sidebar.markdown("## 🎛️ Dashboard Controls")
st.sidebar.markdown("---")

st.sidebar.markdown("### 🏫 Select Branch")

all_branches = sorted(df["Branch"].unique())

selected_branches = st.sidebar.multiselect(
    "Choose branch",
    all_branches,
    default=all_branches
)

st.sidebar.markdown("### 📌 Select Result")

all_results = sorted(df["Result"].unique())

selected_results = st.sidebar.multiselect(
    "Choose result",
    all_results,
    default=all_results
)

st.sidebar.markdown("---")

if st.sidebar.button("🔄 Reset Filters", use_container_width=True):
    st.rerun()

st.sidebar.markdown("""
<div style="padding:10px; background:#ffffff22;
border-radius:10px; margin-top:20px;">
<b>📊 Project Information</b><br><br>
Student Academic Performance Analysis<br>
Dataset: students.csv<br>
Tools: Python, Pandas, Plotly, Streamlit
</div>
""", unsafe_allow_html=True)


# --------------------------------------------------
# FILTER DATA
# --------------------------------------------------

data = df[
    df["Branch"].isin(selected_branches) &
    df["Result"].isin(selected_results)
].copy()

if data.empty:
    st.warning("No records found. Please change your filters.")
    st.stop()


# --------------------------------------------------
# PERFORMANCE CATEGORY
# --------------------------------------------------

def performance_category(mark):
    if mark >= 85:
        return "Excellent"
    elif mark >= 70:
        return "Good"
    elif mark >= 50:
        return "Average"
    else:
        return "Needs Improvement"


data["Performance"] = data["Marks"].apply(
    performance_category
)


# --------------------------------------------------
# KPI CARDS
# --------------------------------------------------

st.markdown("### 📌 Performance Overview")

total_students = len(data)
average_marks = data["Marks"].mean()
highest_marks = data["Marks"].max()
pass_count = (
    data["Result"].str.lower() == "pass"
).sum()

pass_percentage = (
    pass_count / total_students
) * 100

k1, k2, k3, k4 = st.columns(4)

k1.metric(
    "👨‍🎓 Total Students",
    f"{total_students:,}"
)

k2.metric(
    "📊 Average Marks",
    f"{average_marks:.2f}"
)

k3.metric(
    "🏆 Highest Marks",
    f"{highest_marks:.2f}"
)

k4.metric(
    "✅ Pass Percentage",
    f"{pass_percentage:.1f}%"
)

st.markdown("---")


# --------------------------------------------------
# TABS
# --------------------------------------------------

overview, academic, records = st.tabs([
    "📊 Overview",
    "📚 Academic Analysis",
    "📋 Student Records"
])


# ==================================================
# TAB 1: OVERVIEW
# ==================================================

with overview:

    st.markdown("### Branch-wise Performance")

    col1, col2 = st.columns(2)

    with col1:

        branch_avg = (
            data.groupby("Branch", as_index=False)["Marks"]
            .mean()
            .sort_values("Marks", ascending=False)
        )

        fig = px.bar(
            branch_avg,
            x="Branch",
            y="Marks",
            color="Marks",
            text_auto=".2f",
            color_continuous_scale="Blues",
            title="Average Marks by Branch"
        )

        fig.update_layout(
            template="plotly_white",
            height=370,
            coloraxis_showscale=False,
            xaxis_title="Branch",
            yaxis_title="Average Marks"
        )

        st.plotly_chart(
            fig, width="stretch"
        )

    with col2:

        result_counts = (
            data["Result"]
            .value_counts()
            .reset_index()
        )

        result_counts.columns = ["Result", "Count"]

        fig = px.pie(
            result_counts,
            names="Result",
            values="Count",
            hole=0.55,
            color="Result",
            color_discrete_map={
                "Pass": "#16a34a",
                "Fail": "#ef4444"
            },
            title="Pass vs Fail Distribution"
        )

        fig.update_layout(
            template="plotly_white",
            height=370
        )

        st.plotly_chart(
            fig, width="stretch"
        )

    st.markdown("### Student Performance Categories")

    category_order = [
        "Excellent", "Good",
        "Average", "Needs Improvement"
    ]

    category_counts = (
        data["Performance"]
        .value_counts()
        .reindex(category_order, fill_value=0)
        .reset_index()
    )

    category_counts.columns = [
        "Performance", "Students"
    ]

    fig = px.bar(
        category_counts,
        x="Performance",
        y="Students",
        color="Performance",
        text="Students",
        color_discrete_sequence=[
            "#7c3aed", "#2563eb",
            "#0d9488", "#f59e0b"
        ],
        title="Student Performance Classification"
    )

    fig.update_layout(
        template="plotly_white",
        height=370,
        showlegend=False
    )

    st.plotly_chart(
        fig, width="stretch"
    )


# ==================================================
# TAB 2: ACADEMIC ANALYSIS
# ==================================================

with academic:

    st.markdown("### 📖 Academic Factors and Marks")

    col1, col2 = st.columns(2)

    with col1:

        fig = px.scatter(
            data,
            x="StudyHours",
            y="Marks",
            color="Result",
            size="Attendance",
            hover_data=["StudentID", "Branch"],
            color_discrete_map={
                "Pass": "#16a34a",
                "Fail": "#ef4444"
            },
            title="Study Hours vs Marks"
        )

        fig.update_layout(
            template="plotly_white",
            height=400
        )

        st.plotly_chart(
            fig, width="stretch"
        )

    with col2:

        fig = px.scatter(
            data,
            x="Attendance",
            y="Marks",
            color="Result",
            hover_data=["StudentID", "Branch"],
            color_discrete_map={
                "Pass": "#16a34a",
                "Fail": "#ef4444"
            },
            title="Attendance vs Marks"
        )

        fig.update_layout(
            template="plotly_white",
            height=400
        )

        st.plotly_chart(
            fig, width="stretch"
        )

    st.markdown("### Previous Marks vs Current Marks")

    fig = px.scatter(
        data,
        x="PrevMarks",
        y="Marks",
        color="Branch",
        hover_data=["StudentID", "Result"],
        title="Comparison of Previous and Current Marks"
    )

    fig.update_layout(
        template="plotly_white",
        height=420,
        xaxis_title="Previous Marks",
        yaxis_title="Current Marks"
    )

    st.plotly_chart(
        fig, width="stretch"
    )

    col3, col4 = st.columns(2)

    with col3:

        fig = px.histogram(
            data,
            x="Marks",
            color="Result",
            nbins=20,
            barmode="overlay",
            opacity=0.8,
            title="Marks Distribution",
            color_discrete_map={
                "Pass": "#16a34a",
                "Fail": "#ef4444"
            }
        )

        fig.update_layout(
            template="plotly_white",
            height=370
        )

        st.plotly_chart(
            fig, width="stretch"
        )

    with col4:

        corr = data[
            ["StudyHours", "Attendance", "PrevMarks", "Marks"]
        ].corr()

        fig = px.imshow(
            corr,
            text_auto=".2f",
            color_continuous_scale="RdBu_r",
            zmin=-1,
            zmax=1,
            title="Academic Factors Correlation"
        )

        fig.update_layout(
            template="plotly_white",
            height=370
        )

        st.plotly_chart(
            fig, width="stretch"
        )


# ==================================================
# TAB 3: STUDENT RECORDS
# ==================================================

with records:

    st.markdown("### 📋 Student Information")

    search_id = st.text_input(
        "🔍 Search by Student ID",
        placeholder="Example: S1000"
    )

    display_data = data.copy()

    if search_id.strip():
        display_data = display_data[
            display_data["StudentID"].astype(str)
            .str.contains(search_id.strip(), case=False)
        ]

    st.caption(
        f"Showing {len(display_data)} student records"
    )

    st.dataframe(
        display_data,
        width="stretch",
        hide_index=True
    )

    csv_data = display_data.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        label="⬇️ Download Student Records",
        data=csv_data,
        file_name="student_performance_report.csv",
        mime="text/csv",
        use_container_width=True
    )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.markdown("---")

st.markdown("""
<div style="text-align:center; color:#64748b; padding:10px;">
    <b>Student Academic Performance Analysis</b><br>
    Developed using Python | Pandas | Plotly | Streamlit
</div>
""", unsafe_allow_html=True)
