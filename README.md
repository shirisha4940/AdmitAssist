
# AdmitAssist

## Agentic AI-Based Admissions Counselling and Document Verification System

AdmitAssist is an intelligent admission assistance platform developed as a BCA final-semester academic project. It uses a multi-agent AI architecture to assist students and admission counsellors.

## Project Features

### Student Portal
- Student registration and authentication
- University programme exploration
- AI admission counselling
- Eligibility guidance
- Online application submission
- Secure document upload
- Document correction and resubmission
- Application status tracking
- Verification results
- Student enquiries and admission FAQs

### Counsellor Portal
- Review student applications
- Human document verification
- Approve or reject applications
- Request document corrections
- Respond to student enquiries
- Handle AI escalations

### Administrator Portal
- System analytics dashboard
- Course management
- User and role management
- Application monitoring
- AI agent performance monitoring
- Execution history and workflow tracking

## Multi-Agent Architecture

AdmitAssist implements seven cooperating AI agents:

1. Supervisor Agent
2. Course Counselling Agent
3. Eligibility Checker Agent
4. Document Verification Agent
5. Application Tracking Agent
6. Admission FAQ Agent
7. Verification Agent

LangGraph coordinates agent routing, specialist execution,
response verification and human-review requirements.

## Technologies Used

- Python 3.13
- Streamlit
- LangGraph
- LangChain
- Google Gemini AI
- Supabase
- PostgreSQL
- Supabase Authentication
- Supabase Storage
- Pandas
- PyMuPDF
- Git and GitHub
- Streamlit Community Cloud

## Security Features

- Role-based access control
- Row Level Security
- Private document storage
- Environment variable protection
- Human-controlled application approval
- Document replacement history

## Installation

Clone the repository:

    git clone https://github.com/shirisha4940/AdmitAssist.git

Navigate to the project:

    cd AdmitAssist

Create a virtual environment:

    python -m venv venv

Activate the environment on Windows:

    venv\Scripts\activate

Install dependencies:

    pip install -r requirements.txt

Configure environment variables for Supabase and Gemini.

A compatible Supabase database schema, storage bucket,
authentication configuration and access policies are required.

Run the application:

    streamlit run app.py

## Live Application

https://admitassist-shirisha.streamlit.app/

## GitHub Repository

https://github.com/shirisha4940/AdmitAssist

## Limitations

- University eligibility information requires official confirmation.
- AI analysis does not guarantee document authenticity.
- Final admission decisions require human review.
- Email verification is disabled for academic testing.
- Execution success rate does not measure AI accuracy.
- Use fictional documents for testing.

## Future Enhancements

- OCR-based document extraction
- Official university admission system integration
- Automated email notifications
- Multilingual admission counselling
- Programme-specific document requirements
- Enhanced AI evaluation and security testing

## Disclaimer

AdmitAssist is an independent academic project inspired by
Chanakya University admission processes. It is not an official
university admission portal.

