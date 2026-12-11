import os
import tempfile
import subprocess
import shutil
from starlette.background import BackgroundTask
from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import FileResponse
from pydantic import BaseModel

from supabase_client import supabase
from security import get_current_user, get_accessible_category_ids


router = APIRouter(
    prefix="/documents",
    tags=["Lecture des documents"]
)


class IndexRequest(BaseModel):
    document_id: str


@router.post("/preview-pdf")
def preview_document_pdf(
    request: IndexRequest,
    current=Depends(get_current_user)
):
    """Convertit un document Word en PDF après vérification des droits."""

    # Récupérer le document
    try:
        response = (
            supabase.table("documents")
            .select("id, title, file_path, category_id")
            .eq("id", request.document_id)
            .execute()
        )

        documents = response.data or []

        if not documents:
            raise HTTPException(
                status_code=404,
                detail="Document introuvable."
            )

        document = documents[0]

    except HTTPException:
        raise
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Impossible de récupérer le document."
        )

    # Vérifier les droits d'accès à la catégorie
    allowed_categories = get_accessible_category_ids(current)

    if document["category_id"] not in allowed_categories:
        raise HTTPException(
            status_code=403,
            detail="Vous n'avez pas accès à ce document."
        )

    file_path = document["file_path"]
    extension = os.path.splitext(file_path)[1].lower()

    if extension not in {".doc", ".docx"}:
        raise HTTPException(
            status_code=400,
            detail="Seuls les fichiers Word peuvent être convertis."
        )

    temp_dir = tempfile.mkdtemp(prefix="coala_preview_")

    try:
        # Télécharger le fichier original
        file_content = (
            supabase.storage
            .from_("coala-documents")
            .download(file_path)
        )

        if not file_content:
            raise HTTPException(
                status_code=400,
                detail="Le fichier Word est vide."
            )

        if len(file_content) > 20 * 1024 * 1024:
            raise HTTPException(
                status_code=400,
                detail="Le fichier dépasse la limite de 20 Mo."
            )

        # Préparer le fichier temporaire
        input_name = "document" + extension
        input_path = os.path.join(temp_dir, input_name)

        with open(input_path, "wb") as file:
            file.write(file_content)

                # Conversion Word vers PDF avec LibreOffice
        lo_profile = os.path.join(temp_dir, "lo_profile")

        subprocess.run(
            [
                "libreoffice",
                f"-env:UserInstallation=file://{lo_profile}",
                "--headless",
                "--convert-to",
                "pdf",
                "--outdir",
                temp_dir,
                input_path
            ],
            check=True,
            capture_output=True,
            text=True,
            timeout=120
        )
        pdf_path = os.path.join(temp_dir, "document.pdf")

        if not os.path.exists(pdf_path):
            raise HTTPException(
                status_code=500,
                detail="La conversion PDF n'a pas abouti."
            )

        return FileResponse(
            pdf_path,
            media_type="application/pdf",
            filename="document.pdf",
            background=BackgroundTask(
                shutil.rmtree,
                temp_dir,
                ignore_errors=True
            )
        )

    except HTTPException:
        shutil.rmtree(temp_dir, ignore_errors=True)
        raise
    except subprocess.TimeoutExpired:
        shutil.rmtree(temp_dir, ignore_errors=True)
        raise HTTPException(
            status_code=504,
            detail="La conversion du document a dépassé le délai autorisé."
        )
    except Exception as e:
        print("ERREUR CONVERSION WORD :", repr(e))
        shutil.rmtree(temp_dir, ignore_errors=True)
        raise HTTPException(
            status_code=500,
            detail="Impossible de convertir le document Word en PDF."
        )
