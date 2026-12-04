
import streamlit as st
from html import escape
from urllib.parse import urlparse
from utils.courses import get_all_courses


def show_courses(client):

    st.title("Explore Courses")

    st.write(
        "Discover academic programmes offered "
        "by Chanakya University."
    )

    st.divider()

    result = get_all_courses(client)

    if not result["success"]:
        st.error("Unable to load courses.")
        return

    courses = result["data"]

    if not courses:
        st.warning("No courses are currently available.")
        return

    # SUMMARY METRICS

    col1, col2, col3 = st.columns(3)

    col1.metric("Available Courses", len(courses))

    col2.metric(
        "Universities",
        len(set(c["college"] for c in courses))
    )

    col3.metric(
        "Verified Eligibility",
        sum(
            1 for c in courses
            if c.get("eligibility_verified")
        )
    )

    st.divider()

    # SEARCH AND FILTER

    col1, col2 = st.columns([2, 1])

    with col1:
        search = st.text_input(
            "Search Courses",
            placeholder="Search BCA, BBA, BCom..."
        )

    with col2:
        verification = st.selectbox(
            "Eligibility Verification",
            [
                "All Courses",
                "Verified",
                "Requires Confirmation"
            ]
        )

    filtered_courses = []

    for course in courses:

        search_text = search.lower().strip()

        if (
            search_text not in course["course"].lower()
            and search_text not in course["college"].lower()
        ):
            continue

        verified = course.get(
            "eligibility_verified", False
        )

        if verification == "Verified" and not verified:
            continue

        if verification == "Requires Confirmation" and verified:
            continue

        filtered_courses.append(course)

    st.write(
        f"Showing {len(filtered_courses)} "
        f"of {len(courses)} courses"
    )

    if not filtered_courses:
        st.info("No matching courses found.")
        return

    # COURSE CARD STYLING

    st.markdown("""
<style>
.course-card {
    background-color: #FFFFFF;
    border: 1px solid #E1D6C5;
    border-top: 5px solid #C49A50;
    border-radius: 12px;
    padding: 24px;
    min-height: 240px;
    margin-top: 12px;
    box-shadow: 0 3px 8px rgba(0,0,0,0.05);
}

.course-title {
    color: #701F36;
    font-size: 25px;
    font-weight: 700;
    margin-bottom: 12px;
}

.course-college {
    color: #444444;
    font-size: 16px;
    font-weight: 600;
}

.course-location {
    color: #666666;
    font-size: 14px;
    margin-bottom: 18px;
}

.course-eligibility {
    color: #333333;
    font-size: 14px;
    line-height: 1.7;
}

.course-id {
    color: #777777;
    font-size: 12px;
    margin-bottom: 12px;
}
</style>
""", unsafe_allow_html=True)

    # DISPLAY COURSE CARDS

    for index in range(0, len(filtered_courses), 2):

        columns = st.columns(2)

        for column, course in zip(
            columns,
            filtered_courses[index:index + 2]
        ):

            with column:

                course_id = escape(
                    str(course["course_id"])
                )

                course_name = escape(
                    str(course["course"])
                )

                college = escape(
                    str(course["college"])
                )

                location = escape(
                    str(course["location"])
                )

                eligibility = escape(
                    str(course["eligibility"])
                )

                # HTML WITHOUT MARKDOWN INDENTATION

                card_html = (
                    '<div class="course-card">'
                    f'<div class="course-id">'
                    f'Programme ID: {course_id}</div>'
                    f'<div class="course-title">'
                    f'{course_name}</div>'
                    f'<div class="course-college">'
                    f'{college}</div>'
                    f'<div class="course-location">'
                    f'{location}</div>'
                    '<div class="course-eligibility">'
                    '<strong>Eligibility Requirements</strong>'
                    '<br>'
                    f'{eligibility}'
                    '</div>'
                    '</div>'
                )

                st.markdown(
                    card_html,
                    unsafe_allow_html=True
                )

                if course.get("eligibility_verified"):

                    st.success("Eligibility Verified")

                else:

                    st.warning(
                        "Eligibility requires confirmation"
                    )

                with st.expander("Additional Details"):

                    st.write(
                        "**Duration:**",
                        course.get("duration")
                        or "Not available"
                    )

                    annual_fee = course.get("annual_fee")

                    if annual_fee is not None:

                        st.write(
                            "**Annual Fee:**",
                            f"INR {float(annual_fee):,.2f}"
                        )

                    else:

                        st.write(
                            "**Annual Fee:** Not available"
                        )

                    st.write(
                        "**University:**",
                        course["college"]
                    )

                    st.write(
                        "**Location:**",
                        course["location"]
                    )

                source_url = course.get("source_url")

                if source_url:

                    parsed = urlparse(source_url)

                    if (
                        parsed.scheme == "https"
                        and parsed.hostname in [
                            "chanakyauniversity.edu.in",
                            "www.chanakyauniversity.edu.in"
                        ]
                    ):

                        st.link_button(
                            "Visit University Website",
                            source_url
                        )

    st.divider()

    st.caption(
        "AdmitAssist is an independent academic project. "
        "Final eligibility, fees and admission decisions "
        "must be confirmed with the university."
    )
