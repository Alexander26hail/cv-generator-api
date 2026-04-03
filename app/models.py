from pydantic import BaseModel, Field


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class CVRenderRequest(BaseModel):
    yaml_content: str = Field(..., description="YAML content compatible with RenderCV schema")


class CVRenderSuccessResponse(BaseModel):
    pdf_base64: str
    message: str = "CV generado correctamente"


class CVRenderErrorResponse(BaseModel):
    error: str
    message: str = "No se pudo generar el CV"
