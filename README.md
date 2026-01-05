# GeoSondeos - Calculadora de número y distribución de sondeos

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![PyQt5](https://img.shields.io/badge/GUI-PyQt5-green.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

Aplicación profesional desarrollada para la determinación de la cantidad y distribución de puntos de exploración de campo, cumpliendo estrictamente con la **Norma Boliviana de Estudios Geotécnicos (CNBEG)**.

## 🛠️ Funcionalidades Técnicas

### 📏 Configuración Normativa (CNBEG)
* **Tipos de Edificación**: Selección de categorías C-1 a C-5 según la ***Tabla 1.- Tipos de edificaciones***.
* **Tipos de Terreno**: Selección de categorías T-1, T-2 y T-3 de acuerdo con la ***Tabla 2.- Tipos de terreno y distancia máxima entre puntos de exploración***.
* **Proyectos Especiales (C-5)**: Control dinámico para la definición del número mínimo de puntos, siguiendo la ***Tabla 3.- Número mínimo de puntos de exploración y porcentaje de sustitución***.

### 🗺️ Gestión de Geometría y Datos
* **Interfaz de Tabla**: Ingreso manual de coordenadas (X, Y) con controles para añadir (+) o quitar (-) filas dinámicamente.
* **Importación Masiva**: Soporte para archivos Excel (.xlsx) y CSV.
    * **NOTA**: El archivo debe contener una única hoja con las coordenadas; el encabezado es opcional.
* **Visualización Geométrica**: Generación de polígonos de terreno y distribución espacial de sondeos con radios de influencia, bajo lo estipulado en el ***Artículo 9.- Determinación del número de puntos de exploración***.
* **Limpiar**: Función para eliminar los datos ingresados, resetear la geometría del terreno y limpiar los cálculos realizados para iniciar un nuevo proyecto.

### 📤 Módulo de Exportación
* **Excel**: Genera una tabla de coordenadas final en formato `.xlsx` detallando la ubicación y el radio de influencia de cada sondeo.
* **AutoCAD**: Exportación a archivo `.dxf` que incluye la geometría del terreno, los puntos de sondeo y sus áreas de influencia.
* **Word**: Generación de un reporte técnico automático que incluye datos generales del proyecto, resumen de la norma aplicada y tablas de resultados.

## 💻 Interfaz de Usuario (GUI)

El software presenta un diseño organizado en 5 pestañas jerárquicas:

1. **📖 Normativa**: Consulta visual de los lineamientos y tablas de la CNBEG.
![Normativa Aplicada](Imágenes/Portada_app.png)

2. **🏠 Inicio**: Acceso rápido, versión del software y datos de autoría.
![Inicio de la Aplicación](Imágenes/Inicio.png)

3. **📝 Información del Proyecto**: Configuración técnica (NBEG), datos del cliente e importación de geometría.
![Configuración y Datos](Imágenes/Información_del_proyecto.png)

4. **📊 Visualización de resultados**: Gráfico interactivo con Matplotlib y resumen textual de los cálculos.
![Visualización de Resultados](Imágenes/Visualización_de_resultados.png)

5. **📤 Exportar Resultados**: Herramientas para generar los entregables finales en formatos Excel, DXF y Word.
![Módulo de Exportación](Imágenes/Exportar_resultados.png)

## 📦 Requisitos e Instalación

1. **Python**: Asegúrate de tener instalada la versión 3.8 o superior.
2. **Dependencias**: Instala todas las librerías necesarias con el siguiente comando:
   ```bash
   pip install PyQt5 matplotlib pandas ezdxf python-docx shapely
   ```
3. **Herramientas de Diseño (Opcional)**: Para visualizar o modificar la interfaz gráfica (GUI.ui), es necesario instalar Qt Designer.