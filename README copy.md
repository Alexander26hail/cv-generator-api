# API simple para generar CV con RenderCV

Esta API permite:

- Autenticarse por login y obtener un token JWT.
- Enviar un `POST` con datos de RenderCV para generar un PDF.
- Recibir el PDF en Base64.
- Recibir errores claros cuando RenderCV falla.

## Requisitos

- Python 3.10+
- Dependencias instaladas desde `requirements.txt`

## Instalación

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Edita `.env` con credenciales seguras:

```env
API_USERNAME=admin
API_PASSWORD=tu_password_seguro
JWT_SECRET_KEY=tu_clave_jwt_larga
JWT_ALGORITHM=HS256
JWT_EXPIRE_MINUTES=60
```

## Ejecutar

```bash
uvicorn main:app --reload
```

## Ejecutar con Docker

1) Crea tu archivo de entorno:

```bash
cp .env.example .env
```

2) Construye y levanta el contenedor:

```bash
docker compose up --build
```

3) La API quedará disponible en:

```text
http://localhost:8000
```

Para detenerla:

```bash
docker compose down
```

## Despliegue gratis en Render

Este proyecto ya está listo para Render usando Docker.

1) Sube este proyecto a GitHub.

2) En Render:
- `New +` → `Blueprint` (recomendado) o `Web Service`.
- Si usas `Blueprint`, Render leerá [render.yaml](render.yaml).

3) Configura variables de entorno en Render:
- `API_USERNAME`
- `API_PASSWORD`
- `JWT_SECRET_KEY` (usa una clave larga y segura)
- `JWT_ALGORITHM` = `HS256`
- `JWT_EXPIRE_MINUTES` = `60`

4) Deploy y prueba:
- `GET /health`
- `POST /login`
- `POST /cv/render` con `Bearer token`

Notas:
- Render Free puede “dormir” el servicio por inactividad.
- El puerto ya queda automático con `PORT` en Docker.

## Endpoints

**Nota:** Ve [example_cv.yaml](example_cv.yaml) para un ejemplo YAML completo con tu CV.

### `POST /login`

Body:

```json
{
  "username": "admin",
  "password": "tu_password_seguro"
}
```

Respuesta:

```json
{
  "access_token": "<token>",
  "token_type": "bearer"
}
```

### `POST /cv/render`

Acepta **cualquier YAML válido** compatible con [RenderCV schema](https://raw.githubusercontent.com/rendercv/rendercv/main/schema.json).

Header:

```text
Authorization: Bearer <token>
Content-Type: application/json
```

Body (JSON con YAML escapado):

```json
{
  "yaml_content": "cv:\n  name: \"Tu Nombre\"\ndesign:\n  theme: classic"
}
```

---

### `POST /cv/render-yaml` ⭐ (Recomendado)

Endpoint alternativo que acepta **archivos YAML directamente**. **Sin necesidad de escapar caracteres.**

Header:

```text
Authorization: Bearer <token>
```

Body (multipart/form-data):

- Campo: `yaml_file`
- Valor: archivo `.yaml` o `.yml`

**Ejemplo con curl:**

```bash
curl --location 'localhost:8000/cv/render-yaml' \
  --header 'Authorization: Bearer <token>' \
  --form 'yaml_file=@example_cv.yaml'
```

O directamente con tu CV:

```bash
curl --location 'localhost:8000/cv/render-yaml' \
  --header 'Authorization: Bearer <token>' \
  --form 'yaml_file=@/path/to/tu_cv.yaml'
```

---

## Comparación de Endpoints

| Endpoint | Formato | Ventajas | Desventajas |
|----------|---------|----------|------------|
| `/cv/render` | JSON con YAML escapado (`\n`) | Programático | Difícil de debuggear, caracteres escapados |
| `/cv/render-yaml` | Multipart file upload | Copiar/pegar fácil, sin escapar | Requiere archivo |

**Recomendación:** Usa `/cv/render-yaml` para testing local y `/cv/render` para integraciones programáticas.

---

## Cómo usar en Postman

### 1. Login (obtener token)

1. **Método:** `POST`
2. **URL:** `http://localhost:8000/login`
3. **Headers:**
   - `Content-Type: application/json`
4. **Body (raw JSON):**
```json
{
  "username": "admin",
  "password": "change_me"
}
```
5. **Enviar** → Copiar el `access_token` de la respuesta

### 2. Generar PDF (endpoint recomendado con archivo)

1. **Método:** `POST`
2. **URL:** `http://localhost:8000/cv/render-yaml`
3. **Headers:**
   - `Authorization: Bearer <pega_tu_token_aqui>`
4. **Body:**
   - Cambiar a **`form-data`** (dropdown)
   - Agregar campo:
     - **Key:** `yaml_file`
     - **Type:** `File` (cambiar de Text a File)
     - **Value:** Click en "Select Files" → elige `example_cv.yaml` o tu CV
5. **Enviar** → Recibirás el PDF en Base64

### 3. Generar PDF (alternativa con JSON)

1. **Método:** `POST`
2. **URL:** `http://localhost:8000/cv/render`
3. **Headers:**
   - `Authorization: Bearer <token>`
   - `Content-Type: application/json`
4. **Body (raw JSON):**
```json
{
  "yaml_content": "cv:\n  name: \"Tu Nombre\"\ndesign:\n  theme: classic"
}
```
5. **Enviar**

---

## Guardar el PDF desde Postman

Cuando recibas la respuesta con `pdf_base64`:

1. Copia el valor de `pdf_base64` (sin comillas)
2. Abre una terminal y ejecuta:
```bash
echo "JVBERi0xLj..." | base64 -d > mi_cv.pdf
```
3. ¿Ves el archivo? ✓ ¡Listo!

Alternativamente, usa un script en línea:
```bash
curl -X POST http://localhost:8000/cv/render-yaml \
  -H "Authorization: Bearer <token>" \
  -F "yaml_file=@example_cv.yaml" | \
  jq -r '.pdf_base64' | base64 -d > cv_salida.pdf
```

---

## Respuestas

**Respuesta exitosa:**

```json
{
  "pdf_base64": "JVBERi0xLjc...",
  "message": "CV generado correctamente"
}
```

**Respuesta con error (si RenderCV falla):**

```json
{
  "detail": {
    "message": "Error al generar PDF con RenderCV",
    "error": "<detalle del error>"
  }
}
```
