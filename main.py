import streamlit as st
import pandas as pd
import zipfile
import io
import os

# --- Configuración de la Página de Streamlit ---
st.set_page_config(
    page_title="Renombrador y Compresor de PDF",
    page_icon="📄",
    layout="centered",
)

# --- Interfaz de Usuario Principal ---
st.title("📄 Renombrador y Compresor de PDF")
st.write(
    "Esta herramienta te ayuda a crear copias personalizadas de un PDF para cada empleado "
    "listado en un archivo de Excel y las empaqueta en un archivo ZIP descargable."
)

# --- Paso 1: Sube tus Archivos ---
st.header("Paso 1: Sube tus Archivos")
col1, col2 = st.columns(2)

with col1:
    excel_file = st.file_uploader(
        "Sube el archivo de Excel",
        type=["xlsx", "xls"],
        help="Sube el archivo de Excel que contenga una columna llamada 'DNI'.",
    )

with col2:
    pdf_file = st.file_uploader(
        "Sube el archivo PDF maestro",
        type="pdf",
        help="Este es el PDF que se copiará y renombrará para cada DNI.",
    )

# --- Paso 2: Define el Nombre del Archivo ---
st.header("Paso 2: Define el Nombre del Archivo de Salida")
custom_filename_suffix = st.text_input(
    "Ingresa un nombre personalizado para los archivos PDF",
    placeholder="ej: reporte_salarial_q3",
    help="Este nombre se agregará después del DNI para cada PDF generado. El formato final será {dni}_{tu_texto}.pdf",
)

# --- Paso 3: Procesa y Descarga ---
st.header("Paso 3: Genera y Descarga")
if st.button("🚀 Generar Archivo ZIP"):
    # --- Validación de Entradas ---
    if not excel_file:
        st.error("❌ Por favor, sube el archivo de Excel.")
    elif not pdf_file:
        st.error("❌ Por favor, sube el archivo PDF.")
    elif not custom_filename_suffix.strip():
        st.error("❌ Por favor, ingresa un nombre de archivo personalizado.")
    else:
        try:
            # --- Lógica de Procesamiento ---
            with st.spinner("Procesando archivos... Esto puede tardar un momento."):
                # Lee el archivo de Excel en un DataFrame de pandas
                df = pd.read_excel(excel_file)

                # Verifica si la columna 'DNI' existe
                if "DNI" not in df.columns:
                    st.error("Error: El archivo de Excel debe contener una columna llamada 'DNI'.")
                else:
                    # Lee el contenido del archivo PDF en memoria
                    pdf_bytes = pdf_file.getvalue()

                    # Crea un buffer en memoria para almacenar el archivo ZIP
                    zip_buffer = io.BytesIO()

                    # Crea un objeto ZipFile para escribir en el buffer en memoria
                    with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zipf:
                        # Itera sobre cada DNI en el DataFrame
                        for dni in df["DNI"]:
                            # Limpia el DNI y el nombre personalizado para el nombre de archivo
                            safe_dni = str(dni).strip()
                            safe_suffix = custom_filename_suffix.strip().replace(" ", "_")

                            # Crea el nuevo nombre de archivo
                            new_filename = f"{safe_dni}_{safe_suffix}.pdf"

                            # Escribe los bytes del PDF en el archivo zip con el nuevo nombre
                            zipf.writestr(new_filename, pdf_bytes)

                    # Mueve el cursor del buffer al principio
                    zip_buffer.seek(0)

                    st.success("✅ ¡Éxito! Tu archivo ZIP está listo para descargar.")

                    # --- Proporciona el Botón de Descarga ---
                    st.download_button(
                        label="⬇️ Descargar Archivo ZIP",
                        data=zip_buffer,
                        file_name=f"{custom_filename_suffix.strip().replace(' ', '_')}_coleccion.zip",
                        mime="application/zip",
                    )

        except Exception as e:
            st.error(f"Ocurrió un error inesperado: {e}")

# --- Instrucciones ---
with st.expander("ℹ️ Cómo usar esta aplicación"):
    st.markdown(
        """
        1.  **Sube el Archivo de Excel**: Haz clic en el botón 'Browse files' y selecciona tu archivo de Excel.
            - **Debe** tener una columna titulada exactamente `DNI`.
            - Los valores en esta columna se usarán para los nuevos nombres de archivo.
        2.  **Sube el Archivo PDF**: Selecciona el documento PDF único que quieres que se copie para cada DNI.
        3.  **Define el Nombre del Archivo**: Escribe un nombre descriptivo en el cuadro de texto. Por ejemplo, si ingresas `factura_mensual`, los archivos resultantes se llamarán como `12345678_factura_mensual.pdf`.
        4.  **Genera y Descarga**: Haz clic en el botón 'Generar Archivo ZIP'. Una vez que se complete el procesamiento, aparecerá un botón 'Descargar Archivo ZIP' para que guardes el resultado.
        """
    )

