
import streamlit as st
from pypdf import PdfReader

from backend.chatbot import get_ai_response
from backend.document_retriever import (
    create_vector_database,
    search_documents
)
from backend.career_agent import career_agent


# PAGE CONFIGURATION

st.set_page_config(
    page_title="AI Career & Interview Assistant",
    page_icon="🎓",
    layout="wide"
)

st.title("🎓 AI Career & Interview Assistant")

st.write(
    "Your personal AI assistant for career guidance, "
    "resume analysis and interview preparation."
)


# SIDEBAR NAVIGATION

st.sidebar.title("Navigation")

option = st.sidebar.selectbox(
    "Choose an option",
    [
        "Home",
        "Career Guidance",
        "Resume Analyzer",
        "Mock Interview",
        "Ask AI",
        "AI Career Agent"
    ]
)


# HOME PAGE

if option == "Home":

    st.header("Welcome to Your Career Assistant")

    st.write(
        "Explore career opportunities and improve "
        "your interview skills with AI."
    )

    st.info("Choose an option from the sidebar.")

    st.subheader("Project Features")

    st.write("1. AI Career Guidance")
    st.write("2. Resume Analyzer with RAG")
    st.write("3. AI Mock Interview")
    st.write("4. Career-related AI Chatbot")
    st.write("5. AI Career Agent")


# CAREER GUIDANCE

elif option == "Career Guidance":

    st.header("Career Guidance")

    skills = st.text_input(
        "Enter your technical skills",
        placeholder="Python, SQL, ML, DL"
    )

    if st.button("Get Career Suggestions"):

        if skills.strip():

            skill_text = skills.lower()

            st.subheader("Recommended Fresher Job Roles")

            found = False

            if "python" in skill_text:
                st.success("Junior Python Developer")
                found = True

            if "sql" in skill_text:
                st.success("Junior SQL Developer / Data Analyst")
                found = True

            if "machine learning" in skill_text or "ml" in skill_text:
                st.success("Machine Learning Trainee")
                found = True

            if "deep learning" in skill_text or "dl" in skill_text:
                st.success("Deep Learning Trainee")
                found = True

            if "genai" in skill_text or "generative ai" in skill_text:
                st.success("Generative AI Associate")
                found = True

            if not found:
                st.info(
                    "Explore entry-level roles related to your skills."
                )

            st.write("Entered skills:", skills)

        else:
            st.warning("Please enter your skills.")


# RESUME ANALYZER WITH RAG

elif option == "Resume Analyzer":

    st.header("📄 AI Resume Analyzer with RAG")

    uploaded_file = st.file_uploader(
        "Upload your resume (PDF)",
        type=["pdf"]
    )

    if uploaded_file:

        try:

            reader = PdfReader(uploaded_file)

            resume_text = ""

            for page in reader.pages:
                resume_text += page.extract_text() or ""

            if resume_text.strip():

                st.success("Resume uploaded successfully!")

                with st.expander("View Resume Text"):
                    st.text(resume_text)

                if st.button("Build Resume Knowledge Base"):

                    with st.spinner("Creating embeddings..."):

                        index, chunks = create_vector_database(
                            resume_text
                        )

                        st.session_state.resume_index = index
                        st.session_state.resume_chunks = chunks
                        st.session_state.resume_filename = uploaded_file.name

                    if index is not None:
                        st.success("Resume knowledge base created!")
                    else:
                        st.warning("Could not create knowledge base.")

                if (
                    st.session_state.get("resume_index") is not None
                    and st.session_state.get("resume_filename")
                    == uploaded_file.name
                ):

                    st.subheader("Ask Questions About Your Resume")

                    resume_question = st.text_input(
                        "Enter your question",
                        placeholder="What are my technical skills?"
                    )

                    if st.button("Search Resume"):

                        if resume_question.strip():

                            with st.spinner("Searching your resume..."):

                                relevant_chunks = search_documents(
                                    resume_question,
                                    st.session_state.resume_index,
                                    st.session_state.resume_chunks
                                )

                            if relevant_chunks:

                                st.subheader(
                                    "Relevant Information Found in Your Resume"
                                )

                                for chunk in relevant_chunks:
                                    st.info(chunk)

                                context = "\n".join(relevant_chunks)

                                prompt = (
                                    "You are an expert career guidance assistant. "
                                    "Use the resume information to understand "
                                    "the candidate's current skills and projects. "
                                    "Answer questions using the resume where possible. "
                                    "If the user asks for career improvement suggestions, "
                                    "you may recommend additional skills based on "
                                    "the target role. Clearly separate existing skills "
                                    "from recommended skills. Use simple English.\n\n"
                                    "Resume information:\n"
                                    + context
                                    + "\n\nQuestion: "
                                    + resume_question
                                )

                                with st.spinner("Generating AI answer..."):

                                    answer = get_ai_response(prompt)

                                st.subheader("Resume-Based Answer")
                                st.write(answer)

                            else:
                                st.info("No relevant information found.")

                        else:
                            st.warning("Please enter your question.")

                if st.button("Analyze Full Resume"):

                    prompt = (
                        "Analyze this fresher resume. Identify skills, "
                        "strengths, missing skills and improvements. "
                        "Use simple English.\n\n"
                        + resume_text
                    )

                    with st.spinner("Analyzing resume..."):

                        answer = get_ai_response(prompt)

                    st.subheader("Resume Analysis")
                    st.write(answer)

            else:

                st.warning(
                    "No readable text found. Upload a text-based PDF."
                )

        except Exception as error:

            st.error("Unable to read or process the PDF.")
            st.write(str(error))


# MOCK INTERVIEW

elif option == "Mock Interview":

    st.header("🎤 AI Mock Interview")

    role = st.text_input(
        "Enter your target job role",
        placeholder="Python Developer"
    )

    if "interview_question" not in st.session_state:
        st.session_state.interview_question = ""

    if st.button("Generate Interview Question"):

        if role.strip():

            prompt = (
                "Ask one beginner-level interview question "
                "for a fresher applying for "
                + role
                + ". Give only one question."
            )

            with st.spinner("Generating question..."):

                st.session_state.interview_question = (
                    get_ai_response(prompt)
                )

        else:
            st.warning("Please enter a job role.")

    if st.session_state.interview_question:

        st.subheader("Interview Question")

        st.write(st.session_state.interview_question)

        answer = st.text_area(
            "Type your answer",
            height=150
        )

        if st.button("Submit My Answer"):

            if answer.strip():

                prompt = (
                    "Evaluate this fresher's interview answer. "
                    "Give feedback, corrections and a better "
                    "sample answer in simple English.\n"
                    "Question: "
                    + st.session_state.interview_question
                    + "\nAnswer: "
                    + answer
                )

                with st.spinner("Evaluating answer..."):

                    feedback = get_ai_response(prompt)

                st.subheader("Interview Feedback")
                st.write(feedback)

            else:
                st.warning("Please enter your answer.")


# ASK AI

elif option == "Ask AI":

    st.header("Ask AI")

    question = st.text_input(
        "Enter your career-related question",
        placeholder="How can I prepare for a Python interview?"
    )

    if st.button("Get Answer"):

        if question.strip():

            with st.spinner("AI is thinking..."):

                answer = get_ai_response(question)

            st.subheader("AI Response")
            st.write(answer)

        else:
            st.warning("Please enter your question.")


# AI CAREER AGENT

elif option == "AI Career Agent":

    st.header("🤖 AI Career Agent")

    st.write(
        "Enter your skills to get personalized career recommendations."
    )

    skills = st.text_input(
        "Enter your skills",
        placeholder="Python, SQL, Machine Learning"
    )

    if st.button("Get Career Recommendations"):

        if skills.strip():

            with st.spinner("AI Agent is analyzing your skills..."):

                result = career_agent(skills)

            st.subheader("Career Recommendations")
            st.write(result)

        else:
            st.warning("Please enter your skills.")
