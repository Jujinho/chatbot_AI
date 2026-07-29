import gradio as gr
import json
import os
from app.handlers.api import get_api_client

# Local file to store documents
DOCUMENTS_CACHE_FILE = "documents_cache.json"


def get_documents():
    """Get all documents from the admin API"""
    try:
        client = get_api_client()
        response = client.get("/admin/documents")
        if response.status_code in [200, 201]:
            return {"success": True, "data": response.json()}
        else:
            return {"success": False, "message": "Failed to fetch documents"}
    except Exception as e:
        print(f"Get documents error: {e}")
        return {"success": False, "message": f"Error: {str(e)}"}


def load_documents_from_file():
    """Load documents from local file"""
    try:
        if os.path.exists(DOCUMENTS_CACHE_FILE):
            with open(DOCUMENTS_CACHE_FILE, "r") as f:
                return json.load(f)
        else:
            return []
    except Exception as e:
        print(f"Error loading documents from file: {e}")
        return []


def save_documents_to_file(documents):
    """Save documents to local file"""
    try:
        with open(DOCUMENTS_CACHE_FILE, "w") as f:
            json.dump(documents, f, indent=2)
        return True
    except Exception as e:
        print(f"Error saving documents to file: {e}")
        return False


def load_documents_to_cache():
    """Load documents from API and save to local file"""
    result = get_documents()
    if result.get("success"):
        documents = result["data"]
        save_documents_to_file(documents)
        return documents
    else:
        return load_documents_from_file()


def find_document_by_partial_id(partial_id):
    """Find document by partial ID match"""
    if not partial_id or len(partial_id) < 2:
        return None, "Please enter at least 2 characters"

    documents = load_documents_from_file()
    partial_id_lower = partial_id.lower()

    # Find exact matches first
    for doc in documents:
        doc_id = str(doc.get("id", "")).lower()
        if doc_id.startswith(partial_id_lower):
            return (
                doc,
                f"Found: {doc.get('filename', 'Unknown')} ({doc.get('status', 'Unknown')})",
            )

    # Find partial matches
    matches = []
    for doc in documents:
        doc_id = str(doc.get("id", "")).lower()
        if partial_id_lower in doc_id:
            matches.append(doc)

    if len(matches) == 1:
        doc = matches[0]
        return (
            doc,
            f"Found: {doc.get('filename', 'Unknown')} ({doc.get('status', 'Unknown')})",
        )
    elif len(matches) > 1:
        return (
            None,
            f"Multiple matches found ({len(matches)} documents). Please be more specific.",
        )
    else:
        return None, "No documents found matching this ID"


def get_document_info(partial_id):
    """Get document information for display"""
    doc, message = find_document_by_partial_id(partial_id)
    if doc:
        doc_id = str(doc.get("id", ""))
        filename = doc.get("filename", "Unknown")
        doc_type = doc.get("document_type", "Unknown")
        status = doc.get("status", "Unknown")

        info = f"""
**Document Found:**
- **ID:** {doc_id}
- **Filename:** {filename}
- **Type:** {doc_type}
- **Status:** {status}
        """
        return gr.update(value=info), gr.update(value=message)
    else:
        return gr.update(value="No document selected"), gr.update(value=message)


def perform_action_on_document(partial_id, action_type):
    """Perform action on document found by partial ID"""
    doc, message = find_document_by_partial_id(partial_id)
    if not doc:
        return gr.update(
            visible=True, value=f"Error: {message}"
        ), create_document_table_content(refresh_documents())

    document_id = str(doc.get("id", ""))

    if action_type == "ingest":
        result = ingest_document(document_id)
    elif action_type == "remove":
        result = remove_index(document_id)
    elif action_type == "delete":
        result = delete_document(document_id)
    else:
        result = gr.update(visible=True, value="Unknown action")

    return result, create_document_table_content(refresh_documents())


def find_document_by_id(document_id):
    """Find document in local file by ID"""
    documents = load_documents_from_file()
    for doc in documents:
        if str(doc.get("id", "")) == document_id:
            return doc
    return None


def update_document_in_file(document_id, updates):
    """Update document in local file"""
    documents = load_documents_from_file()
    for i, doc in enumerate(documents):
        if str(doc.get("id", "")) == document_id:
            documents[i].update(updates)
            save_documents_to_file(documents)
            break


def remove_document_from_file(document_id):
    """Remove document from local file"""
    documents = load_documents_from_file()
    documents = [doc for doc in documents if str(doc.get("id", "")) != document_id]
    save_documents_to_file(documents)


def add_document_to_file(document):
    """Add new document to local file"""
    documents = load_documents_from_file()
    documents.append(document)
    save_documents_to_file(documents)


def upload_document(file, document_type):
    """Upload a document to the admin API"""
    if not file:
        return gr.update(visible=True, value="Please select a file to upload")

    try:
        client = get_api_client()

        # Prepare the file for upload
        with open(file, "rb") as f:
            files = {"file": (file.name, f, "application/octet-stream")}
            data = {"document_type": document_type}

            response = client.post("/admin/documents", files=files, data=data)

        if response.status_code in [200, 201]:
            # Add new document to local file
            new_document = response.json()
            add_document_to_file(new_document)
            return gr.update(visible=True, value="Document uploaded successfully!")
        else:
            error_msg = response.json().get("detail", "Upload failed")
            return gr.update(visible=True, value=f"Upload failed: {error_msg}")
    except Exception as e:
        return gr.update(visible=True, value=f"Error uploading document: {str(e)}")


def ingest_document(document_id):
    """Ingest a document"""
    if not document_id:
        return gr.update(visible=True, value="Please select a document to ingest")

    try:
        client = get_api_client()
        response = client.post(f"/admin/documents/{document_id}/ingest")

        if response.status_code in [202]:
            # Update document status in local file
            update_document_in_file(document_id, {"status": "processing"})
            return gr.update(visible=True, value="Document ingestion started!")
        else:
            error_msg = response.json().get("detail", "Ingestion failed")
            return gr.update(visible=True, value=f"Ingestion failed: {error_msg}")
    except Exception as e:
        return gr.update(visible=True, value=f"Error ingesting document: {str(e)}")


def remove_index(document_id):
    """Remove document index"""
    if not document_id:
        return gr.update(visible=True, value="Please select a document to remove index")

    try:
        client = get_api_client()
        response = client.post(f"/admin/documents/{document_id}/remove-index")

        if response.status_code in [200, 201]:
            # Update document status in local file
            update_document_in_file(document_id, {"status": "uploaded"})
            return gr.update(visible=True, value="Document index removed successfully!")
        else:
            error_msg = response.json().get("detail", "Index removal failed")
            return gr.update(visible=True, value=f"Index removal failed: {error_msg}")
    except Exception as e:
        return gr.update(visible=True, value=f"Error removing index: {str(e)}")


def delete_document(document_id):
    """Delete a document"""
    if not document_id:
        return gr.update(visible=True, value="Please select a document to delete")

    try:
        client = get_api_client()
        response = client.delete(f"/admin/documents/{document_id}")

        if response.status_code in [200, 201]:
            # Remove document from local file
            remove_document_from_file(document_id)
            return gr.update(visible=True, value="Document deleted successfully!")
        else:
            error_msg = response.json().get("detail", "Deletion failed")
            return gr.update(visible=True, value=f"Deletion failed: {error_msg}")
    except Exception as e:
        return gr.update(visible=True, value=f"Error deleting document: {str(e)}")


def refresh_documents():
    """Refresh the documents list and return document data from local file"""
    return load_documents_from_file()


def create_document_table_content(documents):
    """Create markdown table content for documents"""
    if not documents:
        return "No documents found."

    # Create markdown table
    table = "| ID | Filename | Type | Status | Actions |\n"
    table += "|----|----------|------|--------|----------|\n"

    for doc in documents:
        doc_id = str(doc.get("id", "N/A"))[:8] + "..."
        filename = doc.get("filename", "N/A")
        doc_type = doc.get("document_type", "N/A")
        status = doc.get("status", "N/A")

        # Create action buttons based on status
        actions = []
        if status == "uploaded":
            actions.append("🔄 Ingest")
        if status == "ingested":
            actions.append("🗑️ Remove Index")
        actions.append("❌ Delete")

        actions_str = " | ".join(actions)
        table += f"| {doc_id} | {filename} | {doc_type} | {status} | {actions_str} |\n"

    return table


# Create the admin page
with gr.Blocks(title="Admin Panel") as admin_page:
    gr.Markdown("# Admin Panel")
    gr.Markdown("Manage Knowledge Base and Course Catalog Documents")

    # Document Upload Section
    with gr.Group():
        gr.Markdown("## Upload Documents")

        with gr.Row():
            with gr.Column(scale=1):
                pass
            with gr.Column(scale=2):
                file_upload = gr.File(
                    label="Select Document",
                    file_types=[".pdf", ".csv", ".txt", ".docx", ".md"],
                )

                document_type = gr.Dropdown(
                    label="Document Type",
                    choices=["course_catalog", "knowledge_base"],
                    value="knowledge_base",
                )

                upload_btn = gr.Button("Upload Document", variant="primary")
                upload_status = gr.Textbox(
                    label="Upload Status", interactive=False, visible=False
                )

            with gr.Column(scale=1):
                pass

    # Document Management Section
    with gr.Group():
        gr.Markdown("## Document Management")

        with gr.Row():
            with gr.Column(scale=1):
                pass
            with gr.Column(scale=2):
                # Document selection and actions
                gr.Markdown("### Document Management")
                gr.Markdown(
                    "*Enter the first few letters of a document ID to find and select it.*"
                )

                # Document ID input
                document_id_input = gr.Textbox(
                    label="Document ID (partial match)",
                    placeholder="Enter first few letters of document ID...",
                    interactive=True,
                )

                # Document info display
                document_info_display = gr.Markdown("No document selected")
                search_status = gr.Textbox(
                    label="Search Status", interactive=False, visible=False
                )

                # Action buttons
                with gr.Row():
                    ingest_btn = gr.Button("🔄 Ingest Document", variant="secondary")
                    remove_index_btn = gr.Button("🗑️ Remove Index", variant="secondary")
                    delete_btn = gr.Button("❌ Delete Document", variant="stop")

                action_status = gr.Textbox(
                    label="Action Status", interactive=False, visible=False
                )

                # Document list with refresh
                gr.Markdown("### Document List")
                gr.Markdown("*Click 'Refresh List' to see all documents.*")
                refresh_btn = gr.Button("🔄 Refresh List", variant="secondary")

                # Document table display
                documents_display = gr.Markdown(
                    "Click 'Refresh List' to load documents"
                )

            with gr.Column(scale=1):
                pass

    # Event handlers
    upload_btn.click(
        fn=lambda file, doc_type: (
            upload_document(file, doc_type),
            create_document_table_content(refresh_documents()),
        ),
        inputs=[file_upload, document_type],
        outputs=[upload_status, documents_display],
    )

    # Document search
    document_id_input.change(
        fn=get_document_info,
        inputs=[document_id_input],
        outputs=[document_info_display, search_status],
    )

    ingest_btn.click(
        fn=lambda partial_id: perform_action_on_document(partial_id, "ingest"),
        inputs=[document_id_input],
        outputs=[action_status, documents_display],
    )

    remove_index_btn.click(
        fn=lambda partial_id: perform_action_on_document(partial_id, "remove"),
        inputs=[document_id_input],
        outputs=[action_status, documents_display],
    )

    delete_btn.click(
        fn=lambda partial_id: perform_action_on_document(partial_id, "delete"),
        inputs=[document_id_input],
        outputs=[action_status, documents_display],
    )

    refresh_btn.click(
        fn=lambda: create_document_table_content(load_documents_to_cache()),
        outputs=documents_display,
    )
