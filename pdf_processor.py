import fitz


def extract_pdf_text(uploaded_file):

    """
    Extract text from an uploaded PDF file.
    """

    try:

        # Read uploaded PDF
        pdf_bytes = uploaded_file.read()

        # Open PDF using PyMuPDF
        document = fitz.open(
            stream=pdf_bytes,
            filetype="pdf"
        )

        extracted_text = ""

        # Extract text from every page
        for page_number, page in enumerate(document):

            page_text = page.get_text("text")

            if page_text.strip():

                extracted_text += (
                    f"\n\n--- Page {page_number + 1} ---\n"
                )

                extracted_text += page_text

        document.close()

        # Check whether text was extracted
        if not extracted_text.strip():

            return None

        return extracted_text.strip()

    except Exception as e:

        print("PDF extraction error:", e)

        return None