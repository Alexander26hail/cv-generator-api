#!/bin/bash

# Script para testear la API RenderCV

# 1. Login y obtener token
echo "🔐 Autenticando..."
LOGIN_RESPONSE=$(curl -s -X POST http://localhost:8000/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "admin",
    "password": "change_me"
  }')

TOKEN=$(echo $LOGIN_RESPONSE | grep -o '"access_token":"[^"]*' | cut -d'"' -f4)

if [ -z "$TOKEN" ]; then
  echo "❌ Error en login"
  echo "$LOGIN_RESPONSE"
  exit 1
fi

echo "✓ Token obtenido: ${TOKEN:0:20}..."

# 2. Test endpoint /cv/render-yaml (recomendado)
echo ""
echo "📄 Generando PDF con /cv/render-yaml..."
YAML_RESPONSE=$(curl -s -X POST http://localhost:8000/cv/render-yaml \
  -H "Authorization: Bearer $TOKEN" \
  -F "yaml_file=@example_cv.yaml")

if echo "$YAML_RESPONSE" | grep -q "pdf_base64"; then
  echo "✓ PDF generado correctamente"
  # Guarda el PDF
  echo "$YAML_RESPONSE" | grep -o '"pdf_base64":"[^"]*' | cut -d'"' -f4 | base64 -d > cv_output.pdf
  echo "✓ Guardado en: cv_output.pdf"
else
  echo "❌ Error:"
  echo "$YAML_RESPONSE"
fi

# 3. Test endpoint /cv/render (con JSON escapado)
echo ""
echo "📄 Generando PDF con /cv/render (JSON)..."
JSON_RESPONSE=$(curl -s -X POST http://localhost:8000/cv/render \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "yaml_content": "cv:\n  name: \"Test JSON\"\ndesign:\n  theme: classic"
  }')

if echo "$JSON_RESPONSE" | grep -q "pdf_base64"; then
  echo "✓ PDF generado correctamente"
else
  echo "❌ Error:"
  echo "$JSON_RESPONSE"
fi

echo ""
echo "✅ Pruebas completadas"
