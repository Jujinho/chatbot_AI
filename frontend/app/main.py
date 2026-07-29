import gradio as gr
from app.components.login_page import login_page
from app.components.register_page import register_page
from app.components.chatbot_page import chatbot_page
from app.components.settings_page import settings_page
from app.components.terms_of_service_page import terms_page
from app.components.admin_page import admin_page
# primary_hue="#000054",
# secondary_hue="#E60028",

theme = gr.themes.Soft(
    primary_hue="red",
    secondary_hue="indigo",
    neutral_hue="neutral",
)

# Main app with multipage routing
with gr.Blocks(title="AI Chatbot System", theme=theme) as demo:
    # Header Section
    with gr.Row(elem_classes="header"):
        with gr.Column(scale=1):
            # Logo on the left
            gr.Image(
                value="http://mams.rmit.edu.au/ywta8fdr0jdhz.jpg",
                label="RMIT Logo",
                show_label=False,
                height=60,
                width=120,
                container=False,
                show_download_button=False,
                show_fullscreen_button=False,
            )

        with gr.Column(scale=2, elem_classes="title-container"):
            # Title in the center
            gr.Markdown(
                "# RMIT Career Chatbot",
            )
            gr.Markdown(
                "Intelligent Career Assistant",
            )

        with gr.Column(scale=1):
            # Right side - can be used for additional elements
            pass

    # Main content area

    with gr.Row(
        variant="panel",
    ):
        # Tabbed Interface
        tabs = gr.TabbedInterface(
            [
                terms_page,
                login_page,
                register_page,
                chatbot_page,
                settings_page,
                admin_page,
            ],
            ["Terms of Service", "Login", "Register", "Chatbot", "Settings", "Admin"],
            theme=theme,
        )

    gr.Markdown("---")  # Separator line

    with gr.Row(elem_classes="footer"):
        gr.Markdown(
            "Configure your profile preferences and chatbot interaction settings in the Settings tab.",
        )
        gr.Markdown(
            "© 2025 RMIT University. All rights reserved. | Privacy Policy | [Terms of Service](#terms-of-service)",
        )
