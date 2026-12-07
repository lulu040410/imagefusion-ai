import io, json, hashlib
from PIL import Image, ExifTags
import numpy as np
import streamlit as st

st.set_page_config(page_title="ImageFusion AI", page_icon="🔬", layout="wide")

st.markdown("""
<style>
.block-container {padding-top: 2rem; max-width: 1200px;}
.hero {padding: 1.5rem 1.8rem; border-radius: 18px; background: linear-gradient(120deg,#101827,#233b60); color:white; margin-bottom:1.2rem;}
.hero p {color:#cbd5e1; margin-bottom:0;}
.metric-card {padding:1rem; border:1px solid rgba(128,128,128,.25); border-radius:14px;}
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="hero"><h1>🔬 ImageFusion AI</h1><p>Image Compare · Análisis técnico y comparación forense no destructiva</p></div>', unsafe_allow_html=True)
st.info("Esta versión compara archivos y documenta diferencias. No modifica la procedencia ni intenta hacer pasar un fotograma por una captura original.")

def sha256(data):
    return hashlib.sha256(data).hexdigest()

def exif_summary(img):
    out = {}
    try:
        raw = img.getexif()
        for k, v in raw.items():
            name = ExifTags.TAGS.get(k, str(k))
            if isinstance(v, bytes):
                v = f"<dato binario: {len(v)} bytes>"
            else:
                v = str(v)
            out[name] = v[:250]
    except Exception:
        pass
    return out

def inspect(upload):
    data = upload.getvalue()
    img = Image.open(io.BytesIO(data))
    arr = np.asarray(img.convert("RGB"), dtype=np.float32)
    return {
        "filename": upload.name,
        "format": img.format or "Desconocido",
        "file_bytes": len(data),
        "sha256": sha256(data),
        "width": img.width,
        "height": img.height,
        "mode": img.mode,
        "bands": list(img.getbands()),
        "exif": exif_summary(img),
        "array": arr,
        "pixel_sha256": hashlib.sha256(np.asarray(img).tobytes()).hexdigest()
    }

def public_info(x):
    return {k:v for k,v in x.items() if k not in ("array",)}

st.subheader("1. Carga de imágenes")
c1, c2 = st.columns(2)
with c1:
    file_a = st.file_uploader("Imagen A · fotografía de referencia", type=["png","jpg","jpeg","webp","tif","tiff","bmp"], key="a")
with c2:
    file_b = st.file_uploader("Imagen B · imagen para comparar", type=["png","jpg","jpeg","webp","tif","tiff","bmp"], key="b")

if file_a and file_b:
    try:
        a, b = inspect(file_a), inspect(file_b)
        st.divider()
        st.subheader("2. Comparación visual")
        p1, p2 = st.columns(2)
        with p1:
            st.image(file_a, caption=f"A · {a['width']} × {a['height']}", use_container_width=True)
        with p2:
            st.image(file_b, caption=f"B · {b['width']} × {b['height']}", use_container_width=True)

        aa, bb = a["array"], b["array"]
        same_size = aa.shape == bb.shape
        st.subheader("3. Resultados")
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Mismas dimensiones", "Sí" if same_size else "No")
        m2.metric("Mismo formato", "Sí" if a["format"] == b["format"] else "No")
        m3.metric("Mismo SHA-256", "Sí" if a["sha256"] == b["sha256"] else "No")
        m4.metric("Mismo contenido de píxeles", "Sí" if a["pixel_sha256"] == b["pixel_sha256"] else "No")

        if same_size:
            diff = np.abs(aa - bb)
            mae = float(diff.mean())
            rmse = float(np.sqrt(np.mean((aa-bb)**2)))
            exact_pct = float(np.mean(np.all(aa == bb, axis=2)) * 100)
            q1,q2,q3 = st.columns(3)
            q1.metric("Diferencia media absoluta", f"{mae:.3f} / 255")
            q2.metric("RMSE", f"{rmse:.3f} / 255")
            q3.metric("Píxeles idénticos", f"{exact_pct:.2f}%")
            st.caption("Las métricas de píxeles se calculan directamente cuando las dimensiones coinciden. No determinan por sí solas el origen de una imagen.")
        else:
            st.warning("Las dimensiones no coinciden. Las métricas píxel a píxel no se calculan para evitar una comparación engañosa.")

        st.subheader("4. Propiedades del archivo")
        left, right = st.columns(2)
        with left:
            st.markdown("**Imagen A**")
            st.json(public_info(a), expanded=False)
        with right:
            st.markdown("**Imagen B**")
            st.json(public_info(b), expanded=False)

        report = {
            "tool": "ImageFusion AI MVP",
            "notice": "Análisis descriptivo; no autentica por sí solo el origen de captura.",
            "image_a": public_info(a),
            "image_b": public_info(b),
            "same_dimensions": same_size,
            "same_file_hash": a["sha256"] == b["sha256"],
            "same_pixel_hash": a["pixel_sha256"] == b["pixel_sha256"],
        }
        if same_size:
            report["pixel_metrics"] = {
                "mae_0_255": mae,
                "rmse_0_255": rmse,
                "exact_pixel_percentage": exact_pct
            }
        st.download_button("⬇️ Descargar informe JSON", json.dumps(report, indent=2, ensure_ascii=False), file_name="imagefusion_report.json", mime="application/json")
    except Exception as e:
        st.error(f"No se pudo analizar uno de los archivos: {e}")
else:
    st.markdown("Carga dos imágenes para iniciar el análisis.")
    st.markdown("- Se calculan hashes SHA-256 de los archivos y del contenido de píxeles.\n- Se comparan dimensiones, formato, canales y metadatos EXIF disponibles.\n- Si las dimensiones coinciden, se calculan métricas de diferencia de píxeles.")

with st.expander("Alcance y limitaciones"):
    st.write("Los metadatos pueden faltar o haber sido eliminados. Un hash distinto no demuestra que las imágenes sean visualmente distintas; basta con que cambie un byte del archivo. Las métricas de píxeles no identifican de forma concluyente si una imagen procede de una cámara o de un fotograma. Para evaluar procedencia hacen falta pruebas de captura y contexto adicionales.")
