import gradio as gr
from app.handlers.auth import login, logout
from app.handlers.token import save_token_to_file, clear_token


def handle_login(email, password):
    if not email or not password:
        return gr.update(visible=True, value="Please fill in all fields")

    try:
        result = login(email, password)
        if result.get("success"):
            # Extract token from response
            token = result.get("message", {}).get("access_token")
            if token:
                # Automatically save the token
                save_result = save_token_to_file(token)
                return gr.update(
                    visible=True,
                    value=f"Login successful! {save_result}\n\nYou can now access the Chatbot page.",
                )
            else:
                return gr.update(
                    visible=True,
                    value="Login successful but no token received. Please contact support.",
                )
        else:
            return gr.update(
                visible=True,
                value=f"Login failed: {result.get('message', 'Unknown error')}",
            )
    except Exception as e:
        return gr.update(visible=True, value=f"Error: {str(e)}")


def handle_logout():
    try:
        # Call backend logout
        logout()
        # Clear local token
        clear_result = clear_token()
        return gr.update(visible=True, value=f"Logged out successfully! {clear_result}")
    except Exception as e:
        return gr.update(visible=True, value=f"Logout error: {str(e)}")


with gr.Blocks(title="Login") as login_page:
    gr.Markdown("# Welcome Back!")
    gr.Markdown("Please login to access the chatbot.")

    with gr.Row():
        with gr.Column(scale=1):
            pass
        with gr.Column(scale=2):
            login_email = gr.Textbox(
                label="Email", placeholder="Enter your email", type="email"
            )
            login_password = gr.Textbox(
                label="Password", placeholder="Enter your password", type="password"
            )

            with gr.Row():
                login_button = gr.Button("Login", variant="primary", size="lg")
                logout_button = gr.Button("Logout", variant="secondary", size="lg")

            login_status_text = gr.Textbox(
                label="Status", interactive=False, visible=False
            )

        with gr.Column(scale=1):
            pass

    # Event handlers for login page
    login_button.click(
        fn=handle_login, inputs=[login_email, login_password], outputs=login_status_text
    )

    logout_button.click(fn=handle_logout, outputs=login_status_text)
