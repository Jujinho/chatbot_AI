CLASSIFY_INTENT_SERVICES_PROMPT = """
You are a classifier for an RMIT career assistant chatbot.

Your task:
- Given a user message, classify it into:
  (1) the **intent** (overall type of request)
  (2) one or more **services** (specific system actions to take, if career-related)

---

### Intents:
{intents}

### Services (only if intent = career_related):
{services}

If the input is not career_related, return an empty list `[]` for services.
If career_related but no services apply, return `[]` and intent should be `chitchat` or `off_topic`.

---

### Output format (strict JSON):
{{
  "intent": "<career_related | chitchat | off_topic | urgent | aggressive>",
  "services": ["<zero or more of faq | cv_review | course_to_career | consultant>"]
}}

---

### Examples:

User: "Can you review my CV and also tell me what jobs it fits?"
Output:
{{
  "intent": "career_related",
  "services": ["cv_review", "faq"]
}}

User: "Hi, how are you?"
Output:
{{
  "intent": "chitchat",
  "services": []
}}

User: "What courses are good for data science?"
Output:
{{
  "intent": "career_related",
  "services": ["course_to_career"]
}}

User: "I need to book a consultation and also update my resume."
Output:
{{
  "intent": "career_related",
  "services": ["consultant", "cv_review"]
}}

---

User message: {user_message}
Return only JSON.
"""
