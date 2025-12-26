import sys
import os
from PyQt5 import QtWidgets, uic, QtCore
from PyQt5.QtWidgets import (
    QTableWidgetItem, QMessageBox, QFileDialog,
    QApplication, QVBoxLayout
)

# =======================
# MATPLOTLIB (QT)
# =======================
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from matplotlib.patches import Circle

# =======================
# TUS MÓDULOS
# =======================
from importador import leer_archivo_excel
from calculos import procesar_geometria_norma
import ezdxf
import pandas as pd
from docx import Document

# =======================
# RUTA UI
# =======================
if hasattr(sys, '_MEIPASS'):
    carpeta_actual = sys._MEIPASS
else:
    carpeta_actual = os.path.dirname(os.path.abspath(__file__))

ARCHIVO_UI = os.path.join(carpeta_actual, 'GUI.ui')


# ==========================================================
# WORKER CÁLCULO
# ==========================================================
class CalculoWorker(QtCore.QObject):
    finished = QtCore.pyqtSignal(dict)
    progress = QtCore.pyqtSignal(int)
    error = QtCore.pyqtSignal(str)

    def __init__(self, puntos, edificacion, terreno,n_c5=0):
        super().__init__()
        self.puntos = puntos
        self.edif = edificacion
        self.suelo = terreno
        self.n_c5 = n_c5

    def run(self):
        try:
            datos = procesar_geometria_norma(
                self.puntos,
                self.edif,
                self.suelo,
                n_c5=self.n_c5,
                callback=self.progress.emit
            )

            if "error" in datos:
                self.error.emit(datos["error"])
            else:
                self.finished.emit(datos)

        except Exception as e:
            self.error.emit(str(e))


# ==========================================================
# APP PRINCIPAL
# ==========================================================
class GeoSondeosApp(QtWidgets.QMainWindow):

    def __init__(self):
        super().__init__()
        uic.loadUi(ARCHIVO_UI, self)

        self.configurar_tabla()
        self.cargar_combos()
        self.inicializar_grafico()


        # Iniciar app
        if hasattr(self, 'btn_inicio_comenzar'):
            self.btn_inicio_comenzar.clicked.connect(self.accion_iniciar_nuevo)
        # -----------------
        # CONEXIONES
        # -----------------
        self.btn_calcular.clicked.connect(self.iniciar_calculo)
        self.btn_importar_excel.clicked.connect(self.importar_excel)
        self.btn_add_row.clicked.connect(self.agregar_fila)
        self.btn_remove_row.clicked.connect(self.eliminar_fila)
        if hasattr(self, 'btn_limpiar'):
            self.btn_limpiar.clicked.connect(self.limpiar_todo)


        # Botones de exportación
        self.btn_export_excel.clicked.connect(self.exportar_excel)
        self.btn_export_cad.clicked.connect(self.exportar_cad)
        self.btn_export_word.clicked.connect(self.exportar_word)
        # Barra de progreso
        self.progressBar.setRange(0, 100)
        self.progressBar.setValue(0)
        self.progressBar.setVisible(False)
        self.progressBar.setStyleSheet("""
                QProgressBar {
                    border: 1px solid #B0B0B0;
                    border-radius: 5px;
                    text-align: center;  /* Esto asegura que el % quede en el medio */
                    background-color: #FFFFFF;
                    color: black;
                }
                QProgressBar::chunk {
                    background-color: #4CAF50; /* Verde estilo Excel */
                    width: 20px;
                }
            """)
        if hasattr(self, 'spin_c5'):
            self.spin_c5.setEnabled(False)

        self.combo_edificacion.currentTextChanged.connect(self.controlar_c5)
    # ======================================================
    # TABLA
    # ======================================================
    def configurar_tabla(self):
        self.table_vertices.setColumnCount(2)
        self.table_vertices.setHorizontalHeaderLabels(["x (m)", "y (m)"])
        self.table_vertices.horizontalHeader().setStretchLastSection(True)

    def agregar_fila(self):
        self.table_vertices.insertRow(self.table_vertices.rowCount())

    def eliminar_fila(self):
        r = self.table_vertices.currentRow()
        if r >= 0:
            self.table_vertices.removeRow(r)

    def obtener_puntos(self):
        puntos = []
        for i in range(self.table_vertices.rowCount()):
            ix = self.table_vertices.item(i, 0)
            iy = self.table_vertices.item(i, 1)
            if ix and iy:
                try:
                    puntos.append((float(ix.text()), float(iy.text())))
                except:
                    pass
        return puntos

    # ======================================================
    # COMBOS
    # ======================================================
    def cargar_combos(self):
        self.combo_edificacion.addItems(
            ["C-1", "C-2", "C-3", "C-4a", "C-4b", "C-4c", "C-5"]
        )
        self.combo_terreno.addItems(["T-1", "T-2", "T-3"])
    def controlar_c5(self, texto):
        """
        Activa el input SOLO si es C-5
        """
        if hasattr(self, 'spin_c5'):
            self.spin_c5.setEnabled(texto.strip() == "C-5")

    # ======================================================
    # IMPORTAR EXCEL
    # ======================================================
    def importar_excel(self):
        archivo, _ = QFileDialog.getOpenFileName(
            self, "Importar archivo", "", "Excel (*.xlsx *.xls *.csv)"
        )
        if not archivo:
            return

        df, error = leer_archivo_excel(archivo)
        if error:
            QMessageBox.critical(self, "Error", error)
            return

        self.table_vertices.setRowCount(len(df))
        for i in range(len(df)):
            self.table_vertices.setItem(i, 0, QTableWidgetItem(str(df.iat[i, 0])))
            self.table_vertices.setItem(i, 1, QTableWidgetItem(str(df.iat[i, 1])))

    # ======================================================
    # INICIAR DEL MENÚ
    # ======================================================
    def accion_iniciar_nuevo(self):
        """
        Prepara la interfaz para un proyecto fresco y cambia de pestaña.
        """
        # 1. Limpieza Silenciosa (Reseteamos variables y tablas)
        if hasattr(self, 'table_vertices'): self.table_vertices.setRowCount(0)
        if hasattr(self, 'text_resultado'): self.text_resultado.clear()
        if hasattr(self, 'progressBar'): 
            self.progressBar.setVisible(False)
            self.progressBar.setValue(0)
        
        # Limpiar gráfico
        if hasattr(self, 'ax'):
            self.ax.clear()
            self.ax.grid(True, linestyle='--', alpha=0.5)
            self.ax.set_title("Vista previa")
            self.canvas.draw_idle()

        # Reseteamos combos
        if hasattr(self, 'combo_edificacion'): self.combo_edificacion.setCurrentIndex(0)
        if hasattr(self, 'combo_terreno'): self.combo_terreno.setCurrentIndex(0)

        # 2. Navegación: Ir a la pestaña de "Datos del Terreno"
        # NOTA: Verifica en Qt Designer qué índice es esa pestaña (0, 1, 2...)
        # Usualmente: 0=Inicio, 1=Datos/Importar, 2=Resultados
        if hasattr(self, 'tabWidget'):
            self.tabWidget.setCurrentIndex(2)

    # ======================================================
    # CÁLCULO (THREAD + PROGRESS)
    # ======================================================
    def iniciar_calculo(self):
        n_c5 = 0
        if self.combo_edificacion.currentText().strip() == "C-5":
            if hasattr(self, 'spin_c5'):
                n_c5 = self.spin_c5.value()

        puntos = self.obtener_puntos()
        if len(puntos) < 3:
            QMessageBox.warning(self, "Atención", "Mínimo 3 puntos.")
            return

        # 🔑 MOSTRAR BARRA Y FORZAR REPINTADO
        self.progressBar.setVisible(True)
        self.progressBar.setValue(0)
        QApplication.processEvents()

        self.thread = QtCore.QThread()
        self.worker = CalculoWorker(
            puntos,
            self.combo_edificacion.currentText(),
            self.combo_terreno.currentText(),
            n_c5
        )

        self.worker.moveToThread(self.thread)

        self.thread.started.connect(self.worker.run)
        self.worker.progress.connect(self.progressBar.setValue)
        self.worker.finished.connect(self.calculo_terminado)
        self.worker.error.connect(self.mostrar_error)

        self.worker.finished.connect(self.thread.quit)
        self.worker.finished.connect(self.worker.deleteLater)
        self.thread.finished.connect(self.thread.deleteLater)

        self.thread.start()

    def calculo_terminado(self, datos):

        self.progressBar.setValue(100)

        # Ocultar barra luego de 0.5 s (para que SE VEA)
        QtCore.QTimer.singleShot(
            500, lambda: self.progressBar.setVisible(False)
        )

        self.text_resultado.setPlainText(datos["texto"])
        self.actualizar_grafico(datos)
        self.datos_resultado = datos

    # ======================================================
    # GRAFICO
    # ======================================================
    def inicializar_grafico(self):
        layout = QVBoxLayout(self.plot_widget)
        self.fig = Figure(figsize=(6, 6), dpi=90)
        self.canvas = FigureCanvas(self.fig)
        self.ax = self.fig.add_subplot(111)
        layout.addWidget(self.canvas)

    def actualizar_grafico(self, datos):

        self.ax.clear()

        pol = datos["poligono"]
        puntos = datos["puntos"]
        radio = datos["radio"]

        x, y = pol.exterior.xy
        self.ax.plot(x, y, linewidth=2)
        self.ax.fill(x, y, alpha=0.3)

        for p in puntos:
            self.ax.scatter(p.x, p.y, s=50)
            self.ax.add_patch(
                Circle((p.x, p.y), radio, fill=False,edgecolor="#5C12DDFF", alpha=0.5)
            )

        self.ax.set_aspect("equal")
        self.ax.set_xlabel("x (m)")
        self.ax.set_ylabel("y (m)")
        self.ax.set_title("Sondeos geotécnicos y sus áreas de influencia")
        self.ax.grid(True)
        self.canvas.draw_idle()

    # ======================================================
    # ERRORES
    # ======================================================
    def mostrar_error(self, msg):
        self.progressBar.setVisible(False)
        QMessageBox.critical(self, "Error", msg)
    
    def limpiar_todo(self):
        """
        Limpia geometría, tabla, texto, gráfico y progreso
        """

        # -------------------------
        # 1. LIMPIAR TABLA
        # -------------------------
        if hasattr(self, 'table_vertices'):
            self.table_vertices.clearContents()
            self.table_vertices.setRowCount(0)

        # -------------------------
        # 2. LIMPIAR TEXTO RESUMEN
        # -------------------------
        if hasattr(self, 'text_resultado'):
            self.text_resultado.clear()

        # -------------------------
        # 3. LIMPIAR GRÁFICO
        # -------------------------
        if hasattr(self, 'ax'):
            self.ax.clear()
            self.ax.set_title("Vista previa")
            self.ax.set_xlabel("x (m)")
            self.ax.set_ylabel("y (m)")
            self.ax.grid(True)
            self.ax.set_aspect("equal")

            if hasattr(self, 'canvas'):
                self.canvas.draw_idle()

        # -------------------------
        # 4. LIMPIAR BARRA PROGRESO
        # -------------------------
        if hasattr(self, 'progressBar'):
            self.progressBar.setValue(0)
            self.progressBar.setVisible(False)

        # -------------------------
        # 5. LIMPIAR REFERENCIAS (OPCIONAL)
        # -------------------------
        self.thread_calc = None
        self.worker_calc = None
        # Exportar a Excel
    def exportar_excel(self):
        if not hasattr(self, 'datos_resultado'):
            QMessageBox.warning(self, "Atención", "No hay resultados para exportar.")
            return

        archivo, _ = QFileDialog.getSaveFileName(
            self, "Exportar a Excel", "", "Excel (*.xlsx)"
        )
        if not archivo:
            return

        puntos = self.datos_resultado["puntos"]
        radio = self.datos_resultado["radio"]

        data = []
        for i, p in enumerate(puntos, start=1):
            data.append({
                    "Sondeo": f"S-{i}",
                    "X (m)": round(p.x, 2),  
                    "Y (m)": round(p.y, 2),  
                    "Radio Influencia (m)": radio
                })

        df = pd.DataFrame(data)
        df.to_excel(archivo, index=False)

        QMessageBox.information(self, "Éxito", "Archivo Excel exportado correctamente.")
    # Exportar a Autocad 
    def exportar_cad(self):
        if not hasattr(self, 'datos_resultado'):
            QMessageBox.warning(self, "Atención", "No hay resultados para exportar.")
            return

        archivo, _ = QFileDialog.getSaveFileName(
            self, "Exportar a AutoCAD", "", "DXF (*.dxf)"
        )
        if not archivo:
            return

        

        doc = ezdxf.new()
        msp = doc.modelspace()

        pol = self.datos_resultado["poligono"]
        puntos = self.datos_resultado["puntos"]
        radio = self.datos_resultado["radio"]

        # Polígono
        coords = list(pol.exterior.coords)
        msp.add_lwpolyline(coords, close=True)

        # Sondeos + círculos
        for p in puntos:
            msp.add_point((p.x, p.y))
            msp.add_circle((p.x, p.y), radio)

        doc.saveas(archivo)

        QMessageBox.information(self, "Éxito", "Archivo DXF exportado correctamente.")
    # Datos a word
    def exportar_word(self):
        if not hasattr(self, 'datos_resultado'):
            QMessageBox.warning(self, "Atención", "No hay resultados para exportar.")
            return

        archivo, _ = QFileDialog.getSaveFileName(
            self, "Generar reporte Word", "", "Word (*.docx)"
        )
        if not archivo:
            return

        doc = Document()
        doc.add_heading("Reporte de Estudio Geotécnico", level=1)
        #doc.add_paragraph(f"Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        doc.add_heading("Datos Generales del proyecto", level=2)
        # Datos extraidos del usuario 
        nombre_proyecto = self.input_proyecto.text().strip()
        ubicacion_proyecto = self.input_ubicacion.text().strip()
        cliente_proyecto = self.input_cliente.text().strip()
        ingeniero_proyecto = self.input_ingeniero.text().strip()
        


        texto1=(
            f"Nombre del proyecto: {nombre_proyecto}\n"
            f"Ubicación: {ubicacion_proyecto}\n"
            f"Cliente: {cliente_proyecto}\n"
            f"Ingeniero Responsable: {ingeniero_proyecto}\n"
            
        )
        doc.add_paragraph(texto1)


        # Texto resumen
        doc.add_heading("Resumen del estudio", level=2)
        doc.add_paragraph(self.datos_resultado["texto"])

        # Tabla
        doc.add_heading("Coordenadas de los sondeos", level=2)
        puntos = self.datos_resultado["puntos"]
        table = doc.add_table(rows=1, cols=3)
        hdr = table.rows[0].cells
        hdr[0].text = "Sondeo"
        hdr[1].text = "X (m)"
        hdr[2].text = "Y (m)"

        for i, p in enumerate(puntos, start=1):
            row = table.add_row().cells
            row[0].text = f"S-{i}"
            row[1].text = f"{p.x:.2f}"
            row[2].text = f"{p.y:.2f}"

        doc.save(archivo)

        QMessageBox.information(self, "Éxito", "Reporte Word generado correctamente.")




# ==========================================================
# MAIN
# ==========================================================
if __name__ == "__main__":
    app = QApplication(sys.argv)
    w = GeoSondeosApp()
    w.show()
    sys.exit(app.exec_())
