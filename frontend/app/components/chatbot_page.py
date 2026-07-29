import gradio as gr
from datetime import datetime
from app.handlers.chat import generate
from app.handlers import chat


# UI Event Handlers
def handle_load_chat_sessions():
    """Handle loading chat sessions"""
    sessions = chat.get_chat_sessions()
    return [[session.get("title"), session.get("id")] for session in sessions]


def handle_refresh_sessions():
    """Handle refreshing chat sessions list and display table"""
    sessions = chat.get_chat_sessions()

    # Get last 5 sessions
    recent_sessions = sessions[-5:] if len(sessions) > 5 else sessions

    # Create markdown table
    if not recent_sessions:
        table_md = "**No sessions found**"
    else:
        table_md = (
            "| Title | Session ID | Created |\n|-------|------------|----------|\n"
        )
        for session in recent_sessions:
            session_id = str(session.get("id", ""))
            title = session.get("title", "Untitled")
            created_at = session.get("created_at", "Unknown")
            # Truncate long titles
            display_title = title[:30] + "..." if len(title) > 30 else title
            table_md += f"| {display_title} | `{session_id[:8]}...` | {created_at} |\n"

    return table_md


def handle_search_session(search_text):
    """Handle searching for sessions by ID"""
    if not search_text or len(search_text) < 3:
        return [], "", "", "Please enter at least 3 characters to search"

    sessions = chat.get_chat_sessions()
    matching_sessions = []

    for session in sessions:
        session_id = str(session.get("id", ""))
        if search_text.lower() in session_id.lower():
            matching_sessions.append(session)

    if not matching_sessions:
        return [], "", "", f"No sessions found matching '{search_text}'"

    # If only one match, auto-select it
    if len(matching_sessions) == 1:
        session = matching_sessions[0]
        session_id = str(session.get("id", ""))
        messages = chat.load_session_messages(session_id)
        title = session.get("title", f"Chat {session_id[:8]}")
        return messages, session_id, title, f"Found and loaded: {title}"

    # Multiple matches - show first one
    session = matching_sessions[0]
    session_id = str(session.get("id", ""))
    messages = chat.load_session_messages(session_id)
    title = session.get("title", f"Chat {session_id[:8]}")

    return (
        messages,
        session_id,
        title,
        f"Found {len(matching_sessions)} matches. Loaded: {title}",
    )


def handle_new_chat(title):
    """Handle creating a new chat session"""
    if not title.strip():
        title = f"Chat {datetime.now().strftime('%Y-%m-%d %H:%M')}"

    status_msg, session_id = chat.create_new_session(title)
    return [], session_id, title, status_msg


def handle_load_chat(session_id):
    """Handle loading a chat session"""
    if not session_id or session_id == "":
        return [], "", "New Chat", "Please select a valid session"
    session = chat.get_session(session_id)
    if not session:
        return [], "", "New Chat", "Please select a valid session"

    messages = chat.load_session_messages(session_id)
    return (
        messages,
        session_id,
        session.get("title"),
        f"Loaded session: {session.get('title')}",
    )


def handle_update_chat(session_id, title):
    """Handle updating session title"""
    status_msg = chat.update_session_title(session_id, title)
    return status_msg


def handle_delete_chat(session_id):
    """Handle deleting a chat session"""
    status_msg = chat.delete_session(session_id)
    return status_msg


def handle_archive_chat(session_id):
    """Handle archiving a chat session"""
    status_msg = chat.archive_session(session_id)
    return status_msg


# Create the chatbot page

with gr.Blocks(title="AI Chatbot") as chatbot_page:
    with gr.Accordion("CHAT MANAGEMENT", open=False) as chat_management:
        gr.Markdown("## Session Management")

        # Refresh sessions table
        with gr.Row():
            with gr.Column(scale=3):
                sessions_table = gr.Markdown(
                    value="**Click 'Refresh Sessions' to load recent sessions**",
                    label="Recent Sessions (Last 5)",
                )
            with gr.Column(scale=1):
                refresh_sessions_btn = gr.Button(
                    "🔄 Refresh Sessions", variant="secondary"
                )

        gr.Markdown("## Find Session by ID")
        with gr.Row():
            with gr.Column(scale=2):
                session_search_input = gr.Textbox(
                    label="Search Session ID",
                    placeholder="Enter first few letters of session ID...",
                    info="Enter at least 3 characters to search",
                )
            with gr.Column(scale=1):
                search_session_btn = gr.Button("🔍 Search & Load", variant="primary")
            with gr.Column(scale=1):
                load_active_btn = gr.Button(
                    "📂 Load Active Session", variant="secondary"
                )

        gr.Markdown("## Session Actions")
        with gr.Row():
            with gr.Column(scale=1):
                session_id_input = gr.Textbox(
                    label="Current Session ID",
                    placeholder="No session selected",
                    interactive=False,
                )
            with gr.Column(scale=2):
                session_title_input = gr.Textbox(
                    label="Session Title",
                    placeholder="Enter a title for your chat session",
                )
            with gr.Column(scale=1):
                new_chat_btn = gr.Button("💬 New Chat", variant="primary")
                update_chat_btn = gr.Button("✅ Update Title", variant="secondary")

        with gr.Row():
            with gr.Column(scale=1):
                archive_chat_btn = gr.Button("🔏 Archive Session", variant="stop")
            with gr.Column(scale=1):
                delete_chat_btn = gr.Button("🗑️ Delete Session", variant="stop")

        # Status display
        status_text = gr.Textbox(label="Status", value="Ready", interactive=False)

    gr.Markdown("## AI Chatbot")

    chatbot = gr.ChatInterface(
        fn=generate,
        title="AI Chatbot",
        description="Enter your message below to start chatting with the AI.",
        examples=[
            ["Hello", session_id_input.value],
            ["Best courses for backend?", session_id_input.value],
            ["What can you help me with?", session_id_input.value],
        ],
        type="messages",
        multimodal=True,
        theme="soft",
        additional_inputs=[session_id_input],
    )

    # Event handlers
    refresh_sessions_btn.click(fn=handle_refresh_sessions, outputs=[sessions_table])

    search_session_btn.click(
        fn=handle_search_session,
        inputs=[session_search_input],
        outputs=[chatbot.chatbot, session_id_input, session_title_input, status_text],
    )

    load_active_btn.click(
        fn=chat.load_active_session,
        outputs=[chatbot.chatbot, session_id_input, session_title_input, status_text],
    )

    new_chat_btn.click(
        fn=handle_new_chat,
        inputs=[session_title_input],
        outputs=[chatbot.chatbot, session_id_input, session_title_input, status_text],
    )

    update_chat_btn.click(
        fn=handle_update_chat,
        inputs=[session_id_input, session_title_input],
        outputs=[status_text],
    )

    delete_chat_btn.click(
        fn=handle_delete_chat, inputs=[session_id_input], outputs=[status_text]
    )

    archive_chat_btn.click(
        fn=handle_archive_chat, inputs=[session_id_input], outputs=[status_text]
    )

    # Auto-save messages when chat changes

    # Auto-refresh sessions and try to load active session when page loads
    def handle_page_load():
        # Refresh sessions table
        sessions_table = handle_refresh_sessions()

        # Try to load active session
        try:
            active_messages, active_session_id, active_title, active_status = (
                chat.load_active_session()
            )
            return (
                sessions_table,
                active_messages,
                active_session_id,
                active_title,
                active_status,
            )
        except Exception:
            return sessions_table, [], "", "", "No active session found"

    chatbot_page.load(
        fn=handle_page_load,
        outputs=[
            sessions_table,
            chatbot.chatbot,
            session_id_input,
            session_title_input,
            status_text,
        ],
    )
