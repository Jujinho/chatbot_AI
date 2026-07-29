import gradio as gr
from app.handlers.auth import register


def handle_register(email, password, confirm_password):
    if not email or not password or not confirm_password:
        return gr.update(visible=True, value="Please fill in all fields")

    if password != confirm_password:
        return gr.update(visible=True, value="Passwords do not match")

    try:
        result = register(email, password)
        if isinstance(result, dict) and result.get("success"):
            return gr.update(
                visible=True, value=result["message"] + " You can now login."
            )
        else:
            return gr.update(
                visible=True, value=f"Registration failed: \n{result['message']}"
            )
    except Exception as e:
        return gr.update(visible=True, value=f"Error: {str(e)}")


with gr.Blocks(title="Register") as register_page:
    gr.Markdown("# Create Account")
    gr.Markdown("Please fill in the details to create your account.")

    with gr.Row():
        with gr.Column(scale=1):
            pass
        with gr.Column(scale=2):
            register_email = gr.Textbox(
                label="Email", placeholder="Enter your email", type="email"
            )
            register_password = gr.Textbox(
                label="Password", placeholder="Enter your password", type="password"
            )
            confirm_password = gr.Textbox(
                label="Confirm Password",
                placeholder="Confirm your password",
                type="password",
            )

            with gr.Row():
                register_button = gr.Button("Register", variant="primary", size="lg")

            register_status_text = gr.Textbox(
                label="Status", interactive=False, visible=False
            )

        with gr.Column(scale=1):
            pass

    # Event handlers for register page
    register_button.click(
        fn=handle_register,
        inputs=[register_email, register_password, confirm_password],
        outputs=register_status_text,
    )
