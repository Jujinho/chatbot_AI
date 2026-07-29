import gradio as gr


terms_content = """
# Terms of Service

## RMIT University Academic Chatbot Platform

---

### 1. Acceptance of Terms

By accessing and using the RMIT University Academic Chatbot Platform ("the Platform"), you acknowledge that you have read, understood, and agree to be bound by these Terms of Service ("Terms"). If you do not agree to these Terms, you must not use the Platform.

### 2. Platform Description

The Platform is an artificial intelligence-powered academic assistance tool designed to provide educational support, course information, and academic guidance to RMIT University students and authorized users.

### 3. User Eligibility

This Platform is intended for:
- Currently enrolled RMIT University students
- RMIT University faculty and staff members
- Authorized academic personnel

You must provide accurate identification and maintain valid RMIT University credentials to access the Platform.

### 4. Chat History and Data Collection Consent

**4.1 Data Collection**
By using this Platform, you expressly consent to the collection, storage, and processing of your chat interactions, including but not limited to:
- Messages sent to the chatbot
- Responses received from the chatbot
- Timestamps of interactions
- User identification information
- Academic queries and related context

**4.2 Purpose of Data Collection**
Your chat history and personal data are collected for the following purposes:
- Improving chatbot performance and accuracy
- Academic research and platform development
- Ensuring compliance with university policies
- Providing personalized academic assistance
- Monitoring platform usage and effectiveness

**4.3 Data Retention**
Chat history and associated data will be retained for a period of [X] years from the date of collection, unless otherwise required by law or university policy.

### 5. Privacy and Confidentiality

**5.1 Privacy Protection**
RMIT University is committed to protecting your privacy in accordance with applicable privacy laws and university policies. Your personal information will be handled in accordance with RMIT's Privacy Policy.

**5.2 Confidentiality Limitations**
While we maintain strict confidentiality protocols, please note that:
- Chat interactions may be monitored for quality assurance purposes
- Data may be shared with authorized RMIT University personnel
- Information may be disclosed if required by law or university policy

### 6. Acceptable Use Policy

**6.1 Permitted Uses**
You may use the Platform for:
- Academic research and study assistance
- Course-related inquiries
- General educational support
- Legitimate academic purposes

**6.2 Prohibited Uses**
You must not use the Platform for:
- Sharing inappropriate, offensive, or illegal content
- Attempting to circumvent security measures
- Commercial purposes without authorization
- Academic misconduct or cheating
- Harassment or abuse of other users
- Violation of university policies or codes of conduct

### 7. Intellectual Property

**7.1 Platform Content**
All content, features, and functionality of the Platform are owned by RMIT University and are protected by intellectual property laws.

**7.2 User-Generated Content**
By using the Platform, you grant RMIT University a non-exclusive, royalty-free license to use, modify, and distribute any content you provide through the Platform for educational and research purposes.

### 8. Disclaimers and Limitations

**8.1 Academic Advice**
The Platform provides general academic assistance and should not be considered as official academic advice. Users are responsible for verifying information and consulting with appropriate academic advisors when necessary.

**8.2 Platform Availability**
RMIT University does not guarantee uninterrupted access to the Platform. The Platform may be temporarily unavailable due to maintenance, updates, or technical issues.

**8.3 Limitation of Liability**
To the maximum extent permitted by law, RMIT University shall not be liable for any direct, indirect, incidental, or consequential damages arising from the use of the Platform.

### 9. Modifications to Terms

RMIT University reserves the right to modify these Terms at any time. Users will be notified of significant changes through the Platform or via email. Continued use of the Platform after modifications constitutes acceptance of the updated Terms.

### 10. Termination

RMIT University reserves the right to suspend or terminate access to the Platform for users who violate these Terms or engage in inappropriate conduct.

### 11. Governing Law

These Terms are governed by the laws of Victoria, Australia, and any disputes arising from these Terms shall be subject to the exclusive jurisdiction of the courts of Victoria.

### 12. Contact Information

For questions regarding these Terms of Service, please contact:
- **Email:**
- **Address:**
- **Phone:**

---

**By using the RMIT University Academic Chatbot Platform, you acknowledge that you have read, understood, and agree to be bound by these Terms of Service.**
"""

with gr.Blocks(title="Terms of Service") as terms_page:
    gr.Markdown(terms_content)

    # Add a checkbox for users to acknowledge they've read the terms
    with gr.Group():
        gr.Markdown("### Acknowledgment")
        acknowledgment_checkbox = gr.Checkbox(
            label="I have read and agree to the Terms of Service", value=False
        )

        # Add a button to proceed (could be used for navigation)
        proceed_button = gr.Button("I Understand", variant="primary", interactive=False)

        # Make the button interactive only when checkbox is checked
        def update_button_state(checked):
            return gr.update(interactive=checked)

        acknowledgment_checkbox.change(
            fn=update_button_state,
            inputs=[acknowledgment_checkbox],
            outputs=[proceed_button],
        )
