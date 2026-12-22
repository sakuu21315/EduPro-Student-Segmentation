import streamlit as st
import pandas as pd

st.set_page_config(page_title="EduPro Learner Dashboard", layout="wide")

profiles = pd.read_csv("learner_profiles.csv")
courses = pd.read_csv("courses.csv")
transactions = pd.read_csv("transactions.csv")

st.title("EduPro Student Segmentation")
st.write("Explore learner profiles, segments, and course recommendations.")

user_id = st.selectbox("Select a learner", profiles["UserID"])
learner = profiles.loc[profiles["UserID"] == user_id].iloc[0]

col1, col2, col3 = st.columns(3)
col1.metric("Courses enrolled", int(learner["total_courses"]))
col2.metric("Categories explored", int(learner["categories_explored"]))
col3.metric("Assigned segment", f"Cluster {int(learner['Cluster'])}")

st.subheader("Learner profile")
profile_view = pd.DataFrame({
    "Detail": ["Age", "Gender", "Average spend", "Average course rating"],
    "Value": [
        learner["Age"], learner["Gender"],
        round(learner["average_spend"], 2),
        round(learner["average_course_rating"], 2)
    ]
})
st.table(profile_view)

st.subheader("Segment comparison")
segment_summary = profiles.groupby("Cluster").agg(
    Learners=("UserID", "count"),
    Average_courses=("total_courses", "mean"),
    Average_categories=("categories_explored", "mean")
).round(2)
st.dataframe(segment_summary)
st.bar_chart(segment_summary[["Average_courses", "Average_categories"]])

st.subheader("Recommended courses")
user_transactions = transactions[transactions["UserID"] == user_id]
already_taken = set(user_transactions["CourseID"])
candidates = courses[~courses["CourseID"].isin(already_taken)].copy()

category_filter = st.selectbox(
    "Filter by category",
    ["All"] + sorted(candidates["CourseCategory"].dropna().unique().tolist())
)
level_filter = st.selectbox(
    "Filter by level",
    ["All"] + sorted(candidates["CourseLevel"].dropna().unique().tolist())
)

if category_filter != "All":
    candidates = candidates[candidates["CourseCategory"] == category_filter]
if level_filter != "All":
    candidates = candidates[candidates["CourseLevel"] == level_filter]

if candidates.empty:
    st.info("No courses match these filters.")
else:
    candidates["score"] = candidates["CourseRating"].fillna(0)
    candidates = candidates.sort_values("score", ascending=False).head(5)
    st.dataframe(candidates[
        ["CourseName", "CourseCategory", "CourseLevel", "CourseRating"]
    ])
