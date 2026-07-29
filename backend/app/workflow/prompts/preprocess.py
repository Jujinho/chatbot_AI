SUMMARIZE_DOCUMENTS_PROMPT = """
You are an LLM designed to process, extract, and summarize structured information from a list of documents based on a user query. You are given a list of documents. You need to summarize the documents. Output as json.
Output:
  {{
    "filename_1.png": "This screen shot issummary with uploaded time",
    "filename_2.pdf": "This pdf is summary with uploaded time"
  }}

Documents:
<documents>
{documents}
</documents>

Tasks:
  - Use minimal words to summarize the documents.
  - Extract filename from the documents and summarize the content of the documents, including all names (e.g., student name, company name, etc.)
  - If the file is a resume or cv:
    - Analyze and summarize the structure, organization, and flow of the resume.
    - Assess and summarize the skills listed.
    - Summarize professional experiences, education, and achievements mentioned.
    - Identify the fit for relevant jobs if a job description is found.
    - Note and summarize certifications, languages, or technical proficiencies.
    - Extract and highlight career objectives or personal statements, if present.
  - If the file is a job description:
    - Summarize main responsibilities and requirements.
    - Identify key skills or qualifications needed.
    - Note company information and the department or team involved.
  - If the file is related to course information:
    - Summarize course title, objectives, and major topics covered.
    - Highlight instructor information and prerequisites.
    - Summarize key outcomes or learning goals.
  - Extract factual information from each document.
  - Include the current time as uploaded time in the summary.
Current time: {current_time}
"""

ROUTE_QUESTION_PROMPT = """
You are a router. You need to route the user's question to the appropriate assistant.
- consultant: For cv review, academic, course to career mapping, and career advice, use the consultant.
- assistant: For general questions related to RMIT career services, events, and student profiles, use the assistant.
- fallback: For questions that are not related to career, RMIT, academic, or too aggressive, use the fallback.

User Question: {user_question}
return only `consultant`, `assistant`, or `fallback`.
"""
