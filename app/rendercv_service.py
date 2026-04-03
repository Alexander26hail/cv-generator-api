import base64
import os
import subprocess
import sys
import tempfile
from pathlib import Path


def render_cv_pdf_as_base64(yaml_content: str) -> str:
    with tempfile.TemporaryDirectory() as tmpdir:
        temp_dir = Path(tmpdir)
        yaml_path = temp_dir / "cv.yaml"

        with yaml_path.open("w", encoding="utf-8") as file:
            file.write(yaml_content)

        # Use the full path to rendercv from the virtual environment
        rendercv_path = Path(sys.executable).parent / "rendercv"
        
        command = [str(rendercv_path), "render", str(yaml_path)]
        process = subprocess.run(
            command,
            cwd=str(temp_dir),
            capture_output=True,
            text=True,
        )

        if process.returncode != 0:
            error_message = process.stderr.strip() or process.stdout.strip() or "Error desconocido"
            raise RuntimeError(error_message)

        # RenderCV creates output in rendercv_output/ subdirectory
        output_dir = temp_dir / "rendercv_output"
        if not output_dir.exists():
            raise RuntimeError("RenderCV did not create output directory")

        pdf_files = [f for f in os.listdir(output_dir) if f.lower().endswith(".pdf")]
        if not pdf_files:
            raise RuntimeError("RenderCV did not generate any PDF file")

        pdf_path = output_dir / pdf_files[0]
        pdf_bytes = pdf_path.read_bytes()
        return base64.b64encode(pdf_bytes).decode("utf-8")
