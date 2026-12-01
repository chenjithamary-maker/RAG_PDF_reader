import os

from werkzeug.utils import secure_filename

from rag.document_ingestion import ingest_document

from flask import Flask, render_template, request, jsonify

from rag.rag_pipeline import ask_rag


app = Flask(__name__)


# =========================================
# HOME PAGE
# =========================================

@app.route("/")
def home():

    return render_template("index.html")

# =========================================
# DOCUMENT UPLOAD API
# =========================================

@app.route("/api/upload", methods=["POST"])
def upload_document():

    if "file" not in request.files:

        return jsonify({
            "success": False,
            "error": "No file uploaded."
        }), 400


    file = request.files["file"]


    if file.filename == "":

        return jsonify({
            "success": False,
            "error": "No file selected."
        }), 400


    # =====================================
    # ALLOWED FILE TYPES
    # =====================================

    allowed_extensions = {
        ".pdf",
        ".docx",
        ".txt"
    }


    filename = secure_filename(
        file.filename
    )


    extension = os.path.splitext(
        filename
    )[1].lower()


    if extension not in allowed_extensions:

        return jsonify({

            "success": False,

            "error":
                "Only PDF, DOCX and TXT files are supported."

        }), 400


    try:

        # =================================
        # DOCUMENT DIRECTORY
        # =================================

        document_folder = os.path.join(
            "data",
            "documents"
        )


        os.makedirs(
            document_folder,
            exist_ok=True
        )


        # =================================
        # SAVE FILE
        # =================================

        file_path = os.path.join(
            document_folder,
            filename
        )


        file.save(file_path)


        # =================================
        # INGEST DOCUMENT
        # =================================

        result = ingest_document(
            file_path,
            filename
        )


        return jsonify({

            "success": True,

            "message":
                "Document uploaded successfully.",

            "filename":
                result["filename"],

            "chunks":
                result["chunks"]

        })


    except Exception as error:

        print(
            "UPLOAD ERROR:",
            error
        )


        return jsonify({

            "success": False,

            "error": str(error)

        }), 500


# =========================================
# CHAT API
# =========================================

@app.route("/api/chat", methods=["POST"])
def chat():

    data = request.get_json()

    user_message = data.get("message", "").strip()


    # Check empty message
    if not user_message:

        return jsonify({
            "success": False,
            "error": "Message cannot be empty."
        }), 400


    try:

        # =====================================
        # ACTUAL RAG PIPELINE
        # =====================================

        result = ask_rag(
            user_message,
            top_k=3
        )


        return jsonify({

            "success": True,

            "response": result["answer"],

        })


    except Exception as error:

        print("RAG ERROR:", error)

        return jsonify({

            "success": False,

            "error": str(error)

        }), 500


# =========================================
# START FLASK
# =========================================

if __name__ == "__main__":

    app.run(
        debug=True
    )