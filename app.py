
import streamlit as st
import pandas as pd
import plotly.express as px

# ==========================================
# PAGE CONFIGURATION
# ==========================================
st.set_page_config(
    page_title="EduMetrics Pro",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# CUSTOM DESIGN
# ==========================================
st.markdown("""
<style>
.stApp {
    background-color: #0b1220;
    color: #f1f5f9;
}
[data-testid="stSidebar"] {
    background-color: #111c30;
}
.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}
h1, h2, h3 {
    color: #e2e8f0;
}
[data-testid="stMetric"] {
    background-color: #16243b;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #263957;
}
[data-testid="stMetricValue"] {
    color: #60a5fa;
}
</style>
""", unsafe_allow_html=True)

# ==========================================
# HEADER
# ==========================================
st.title("🎓 EduMetrics Pro")
st.caption(
    "STUDENT PERFORMANCE INTELLIGENCE "
    "| ACADEMIC ANALYTICS PLATFORM"
)

st.divider()

# ==========================================
# SAMPLE DATA
# ==========================================
@st.cache_data
def create_sample_data():

    data = {
        "Student": [
            "Amna", "Ali", "Sara", "Ahmed", "Ayesha",
            "Usman", "Fatima", "Hassan", "Zain", "Noor",
            "Hamza", "Mariam", "Bilal", "Hira", "Daniyal",
            "Laiba", "Omar", "Iqra", "Saad", "Eman"
        ],
        "Class": [
            "BS Mathematics", "BS Computer Science",
            "BS Mathematics", "BS Physics",
            "BS Mathematics", "BS Computer Science",
            "BS Physics", "BS Mathematics",
            "BS Computer Science", "BS Physics",
            "BS Mathematics", "BS Computer Science",
            "BS Physics", "BS Mathematics",
            "BS Computer Science", "BS Physics",
            "BS Mathematics", "BS Computer Science",
            "BS Physics", "BS Mathematics"
        ],
        "Subject": [
            "Mathematics", "Programming", "Statistics",
            "Physics", "Calculus", "Programming",
            "Physics", "Statistics", "Programming",
            "Physics", "Calculus", "Programming",
            "Statistics", "Mathematics", "Programming",
            "Physics", "Calculus", "Statistics",
            "Physics", "Mathematics"
        ],
        "Marks": [
            92, 78, 88, 65, 95, 73, 82, 90, 68, 85,
            76, 94, 71, 89, 80, 62, 86, 91, 74, 97
        ],
        "Attendance": [
            96, 85, 92, 70, 98, 80, 89, 94, 75, 90,
            83, 97, 78, 93, 88, 72, 91, 95, 81, 99
        ]
    }

    return pd.DataFrame(data)


# ==========================================
# SIDEBAR
# ==========================================
st.sidebar.title("🎓 EduMetrics Pro")
st.sidebar.caption("Academic Management System")

page = st.sidebar.radio(
    "NAVIGATION",
    [
        "Dashboard",
        "Student Explorer",
        "Performance Analysis",
        "Generate Report"
    ]
)

st.sidebar.divider()

st.sidebar.info(
    "Upload a CSV dataset or explore "
    "the built-in sample dataset."
)

uploaded_file = st.sidebar.file_uploader(
    "Upload Student CSV",
    type=["csv"]
)

# ==========================================
# LOAD DATA
# ==========================================
if uploaded_file is not None:
    try:
        df = pd.read_csv(uploaded_file)
    except Exception as error:
        st.error(f"Could not read CSV: {error}")
        st.stop()
else:
    df = create_sample_data()

required_columns = [
    "Student", "Class", "Subject",
    "Marks", "Attendance"
]

if not all(column in df.columns for column in required_columns):
    st.error(
        "Dataset must contain: Student, Class, "
        "Subject, Marks, Attendance."
    )
    st.stop()

df = df[required_columns].copy()

df["Marks"] = pd.to_numeric(df["Marks"], errors="coerce")
df["Attendance"] = pd.to_numeric(
    df["Attendance"], errors="coerce"
)

df = df.dropna()

if df.empty:
    st.error("No valid records found in the dataset.")
    st.stop()

if not df["Marks"].between(0, 100).all():
    st.error("Marks must be between 0 and 100.")
    st.stop()

if not df["Attendance"].between(0, 100).all():
    st.error("Attendance must be between 0 and 100.")
    st.stop()

# ==========================================
# GRADE CALCULATION
# ==========================================
def calculate_grade(marks):

    if marks >= 90:
        return "A+"
    elif marks >= 80:
        return "A"
    elif marks >= 70:
        return "B"
    elif marks >= 60:
        return "C"
    else:
        return "Needs Improvement"


df["Grade"] = df["Marks"].apply(calculate_grade)

# ==========================================
# FILTERS
# ==========================================
st.sidebar.subheader("Data Filters")

classes = sorted(df["Class"].unique())

selected_classes = st.sidebar.multiselect(
    "Select Class",
    classes,
    default=classes
)

subjects = sorted(df["Subject"].unique())

selected_subjects = st.sidebar.multiselect(
    "Select Subject",
    subjects,
    default=subjects
)

filtered_df = df[
    df["Class"].isin(selected_classes)
    & df["Subject"].isin(selected_subjects)
].copy()

if filtered_df.empty:
    st.warning("No records match the selected filters.")
    st.stop()

# ==========================================
# CALCULATE METRICS
# ==========================================
total_students = filtered_df["Student"].nunique()

average_marks = filtered_df["Marks"].mean()

highest_marks = filtered_df["Marks"].max()

average_attendance = filtered_df["Attendance"].mean()

pass_rate = (
    filtered_df["Marks"].ge(40).mean() * 100
)

# ==========================================
# DASHBOARD PAGE
# ==========================================
if page == "Dashboard":

    st.header("Executive Dashboard")
    st.write("A complete overview of academic performance.")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Students", total_students)
    c2.metric("Average Marks", f"{average_marks:.1f}")
    c3.metric("Highest Marks", f"{highest_marks:.0f}")
    c4.metric("Average Attendance", f"{average_attendance:.1f}%")

    st.divider()

    left, right = st.columns(2)

    with left:
        st.subheader("Grade Distribution")

        grade_data = (
            filtered_df["Grade"]
            .value_counts()
            .reset_index()
        )

        grade_data.columns = ["Grade", "Students"]

        fig = px.pie(
            grade_data,
            names="Grade",
            values="Students",
            hole=0.55,
            title="Academic Grade Distribution"
        )

        st.plotly_chart(fig, use_container_width=True)

    with right:
        st.subheader("Marks Distribution")

        fig = px.histogram(
            filtered_df,
            x="Marks",
            nbins=10,
            title="Student Marks Distribution"
        )

        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Top Performing Students")

    top_students = filtered_df.nlargest(
        5, "Marks"
    )

    st.dataframe(
        top_students,
        use_container_width=True,
        hide_index=True
    )

# ==========================================
# STUDENT EXPLORER
# ==========================================
elif page == "Student Explorer":

    st.header("Student Explorer")

    student_names = sorted(
        filtered_df["Student"].unique()
    )

    selected_student = st.selectbox(
        "Search Student",
        student_names
    )

    student_data = filtered_df[
        filtered_df["Student"] == selected_student
    ]

    st.subheader(f"Student Profile: {selected_student}")

    st.dataframe(
        student_data,
        use_container_width=True,
        hide_index=True
    )

    st.metric(
        "Student Average Marks",
        f"{student_data['Marks'].mean():.1f}"
    )

    st.metric(
        "Student Average Attendance",
        f"{student_data['Attendance'].mean():.1f}%"
    )

    fig = px.bar(
        student_data,
        x="Subject",
        y="Marks",
        color="Grade",
        title="Subject-wise Student Performance"
    )

    st.plotly_chart(fig, use_container_width=True)

# ==========================================
# PERFORMANCE ANALYSIS
# ==========================================
elif page == "Performance Analysis":

    st.header("Advanced Performance Analysis")

    left, right = st.columns(2)

    with left:
        fig = px.bar(
            filtered_df,
            x="Subject",
            y="Marks",
            color="Class",
            barmode="group",
            title="Subject-wise Marks Comparison"
        )

        st.plotly_chart(fig, use_container_width=True)

    with right:
        fig = px.scatter(
            filtered_df,
            x="Attendance",
            y="Marks",
            color="Grade",
            hover_name="Student",
            title="Attendance vs Academic Marks"
        )

        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Class Performance")

    class_summary = (
        filtered_df.groupby("Class")
        .agg(
            Average_Marks=("Marks", "mean"),
            Average_Attendance=("Attendance", "mean"),
            Student_Count=("Student", "nunique")
        )
        .reset_index()
    )

    st.dataframe(
        class_summary.round(2),
        use_container_width=True,
        hide_index=True
    )

# ==========================================
# GENERATE REPORT
# ==========================================
elif page == "Generate Report":

    st.header("Academic Report Generator")

    st.write(
        "Generate and download a report "
        "based on your selected dataset and filters."
    )

    st.subheader("Report Summary")

    st.write(f"Total Students: {total_students}")
    st.write(f"Average Marks: {average_marks:.2f}")
    st.write(f"Highest Marks: {highest_marks}")
    st.write(f"Average Attendance: {average_attendance:.2f}%")
    st.write(f"Pass Rate (40+ marks): {pass_rate:.2f}%")

    st.subheader("Detailed Academic Records")

    st.dataframe(
        filtered_df,
        use_container_width=True,
        hide_index=True
    )

    csv_data = filtered_df.to_csv(
        index=False
    ).encode("utf-8-sig")

    st.download_button(
        label="📥 Download Complete Report (CSV)",
        data=csv_data,
        file_name="EduMetrics_Academic_Report.csv",
        mime="text/csv"
    )

# ==========================================
# FOOTER
# ==========================================
st.divider()

st.caption(
    "EduMetrics Pro | Built with Python, "
    "Streamlit, Pandas and Plotly"
          )
