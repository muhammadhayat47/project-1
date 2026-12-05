"""Tests for resume upload: size limit, damaged files, and DOCX tables."""
import io

from docx import Document


def _docx(build) -> bytes:
    doc = Document()
    build(doc)
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


def _upload(client, name: str, data: bytes):
    return client.post("/api/skillgap/upload-resume", files={"file": (name, data, "application/octet-stream")})


def test_docx_resume_laid_out_in_a_table_is_read(client):
    def build(doc):
        table = doc.add_table(rows=2, cols=2)
        table.cell(0, 0).text = "Jane Doe"
        table.cell(0, 1).text = "Python, SQL, Docker"
        table.cell(1, 0).text = "Experience"
        table.cell(1, 1).text = "Built REST APIs"

    res = _upload(client, "cv.docx", _docx(build))
    assert res.status_code == 200
    body = res.json()
    assert {"python", "sql", "docker", "rest api"} <= set(body["extracted_skills"])


def test_docx_paragraph_resume_and_uppercase_extension(client):
    res = _upload(client, "CV.DOCX", _docx(lambda d: d.add_paragraph("Experienced in Python and Kubernetes")))
    assert res.status_code == 200
    assert {"python", "kubernetes"} <= set(res.json()["extracted_skills"])


def test_txt_resume_with_byte_order_mark(client):
    res = _upload(client, "cv.txt", "\ufeffSkills: Python, SQL".encode("utf-8"))
    assert res.status_code == 200
    assert res.json()["resume_text"].startswith("Skills")


def test_empty_and_blank_files_are_rejected_clearly(client):
    assert _upload(client, "cv.txt", b"").status_code == 422
    assert _upload(client, "cv.txt", b"   \n  ").status_code == 422


def test_damaged_files_give_a_clear_error_not_a_server_error(client):
    assert _upload(client, "cv.docx", b"this is not a zip").status_code == 422
    assert _upload(client, "cv.pdf", b"%PDF-1.4 garbage").status_code == 422


def test_unsupported_file_type_is_rejected(client):
    assert _upload(client, "cv.exe", b"MZ").status_code == 400


def test_oversized_upload_is_rejected(client):
    res = _upload(client, "cv.txt", b"a" * (6 * 1024 * 1024))
    assert res.status_code == 413
    assert "too large" in res.json()["detail"]
