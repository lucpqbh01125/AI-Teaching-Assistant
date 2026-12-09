"""Documents, Folders, Recursive Soft/Hard Delete, Processing, and Trash tests."""

from core.config import settings
from tests.conftest import register_and_login


def test_folders_router_not_shadowed_by_documents(client):
    _, _, headers = register_and_login(client, email="docs@example.com")
    res = client.get("/api/documents/folders/", headers=headers)
    assert res.status_code == 200
    assert res.json()["total"] == 0


def test_document_upload_magic_bytes_processing_and_root_move(client):
    _, _, headers = register_and_login(client, email="upload@example.com")

    # Fake PDF with invalid magic bytes must be rejected
    bad_pdf = client.post(
        "/api/documents/upload?auto_process=false",
        headers=headers,
        files={"file": ("evil.pdf", b"<html>not a pdf</html>", "application/pdf")},
    )
    assert bad_pdf.status_code == 400

    # Valid TXT upload inside a folder
    folder_res = client.post(
        "/api/documents/folders/",
        headers=headers,
        json={"name": "Week 1"},
    )
    assert folder_res.status_code == 200
    folder_id = folder_res.json()["folder"]["id"]

    good_txt = client.post(
        f"/api/documents/upload?folder_id={folder_id}&auto_process=false",
        headers=headers,
        files={
            "file": (
                "syllabus.txt",
                b"Algorithms course covers Dynamic Programming and Graph Theory.",
                "text/plain",
            )
        },
    )
    assert good_txt.status_code == 200
    doc = good_txt.json()
    assert doc["status"] == "uploaded"

    # Process document extracts text and sets status=ready
    proc = client.post(f"/api/documents/{doc['id']}/process", headers=headers)
    assert proc.status_code == 200
    assert proc.json()["status"] == "ready"
    assert proc.json()["extracted_chars"] > 10

    fetched = client.get(f"/api/documents/{doc['id']}", headers=headers).json()
    assert fetched["status"] == "ready"
    assert fetched["has_extracted_text"] is True

    # Move back to root via PUT with explicit folder_id=null
    moved = client.put(
        f"/api/documents/{doc['id']}",
        headers=headers,
        json={"folder_id": None},
    )
    assert moved.status_code == 200
    assert moved.json()["folder_id"] is None

    # Latest download streams file immediately on first call
    dl = client.get("/api/documents/latest/download", headers=headers)
    assert dl.status_code == 200
    assert b"Dynamic Programming" in dl.content


def test_recursive_folder_soft_delete_restore_and_hard_delete_disk_cleanup(client):
    _, _, headers = register_and_login(client, email="tree@example.com")

    parent_id = client.post(
        "/api/documents/folders/", headers=headers, json={"name": "Parent"}
    ).json()["folder"]["id"]
    child_id = client.post(
        "/api/documents/folders/",
        headers=headers,
        json={"name": "Child", "parent_id": parent_id},
    ).json()["folder"]["id"]

    doc = client.post(
        f"/api/documents/upload?folder_id={child_id}&auto_process=false",
        headers=headers,
        files={"file": ("nested.txt", b"Nested content", "text/plain")},
    ).json()

    stored_file = settings.UPLOAD_DIR / doc["file_path"]
    assert stored_file.exists()

    # Soft delete parent recursively soft-deletes child folder & nested doc
    del_res = client.delete(f"/api/documents/folders/{parent_id}", headers=headers)
    assert del_res.status_code == 200
    assert del_res.json()["subfolders_affected"] == 1
    assert del_res.json()["documents_affected"] == 1
    assert client.get("/api/documents/folders/tree", headers=headers).json()["total"] == 0

    # Restore parent brings back child & nested doc
    rest_res = client.post(f"/api/documents/folders/{parent_id}/restore", headers=headers)
    assert rest_res.status_code == 200
    assert rest_res.json()["subfolders_restored"] == 1
    assert rest_res.json()["documents_restored"] == 1
    assert client.get("/api/documents/folders/tree", headers=headers).json()["total"] == 2

    # Soft delete again then Empty Trash removes physical file from disk
    assert client.delete(f"/api/documents/folders/{parent_id}", headers=headers).status_code == 200
    empty_res = client.delete("/api/trash/empty", headers=headers)
    assert empty_res.status_code == 200
    assert not stored_file.exists()
