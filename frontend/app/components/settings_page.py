import gradio as gr
from app.handlers.auth import (
    get_profile,
    get_enrollments,
    update_bio,
    update_psychometric_result,
    update_password,
)


def load_user_profile():
    """Load user profile data from API"""
    try:
        result = get_profile()
        if result.get("success"):
            return result["data"]
        else:
            return {
                "name": "Unknown",
                "email": "Unknown",
                "student_id": "Unknown",
                "program": "Unknown",
                "bio": "",
                "psychometric_result": "",
            }
    except Exception as e:
        print(f"Error loading profile: {e}")
        return {
            "name": "Unknown",
            "email": "Unknown",
            "student_id": "Unknown",
            "program": "Unknown",
            "bio": "",
            "psychometric_result": "",
        }


def format_profile_markdown(profile_data):
    """Format profile data as markdown"""
    markdown = f"""# User Profile

## Personal Information
- **Name:** {profile_data.get("name", "Unknown")}
- **Email:** {profile_data.get("email", "Unknown")}
- **Student ID:** {profile_data.get("student_id", "Unknown")}
- **Program:** {profile_data.get("program", "Unknown")}

## Bio
{profile_data.get("bio", "No bio provided")}

## Psychometric Result
{profile_data.get("psychometric_result", "No psychometric result provided")}
"""
    return markdown


def load_user_enrollments():
    """Load user enrollments from API"""
    try:
        result = get_enrollments()
        if result.get("success"):
            return result["data"]
        else:
            return []
    except Exception as e:
        print(f"Error loading enrollments: {e}")
        return []


def handle_bio_update(bio):
    """Handle bio updates"""
    try:
        result = update_bio(bio)
        if result.get("success"):
            # Refresh profile data after successful update
            profile_data = load_user_profile()
            updated_markdown = format_profile_markdown(profile_data)
            return (
                gr.update(visible=True, value="Bio updated successfully!"),
                gr.update(value=updated_markdown),
            )
        else:
            return (
                gr.update(
                    visible=True,
                    value=f"Bio update failed: {result.get('message', 'Unknown error')}",
                ),
                gr.update(),
            )
    except Exception as e:
        return (
            gr.update(visible=True, value=f"Error updating bio: {str(e)}"),
            gr.update(),
        )


def handle_psychometric_update(psychometric_result):
    """Handle psychometric result updates"""
    try:
        result = update_psychometric_result(psychometric_result)
        if result.get("success"):
            # Refresh profile data after successful update
            profile_data = load_user_profile()
            updated_markdown = format_profile_markdown(profile_data)
            return (
                gr.update(
                    visible=True, value="Psychometric result updated successfully!"
                ),
                gr.update(value=updated_markdown),
            )
        else:
            return (
                gr.update(
                    visible=True,
                    value=f"Psychometric result update failed: {result.get('message', 'Unknown error')}",
                ),
                gr.update(),
            )
    except Exception as e:
        return (
            gr.update(
                visible=True, value=f"Error updating psychometric result: {str(e)}"
            ),
            gr.update(),
        )


def handle_password_update(current_password, new_password, confirm_password):
    """Handle password updates"""
    if not current_password or not new_password or not confirm_password:
        return gr.update(visible=True, value="All password fields are required")

    if new_password != confirm_password:
        return gr.update(visible=True, value="New passwords do not match")

    if len(new_password) < 8:
        return gr.update(
            visible=True, value="New password must be at least 8 characters long"
        )

    try:
        result = update_password(current_password, new_password)
        if result.get("success"):
            return gr.update(visible=True, value="Password updated successfully!")
        else:
            return gr.update(
                visible=True,
                value=f"Password update failed: {result.get('message', 'Unknown error')}",
            )
    except Exception as e:
        return gr.update(visible=True, value=f"Error updating password: {str(e)}")


def refresh_profile():
    """Refresh profile data from API"""
    try:
        profile_data = load_user_profile()
        updated_markdown = format_profile_markdown(profile_data)
        return (
            gr.update(value=updated_markdown),
            gr.update(value=profile_data.get("bio", "")),
            gr.update(value=profile_data.get("psychometric_result", "")),
        )
    except Exception as e:
        return (
            gr.update(value=f"Error loading profile: {str(e)}"),
            gr.update(),
            gr.update(),
        )


# Create the settings page
with gr.Blocks(title="Settings") as settings_page:
    gr.Markdown("# User Settings")
    gr.Markdown("View and update your profile information")

    # Load profile data
    profile_data = load_user_profile()
    enrollments_data = load_user_enrollments()
    profile_markdown = format_profile_markdown(profile_data)

    # Profile Information Section
    with gr.Group():
        gr.Markdown("## Profile Information")

        with gr.Row():
            with gr.Column(scale=1):
                pass
            with gr.Column(scale=2):
                # Display profile as markdown with refresh button
                with gr.Row():
                    gr.Markdown("### Profile")
                    refresh_btn = gr.Button("🔄 Refresh", size="sm")

                profile_display = gr.Markdown(value=profile_markdown, label="Profile")

                # Editable fields
                bio = gr.Textbox(
                    label="Bio",
                    placeholder="Tell us about yourself...",
                    lines=3,
                    value=profile_data.get("bio", ""),
                )

                psychometric_result = gr.Textbox(
                    label="Psychometric Result",
                    placeholder="Enter your psychometric assessment result...",
                    lines=2,
                    value=profile_data.get("psychometric_result", ""),
                )

                bio_update_btn = gr.Button("Update Bio", variant="primary")
                psychometric_update_btn = gr.Button(
                    "Update Psychometric Result", variant="primary"
                )

                bio_status = gr.Textbox(
                    label="Status", interactive=False, visible=False
                )
                psychometric_status = gr.Textbox(
                    label="Status", interactive=False, visible=False
                )

            with gr.Column(scale=1):
                pass

    # Enrollments Section
    with gr.Group():
        gr.Markdown("## Course Enrollments")

        with gr.Row():
            with gr.Column(scale=1):
                pass
            with gr.Column(scale=2):
                if enrollments_data:
                    # Create a table-like display for enrollments
                    enrollment_text = (
                        "| Course Code | Course Name | Semester | Status |\n"
                    )
                    enrollment_text += (
                        "|-------------|-------------|----------|--------|\n"
                    )

                    for enrollment in enrollments_data:
                        course_code = enrollment.get("code", "N/A")
                        course_name = enrollment.get("name", "N/A")
                        enrolled_semester = enrollment.get("enrolled_semester", "N/A")
                        status = enrollment.get("status", "N/A")

                        enrollment_text += f"| {course_code} | {course_name} | {enrolled_semester} | {status} |\n"

                    enrollments_display = gr.Markdown(enrollment_text)
                else:
                    enrollments_display = gr.Markdown("No enrollments found.")

            with gr.Column(scale=1):
                pass

    # Password Update Section
    with gr.Group():
        gr.Markdown("## Change Password")

        with gr.Row():
            with gr.Column(scale=1):
                pass
            with gr.Column(scale=2):
                current_password = gr.Textbox(
                    label="Current Password",
                    placeholder="Enter your current password",
                    type="password",
                )

                new_password = gr.Textbox(
                    label="New Password",
                    placeholder="Enter new password (min 8 characters)",
                    type="password",
                )

                confirm_password = gr.Textbox(
                    label="Confirm New Password",
                    placeholder="Confirm your new password",
                    type="password",
                )

                password_update_btn = gr.Button("Update Password", variant="primary")
                password_status = gr.Textbox(
                    label="Status", interactive=False, visible=False
                )

            with gr.Column(scale=1):
                pass

    # Event handlers
    refresh_btn.click(
        fn=refresh_profile,
        inputs=[],
        outputs=[profile_display, bio, psychometric_result],
    )

    bio_update_btn.click(
        fn=handle_bio_update,
        inputs=[bio],
        outputs=[bio_status, profile_display],
    )

    psychometric_update_btn.click(
        fn=handle_psychometric_update,
        inputs=[psychometric_result],
        outputs=[psychometric_status, profile_display],
    )

    password_update_btn.click(
        fn=handle_password_update,
        inputs=[current_password, new_password, confirm_password],
        outputs=password_status,
    )
