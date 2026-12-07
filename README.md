# ImageFusion AI — MVP

## Ejecutar localmente

1. Instala Python 3.10 o superior.
2. Abre una terminal en esta carpeta.
3. Crea un entorno e instala dependencias:

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

4. Ejecuta:

```bash
streamlit run app.py
```

La aplicación se abrirá en el navegador.

## Qué incluye
- Carga de dos imágenes.
- Comparación de dimensiones, formato, canales y EXIF.
- Hash SHA-256 del archivo y del contenido de píxeles.
- Métricas MAE, RMSE y porcentaje de píxeles idénticos cuando las dimensiones coinciden.
- Exportación de informe JSON.

## Límites
Es una herramienta descriptiva y no un autenticador de procedencia. Los metadatos y las métricas visuales no bastan para probar cómo se capturó una imagen.
