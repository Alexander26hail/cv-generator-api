from fastapi import Depends, FastAPI, HTTPException, status, File, UploadFile

from app.auth import create_access_token, get_current_user, verify_credentials
from app.models import (
    CVRenderErrorResponse,
    CVRenderRequest,
    CVRenderSuccessResponse,
    LoginRequest,
    TokenResponse,
)
from app.rendercv_service import render_cv_pdf_as_base64

app = FastAPI(title="RenderCV API", version="1.0.0")


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest) -> TokenResponse:
    if not verify_credentials(payload.username, payload.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario o contraseña inválidos",
        )

    token = create_access_token(payload.username)
    return TokenResponse(access_token=token)


@app.post(
    "/cv/render",
    response_model=CVRenderSuccessResponse,
    responses={400: {"model": CVRenderErrorResponse}, 500: {"model": CVRenderErrorResponse}},
)
def render_cv(
    payload: CVRenderRequest,
    _: dict = Depends(get_current_user),
) -> CVRenderSuccessResponse:
    try:
        pdf_base64 = render_cv_pdf_as_base64(payload.yaml_content)
        return CVRenderSuccessResponse(pdf_base64=pdf_base64)
    except RuntimeError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"message": "Error al generar PDF con RenderCV", "error": str(error)},
        )
    except Exception as error:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"message": "Error interno al generar el CV", "error": str(error)},
        )


@app.post(
    "/cv/render-yaml",
    response_model=CVRenderSuccessResponse,
    responses={400: {"model": CVRenderErrorResponse}, 500: {"model": CVRenderErrorResponse}},
)
async def render_cv_yaml(
    yaml_file: UploadFile = File(...),
    _: dict = Depends(get_current_user),
) -> CVRenderSuccessResponse:
    """
    Endpoint alternativo que acepta archivos YAML (.yaml o .yml).
    Ideal para copiar/pegar YAML sin necesidad de escapar caracteres.
    """
    try:
        yaml_content = await yaml_file.read()
        yaml_str = yaml_content.decode("utf-8")
        pdf_base64 = render_cv_pdf_as_base64(yaml_str)
        return CVRenderSuccessResponse(pdf_base64=pdf_base64)
    except RuntimeError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"message": "Error al generar PDF con RenderCV", "error": str(error)},
        )
    except Exception as error:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"message": "Error interno al generar el CV", "error": str(error)},
        )
