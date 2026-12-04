
import streamlit as st
from utils.document_replacement_ui import show_document_replacement
from utils.agent_monitoring_ui import show_agent_monitoring
from utils.admin_applications_ui import show_manage_applications
from utils.admin_users_ui import show_manage_users
from utils.admin_courses_ui import show_manage_courses
from utils.admin_dashboard_ui import show_admin_dashboard
from html import escape

from utils.auth import register_user, login_user, logout_user

from utils.courses_ui import show_courses
from utils.eligibility_ui import show_eligibility_checker
from utils.applications_ui import show_application_form
from utils.application_status_ui import show_application_status
from utils.documents_ui import show_document_upload
from utils.chatbot_ui import show_ai_counselling
from utils.faq_ui import show_admission_faq
from utils.counsellor_ui import show_review_applications
from utils.counsellor_documents_ui import show_document_verification
from utils.student_verification_ui import show_student_verification
from utils.student_enquiries_ui import show_student_enquiries
from utils.counsellor_enquiries_ui import show_counsellor_enquiries


# =====================================
# PAGE CONFIGURATION
# =====================================

st.set_page_config(
    page_title="AdmitAssist",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =====================================
# WEBSITE DESIGN
# =====================================

st.markdown("""
<style>

.stApp {
    background-color: #F8F4EB;
    color: #292929;
}

html, body, [class*="css"] {
    font-family: Arial, sans-serif;
}

[data-testid="stHeader"] {
    background-color: #F8F4EB;
}

h1, h2, h3 {
    color: #701F36 !important;
    font-weight: 700 !important;
}

[data-testid="stSidebar"] {
    background-color: #4C1426;
}

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] span,
[data-testid="stSidebar"] a {
    color: #FFFFFF !important;
}

[data-testid="stSidebar"] hr {
    border-color: #925A69;
}

[data-testid="stSidebar"] [role="radiogroup"] {
    gap: 8px;
}

.stButton > button,
.stFormSubmitButton > button {
    background-color: #701F36;
    color: white !important;
    border: 1px solid #701F36;
    border-radius: 8px;
    font-weight: 600;
    min-height: 44px;
    width: 100%;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    background-color: #923B53;
    border-color: #C49A50;
}

.stTextInput input {
    background-color: #FFFFFF;
    color: #292929;
    border-radius: 8px;
}

[data-testid="stForm"] {
    background-color: #FFFFFF;
    border: 1px solid #E1D6C5;
    border-radius: 14px;
    padding: 25px;
}

.brand {
    text-align: center;
    color: #701F36;
    font-size: 48px;
    font-weight: 700;
    margin-top: 10px;
}

.subtitle {
    text-align: center;
    color: #5F5752;
    font-size: 17px;
    margin-bottom: 25px;
}

.gold-line {
    width: 90px;
    height: 4px;
    background-color: #C49A50;
    margin: 15px auto 25px auto;
    border-radius: 5px;
}

.welcome-banner {
    background: linear-gradient(
        120deg, #4C1426, #923B53
    );
    padding: 35px;
    border-radius: 15px;
    border-left: 6px solid #C49A50;
    margin-bottom: 25px;
}

.welcome-banner h1 {
    color: #FFFFFF !important;
    font-size: 32px;
    margin: 10px 0;
}

.welcome-banner p {
    color: #F8F4EB !important;
    font-size: 15px;
}

.feature-card {
    background-color: #FFFFFF;
    padding: 24px;
    border-radius: 12px;
    border-top: 4px solid #C49A50;
    border-left: 1px solid #E8DFD1;
    border-right: 1px solid #E8DFD1;
    border-bottom: 1px solid #E8DFD1;
    min-height: 155px;
    margin-bottom: 10px;
    box-shadow: 0 3px 10px rgba(0,0,0,0.05);
}

.feature-card h3 {
    color: #701F36 !important;
    font-size: 19px;
    margin-bottom: 12px;
}

.feature-card p {
    color: #555555;
    font-size: 14px;
    line-height: 1.6;
}

.about-box {
    background-color: #FFFFFF;
    padding: 25px;
    border-radius: 12px;
    border: 1px solid #E8DFD1;
    margin-top: 20px;
}

.about-box p {
    color: #444444;
    line-height: 1.8;
}

.footer {
    text-align: center;
    color: #756B63;
    font-size: 12px;
    margin-top: 30px;
}

.sidebar-brand {
    font-size: 28px;
    font-weight: 700;
    color: #FFFFFF;
    padding-top: 10px;
}

.sidebar-subtitle {
    font-size: 12px;
    color: #E5CDA4;
    letter-spacing: 2px;
    margin-bottom: 25px;
}

[data-testid="stChatMessage"] {
    background-color: #FFFFFF;
    border: 1px solid #E8DFD1;
    border-radius: 12px;
    padding: 15px;
    margin-bottom: 12px;
}

</style>
""", unsafe_allow_html=True)


# =====================================
# SESSION MANAGEMENT
# =====================================

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if "user" not in st.session_state:
    st.session_state.user = None


# =====================================
# LOGIN AND REGISTRATION
# =====================================

def authentication_page():

    st.markdown(
        '<div class="brand">AdmitAssist</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="gold-line"></div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">'
        'AI-Powered Admissions Counselling '
        'and Document Verification'
        '</div>',
        unsafe_allow_html=True
    )

    left, center, right = st.columns([1, 2, 1])

    with center:

        login_tab, register_tab = st.tabs([
            "Login",
            "Create Account"
        ])

        # LOGIN

        with login_tab:

            with st.form("login_form"):

                st.subheader("Welcome Back")

                email = st.text_input(
                    "Email Address"
                )

                password = st.text_input(
                    "Password",
                    type="password"
                )

                submitted = st.form_submit_button(
                    "Sign In"
                )

                if submitted:

                    if not email.strip() or not password:

                        st.warning(
                            "Enter your email and password."
                        )

                    else:

                        with st.spinner("Signing in..."):

                            result = login_user(
                                email,
                                password
                            )

                        if result["success"]:

                            st.session_state.authenticated = True
                            st.session_state.user = result

                            st.rerun()

                        else:

                            st.error(result["message"])

        # REGISTRATION

        with register_tab:

            with st.form("register_form"):

                st.subheader("Create Student Account")

                full_name = st.text_input(
                    "Full Name"
                )

                email = st.text_input(
                    "Email Address",
                    key="register_email"
                )

                password = st.text_input(
                    "Password",
                    type="password",
                    key="register_password"
                )

                confirm_password = st.text_input(
                    "Confirm Password",
                    type="password"
                )

                submitted = st.form_submit_button(
                    "Create Account"
                )

                if submitted:

                    if not all([
                        full_name.strip(),
                        email.strip(),
                        password,
                        confirm_password
                    ]):

                        st.warning(
                            "Please complete all fields."
                        )

                    elif len(password) < 8:

                        st.warning(
                            "Password must contain at "
                            "least 8 characters."
                        )

                    elif password != confirm_password:

                        st.error(
                            "Passwords do not match."
                        )

                    else:

                        with st.spinner(
                            "Creating your account..."
                        ):

                            result = register_user(
                                full_name,
                                email,
                                password
                            )

                        if result["success"]:

                            st.success(
                                "Registration submitted. "
                                "Confirm your email if required, "
                                "then sign in."
                            )

                        else:

                            st.error(result["message"])

    st.markdown(
        '<div class="footer">'
        'AdmitAssist | Independent Academic Project'
        '<br>Not an official university admission portal.'
        '</div>',
        unsafe_allow_html=True
    )


# =====================================
# FEATURE CARDS
# =====================================

def feature_card(title, description):

    st.markdown(
        '<div class="feature-card">'
        f'<h3>{escape(title)}</h3>'
        f'<p>{escape(description)}</p>'
        '</div>',
        unsafe_allow_html=True
    )


# =====================================
# MAIN DASHBOARD
# =====================================

def dashboard():

    user = st.session_state.user

    role = user["role"]

    full_name = user["full_name"]

    # SIDEBAR

    with st.sidebar:

        st.markdown(
            '<div class="sidebar-brand">'
            'AdmitAssist'
            '</div>',
            unsafe_allow_html=True
        )

        st.markdown(
            '<div class="sidebar-subtitle">'
            'INTELLIGENT ADMISSIONS'
            '</div>',
            unsafe_allow_html=True
        )

        st.divider()

        st.write(f"**{full_name}**")

        st.caption(user["email"])

        st.write(f"Role: {role.capitalize()}")

        st.divider()

        if role == "student":

            menu = [
                "Dashboard",
                "Explore Courses",
                "AI Admission Counselling",
                "Eligibility Checker",
                "Submit Application",
                "Upload Documents",
            "Document Correction",
                "Application Status",
            "Verification Results",
            "My Enquiries",
                "Admission FAQ"
            ]

        elif role == "counsellor":

            menu = [
                "Dashboard",
                "Review Applications",
                "Document Verification",
                "Student Enquiries"
            ]

        elif role == "admin":

            menu = [
                "Dashboard",
                "Manage Courses",
                "Manage Users",
                "Manage Applications",
                "AI Agent Monitoring"
            ]

        else:

            st.error("Invalid account role.")

            menu = ["Dashboard"]

        selected_page = st.radio(
            "Navigation",
            menu,
            key="navigation"
        )

        st.divider()

        if st.button("Logout"):

            result = logout_user(
                user["client"]
            )

            if result["success"]:

                st.session_state.clear()

                st.rerun()

            else:

                st.error(
                    "Logout failed. Please try again."
                )

    # =====================================
    # DASHBOARD HOME
    # =====================================

    if selected_page == "Dashboard" and role == "admin":
        show_admin_dashboard(user["client"], user)

    elif selected_page == "Dashboard":

        st.markdown(
            '<div class="welcome-banner">'
            f'<h1>Welcome, {escape(full_name)}!</h1>'
            f'<p>{escape(role.capitalize())} Dashboard'
            ' | AI-Powered Admissions Management</p>'
            '</div>',
            unsafe_allow_html=True
        )

        if role == "student":

            st.subheader("Student Services")

            features = [

                (
                    "Explore Courses",
                    "Discover available undergraduate "
                    "programmes and course information."
                ),

                (
                    "AI Admission Counselling",
                    "Get personalised guidance through "
                    "seven cooperating AI agents."
                ),

                (
                    "Eligibility Checker",
                    "Receive preliminary academic "
                    "eligibility guidance."
                ),

                (
                    "Admission Application",
                    "Complete and submit your "
                    "admission application."
                ),

                (
                    "Document Verification",
                    "Upload supporting sample documents "
                    "for preliminary assessment."
                ),

                (
                    "Application Tracking",
                    "Track your application progress "
                    "and counsellor updates."
                )
            ]

            for start in range(0, len(features), 3):

                columns = st.columns(3)

                for column, feature in zip(
                    columns,
                    features[start:start + 3]
                ):

                    with column:

                        feature_card(
                            feature[0],
                            feature[1]
                        )

            st.subheader("Admission Assistance")

            col1, col2 = st.columns(2)

            with col1:

                feature_card(
                    "Admission FAQ",
                    "Search frequently asked questions "
                    "and receive AI-powered answers."
                )

            with col2:

                feature_card(
                    "Intelligent Multi-Agent System",
                    "Get admission assistance using "
                    "Gemini AI and LangGraph."
                )

        elif role == "counsellor":

            st.subheader("Counsellor Services")

            col1, col2, col3 = st.columns(3)

            with col1:

                feature_card(
                    "Review Applications",
                    "Review student admission applications."
                )

            with col2:

                feature_card(
                    "Document Verification",
                    "Review preliminary document assessments."
                )

            with col3:

                feature_card(
                    "Student Enquiries",
                    "Assist students with admission questions."
                )

            st.caption(
                "Counsellor functionality is under development."
            )

        elif role == "admin":

            st.subheader("Administration Services")

            col1, col2, col3 = st.columns(3)

            with col1:

                feature_card(
                    "Manage Courses",
                    "Maintain programme information."
                )

            with col2:

                feature_card(
                    "Manage Users",
                    "Manage authorised portal accounts."
                )

            with col3:

                feature_card(
                    "AI Agent Monitoring",
                    "Monitor AI agent execution and performance."
                )

            st.caption(
                "Administration functionality is under development."
            )

        st.markdown(
            '<div class="about-box">'
            '<h3>About AdmitAssist</h3>'
            '<p>AdmitAssist is an Agentic AI-based '
            'admissions counselling and document '
            'verification system. It integrates Gemini AI, '
            'LangGraph and Supabase to provide intelligent '
            'admission guidance, preliminary document '
            'assessment and application tracking.</p>'
            '<p>This is an independent academic project '
            'and not an official university portal.</p>'
            '</div>',
            unsafe_allow_html=True
        )

    # =====================================
    # EXPLORE COURSES
    # =====================================

    elif selected_page == "Explore Courses":

        if role == "student":

            show_courses(
                user["client"]
            )

        else:

            st.error("Access denied.")

    # =====================================
    # AI ADMISSION COUNSELLING
    # =====================================

    elif selected_page == "AI Admission Counselling":

        if role == "student":

            show_ai_counselling(
                user["client"],
                user
            )

        else:

            st.error("Access denied.")

    # =====================================
    # ELIGIBILITY CHECKER
    # =====================================

    elif selected_page == "Eligibility Checker":

        if role == "student":

            show_eligibility_checker(
                user["client"]
            )

        else:

            st.error("Access denied.")

    # =====================================
    # SUBMIT APPLICATION
    # =====================================

    elif selected_page == "Submit Application":

        if role == "student":

            show_application_form(
                user["client"],
                user
            )

        else:

            st.error("Access denied.")

    # =====================================
    # UPLOAD DOCUMENTS
    # =====================================

    elif selected_page == "Upload Documents":

        if role == "student":

            show_document_upload(
                user["client"],
                user
            )

        else:

            st.error("Access denied.")

    # =====================================
    # APPLICATION STATUS
    # =====================================

    elif selected_page == "Application Status":

        if role == "student":

            show_application_status(
                user["client"],
                user
            )

        else:

            st.error("Access denied.")

    # =====================================
    # ADMISSION FAQ
    # =====================================

    elif selected_page == "Admission FAQ":

        if role == "student":

            show_admission_faq(
                user["client"]
            )

        else:

            st.error("Access denied.")

    # =====================================
    # COUNSELLOR APPLICATION REVIEW
    # =====================================

    elif selected_page == "Review Applications":

        if role == "counsellor":

            show_review_applications(
                user["client"],
                user
            )

        else:

            st.error("Access denied.")

    # =====================================
    # COUNSELLOR DOCUMENT VERIFICATION
    # =====================================

    elif selected_page == "Document Verification":

        if role == "counsellor":

            show_document_verification(
                user["client"],
                user
            )

        else:

            st.error("Access denied.")

    # =====================================
    # STUDENT VERIFICATION RESULTS
    # =====================================

    elif selected_page == "Verification Results":

        if role == "student":

            show_student_verification(
                user["client"],
                user
            )

        else:

            st.error("Access denied.")

    # =====================================
    # STUDENT ENQUIRIES
    # =====================================

    elif selected_page == "My Enquiries":

        if role == "student":

            show_student_enquiries(
                user["client"],
                user
            )

        else:

            st.error("Access denied.")

    # =====================================
    # COUNSELLOR ENQUIRIES
    # =====================================

    elif selected_page == "Student Enquiries":

        if role == "counsellor":

            show_counsellor_enquiries(
                user["client"],
                user
            )

        else:

            st.error("Access denied.")


    elif selected_page == "Manage Courses":

        if role == "admin":

            show_manage_courses(
                user["client"],
                user
            )

        else:

            st.error("Access denied.")


    elif selected_page == "Manage Users":

        if role == "admin":

            show_manage_users(
                user["client"],
                user
            )

        else:

            st.error("Access denied.")


    elif selected_page == "Manage Applications":

        if role == "admin":

            show_manage_applications(
                user["client"],
                user
            )

        else:

            st.error("Access denied.")


    elif selected_page == "AI Agent Monitoring":

        if role == "admin":

            show_agent_monitoring(
                user["client"],
                user
            )

        else:

            st.error("Access denied.")


    elif selected_page == "Document Correction":

        if role == "student":

            show_document_replacement(
                user["client"],
                user
            )

        else:

            st.error("Access denied.")

    # =====================================
    # REMAINING MODULES
    # =====================================

    else:

        st.title(selected_page)

        st.info(
            "This module is currently under development."
        )

    st.markdown(
        '<div class="footer">'
        'AdmitAssist | Agentic AI Admissions System'
        '</div>',
        unsafe_allow_html=True
    )


# =====================================
# APPLICATION ENTRY POINT
# =====================================

if (
    st.session_state.authenticated
    and st.session_state.user is not None
):

    dashboard()

else:

    authentication_page()
