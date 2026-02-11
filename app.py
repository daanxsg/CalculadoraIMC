import sys
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QMessageBox, QFrame, QProgressBar,
    QRadioButton, QButtonGroup, QListWidget
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
import json
import os
from datetime import datetime
import pandas as pd


class CalculadoraIMCProfesional(QMainWindow):
    def __init__(self):
        super().__init__()
        self.init_ui()
        self.imc_actual = None
        self.historial = []
        base = os.path.dirname(__file__)
        self.historial_path = os.path.join(base, 'historial_imc.json')
        self.historial_csv_path = os.path.join(base, 'historial_imc.csv')
        self.historial_pkl_path = os.path.join(base, 'historial_imc.pkl')
        # DataFrame en memoria
        self.historial_df = pd.DataFrame(columns=['timestamp', 'sexo', 'peso', 'altura', 'imc'])
        self.cargar_historial()

    def init_ui(self):
        """Inicializa la interfaz gráfica profesional"""
        
        # Configurar ventana principal
        self.setWindowTitle('Calculadora de IMC - Sistema Profesional')
        self.setGeometry(100, 100, 900, 700)
        
        # Estilo general moderno
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f5f7fa;
            }
            QLineEdit {
                background-color: white;
                border: 2px solid #e0e6ed;
                border-radius: 8px;
                padding: 12px;
                font-size: 12px;
                selection-background-color: #007bff;
            }
            QLineEdit:focus {
                border: 2px solid #007bff;
                background-color: #f0f8ff;
            }
            QLineEdit::placeholder {
                color: #a0a9b8;
            }
        """)
        
        # Widget central
        widget_central = QWidget()
        self.setCentralWidget(widget_central)
        
        # Layout principal
        layout_principal = QHBoxLayout()
        layout_principal.setSpacing(20)
        layout_principal.setContentsMargins(30, 30, 30, 30)
        
        # Panel izquierdo - Entrada de datos
        panel_izquierdo = self.crear_panel_entrada()
        
        # Panel derecho - Resultados
        panel_derecho = self.crear_panel_resultados()
        
        layout_principal.addWidget(panel_izquierdo, 1)
        layout_principal.addWidget(panel_derecho, 1)
        
        widget_central.setLayout(layout_principal)

    def crear_panel_entrada(self):
        """Crea el panel de entrada de datos"""
        panel = QFrame()
        panel.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 15px;
                border: 1px solid #e0e6ed;
            }
        """)
        
        layout = QVBoxLayout()
        layout.setSpacing(25)
        layout.setContentsMargins(30, 30, 30, 30)
        
        # Encabezado
        titulo = QLabel('📊 Datos Personales')
        titulo.setFont(QFont('Segoe UI', 18, QFont.Bold))
        titulo.setStyleSheet("color: #1a1a2e; margin-bottom: 10px;")
        layout.addWidget(titulo)
        
        # Línea separadora
        separador = QFrame()
        separador.setFrameShape(QFrame.HLine)
        separador.setStyleSheet("color: #e0e6ed;")
        layout.addWidget(separador)
        
        # Sección Peso
        label_peso = QLabel('Peso (kilogramos)')
        label_peso.setFont(QFont('Segoe UI', 11, QFont.Bold))
        label_peso.setStyleSheet("color: #2d3436;")
        layout.addWidget(label_peso)
        
        self.input_peso = QLineEdit()
        self.input_peso.setPlaceholderText('Ej: 70.5')
        self.input_peso.setFont(QFont('Segoe UI', 12))
        self.input_peso.setMinimumHeight(45)
        layout.addWidget(self.input_peso)
        
        # Sección Altura
        label_altura = QLabel('Altura (centímetros)')
        label_altura.setFont(QFont('Segoe UI', 11, QFont.Bold))
        label_altura.setStyleSheet("color: #2d3436;")
        layout.addWidget(label_altura)
        
        self.input_altura = QLineEdit()
        self.input_altura.setPlaceholderText('Ej: 175')
        self.input_altura.setFont(QFont('Segoe UI', 12))
        self.input_altura.setMinimumHeight(45)
        layout.addWidget(self.input_altura)

        # Sección Sexo
        label_sexo = QLabel('Sexo')
        label_sexo.setFont(QFont('Segoe UI', 11, QFont.Bold))
        label_sexo.setStyleSheet("color: #2d3436;")
        layout.addWidget(label_sexo)

        sexo_layout = QHBoxLayout()
        self.radio_hombre = QRadioButton('Hombre')
        self.radio_mujer = QRadioButton('Mujer')
        self.radio_hombre.setFont(QFont('Segoe UI', 11))
        self.radio_mujer.setFont(QFont('Segoe UI', 11))
        self.radio_hombre.setChecked(True)
        self.sexo_group = QButtonGroup()
        self.sexo_group.addButton(self.radio_hombre)
        self.sexo_group.addButton(self.radio_mujer)
        sexo_layout.addWidget(self.radio_hombre)
        sexo_layout.addWidget(self.radio_mujer)
        sexo_layout.addStretch()
        layout.addLayout(sexo_layout)
        
        # Sección de Botones
        layout_botones = QHBoxLayout()
        layout_botones.setSpacing(15)
        
        btn_calcular = QPushButton('🔢 Calcular IMC')
        btn_calcular.setFont(QFont('Segoe UI', 12, QFont.Bold))
        btn_calcular.setMinimumHeight(50)
        btn_calcular.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                          stop: 0 #007bff, stop: 1 #0056b3);
                color: white;
                border: none;
                border-radius: 8px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                          stop: 0 #0056b3, stop: 1 #003d82);
            }
            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                          stop: 0 #003d82, stop: 1 #002551);
            }
        """)
        btn_calcular.clicked.connect(self.calcular_imc)
        
        btn_limpiar = QPushButton('🧹 Limpiar')
        btn_limpiar.setFont(QFont('Segoe UI', 12, QFont.Bold))
        btn_limpiar.setMinimumHeight(50)
        btn_limpiar.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                          stop: 0 #6c757d, stop: 1 #5a6268);
                color: white;
                border: none;
                border-radius: 8px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                          stop: 0 #5a6268, stop: 1 #4e555b);
            }
            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                          stop: 0 #4e555b, stop: 1 #3e444a);
            }
        """)
        btn_limpiar.clicked.connect(self.limpiar_campos)
        
        layout_botones.addWidget(btn_calcular)
        layout_botones.addWidget(btn_limpiar)
        layout.addLayout(layout_botones)
        
        # Información
        info_box = QFrame()
        info_box.setStyleSheet("""
            QFrame {
                background-color: #e7f3ff;
                border-left: 4px solid #007bff;
                border-radius: 5px;
                padding: 15px;
            }
        """)
        info_layout = QVBoxLayout()
        info_label = QLabel('ℹ️ Instrucciones')
        info_label.setFont(QFont('Segoe UI', 10, QFont.Bold))
        info_label.setStyleSheet("color: #0056b3;")
        info_layout.addWidget(info_label)
        
        info_text = QLabel('1. Ingresa tu peso en kilogramos\n2. Ingresa tu altura en centímetros\n3. Haz clic en "Calcular IMC"\n4. Visualiza tu resultado')
        info_text.setFont(QFont('Segoe UI', 9))
        info_text.setStyleSheet("color: #0d47a1; line-height: 1.6;")
        info_layout.addWidget(info_text)
        info_box.setLayout(info_layout)
        layout.addWidget(info_box)
        
        layout.addStretch()
        panel.setLayout(layout)
        
        return panel

    def crear_panel_resultados(self):
        """Crea el panel de resultados"""
        panel = QFrame()
        panel.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 15px;
                border: 1px solid #e0e6ed;
            }
        """)
        
        layout = QVBoxLayout()
        layout.setSpacing(20)
        layout.setContentsMargins(30, 30, 30, 30)
        
        # Encabezado
        titulo = QLabel('📈 Resultados')
        titulo.setFont(QFont('Segoe UI', 18, QFont.Bold))
        titulo.setStyleSheet("color: #1a1a2e;")
        layout.addWidget(titulo)
        
        # Línea separadora
        separador = QFrame()
        separador.setFrameShape(QFrame.HLine)
        separador.setStyleSheet("color: #e0e6ed;")
        layout.addWidget(separador)
        
        # Resultado IMC
        self.label_resultado = QLabel('Esperando datos...')
        self.label_resultado.setFont(QFont('Segoe UI', 36, QFont.Bold))
        self.label_resultado.setAlignment(Qt.AlignCenter)
        self.label_resultado.setStyleSheet("color: #a0a9b8; padding: 20px;")
        layout.addWidget(self.label_resultado)
        
        # Barra de progreso visual
        self.progreso_imc = QProgressBar()
        self.progreso_imc.setMaximum(40)
        self.progreso_imc.setValue(0)
        self.progreso_imc.setFont(QFont('Segoe UI', 10))
        self.progreso_imc.setMinimumHeight(30)
        self.progreso_imc.setStyleSheet("""
            QProgressBar {
                border: 2px solid #e0e6ed;
                border-radius: 8px;
                background-color: #f0f0f0;
                height: 30px;
            }
            QProgressBar::chunk {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                          stop: 0 #4CAF50, stop: 1 #45a049);
                border-radius: 6px;
            }
        """)
        layout.addWidget(self.progreso_imc)
        
        # Categoría
        self.label_categoria = QLabel('')
        self.label_categoria.setFont(QFont('Segoe UI', 16, QFont.Bold))
        self.label_categoria.setAlignment(Qt.AlignCenter)
        self.label_categoria.setStyleSheet("color: #a0a9b8; padding: 15px;")
        layout.addWidget(self.label_categoria)
        
        # Caja de información detallada
        self.info_detallada = QFrame()
        self.info_detallada.setStyleSheet("""
            QFrame {
                background-color: #f8f9fa;
                border-radius: 8px;
                padding: 15px;
            }
        """)
        info_layout = QVBoxLayout()
        self.label_info = QLabel('')
        self.label_info.setFont(QFont('Segoe UI', 10))
        self.label_info.setAlignment(Qt.AlignCenter)
        self.label_info.setStyleSheet("color: #595959; line-height: 1.8;")
        self.label_info.setWordWrap(True)
        info_layout.addWidget(self.label_info)
        self.info_detallada.setLayout(info_layout)
        layout.addWidget(self.info_detallada)
        
        # Escala de categorías
        escala_label = QLabel('📊 Escala de Referencia')
        escala_label.setFont(QFont('Segoe UI', 10, QFont.Bold))
        escala_label.setStyleSheet("color: #2d3436;")
        layout.addWidget(escala_label)
        
        escala_box = QFrame()
        escala_box.setStyleSheet("background-color: #f8f9fa; border-radius: 8px;")
        escala_layout = QVBoxLayout()
        
        categorias = [
            ("< 18.5", "Peso Bajo", "#FF9800"),
            ("18.5 - 24.9", "Peso Normal", "#4CAF50"),
            ("25.0 - 29.9", "Sobrepeso", "#FFC107"),
            ("> 30.0", "Obesidad", "#F44336")
        ]
        
        for rango, categoria, color in categorias:
            cat_layout = QHBoxLayout()
            cat_layout.setSpacing(10)
            
            color_box = QFrame()
            color_box.setStyleSheet(f"background-color: {color}; border-radius: 4px;")
            color_box.setMinimumWidth(20)
            color_box.setMaximumWidth(20)
            
            cat_text = QLabel(f"{rango}: {categoria}")
            cat_text.setFont(QFont('Segoe UI', 9))
            cat_text.setStyleSheet("color: #595959;")
            
            cat_layout.addWidget(color_box)
            cat_layout.addWidget(cat_text)
            cat_layout.addStretch()
            
            escala_layout.addLayout(cat_layout)
        
        escala_box.setLayout(escala_layout)
        layout.addWidget(escala_box)

        # Historial de cálculos
        historial_label = QLabel('📚 Historial de Cálculos')
        historial_label.setFont(QFont('Segoe UI', 10, QFont.Bold))
        historial_label.setStyleSheet("color: #2d3436;")
        layout.addWidget(historial_label)

        self.historial_list = QListWidget()
        self.historial_list.setMinimumHeight(150)
        layout.addWidget(self.historial_list)

        btn_borrar_historial = QPushButton('🗑️ Borrar Historial')
        btn_borrar_historial.setFont(QFont('Segoe UI', 10, QFont.Bold))
        btn_borrar_historial.setStyleSheet('background:#dc3545;color:white;border-radius:6px;')
        btn_borrar_historial.setMinimumHeight(40)
        btn_borrar_historial.clicked.connect(self.borrar_historial)
        layout.addWidget(btn_borrar_historial)
        
        layout.addStretch()
        panel.setLayout(layout)
        
        return panel

    def calcular_imc(self):
        """Calcula el IMC basado en los datos ingresados"""
        try:
            # Obtener valores de los campos
            peso = float(self.input_peso.text())
            altura = float(self.input_altura.text())
            
            # Validar que los valores sean positivos
            if peso <= 0 or altura <= 0:
                QMessageBox.critical(self, 'Error de Validación', 
                    'El peso y la altura deben ser números positivos')
                return
            
            if altura > 300:
                QMessageBox.warning(self, 'Advertencia', 
                    'La altura parece demasiado grande. ¿Está en centímetros?')
                return
            
            # Convertir altura a metros
            altura_metros = altura / 100
            
            # Calcular IMC
            imc = peso / (altura_metros ** 2)
            self.imc_actual = imc
            
            # Mostrar resultado principal
            self.label_resultado.setText(f'{imc:.1f}')
            
            # Determinar categoría y actualizar visualización
            if imc < 18.5:
                categoria = 'Peso Bajo'
                color = '#FF9800'
                descripcion = 'Tu peso está por debajo del rango normal.\nConsulta con un nutricionista.'
                progreso = 5
            elif imc < 25:
                categoria = 'Peso Normal ✓'
                color = '#4CAF50'
                descripcion = '¡Excelente! Tu peso está en el rango saludable.\nMantén tu estilo de vida.'
                progreso = 15
            elif imc < 30:
                categoria = 'Sobrepeso'
                color = '#FFC107'
                descripcion = 'Tu peso está por encima de lo normal.\nConsiderá aumentar tu actividad física.'
                progreso = 25
            else:
                categoria = 'Obesidad'
                color = '#F44336'
                descripcion = 'Tu peso está muy por encima de lo normal.\nConsulta con un profesional de salud.'
                progreso = 35
            
            # Actualizar etiqueta de categoría
            self.label_categoria.setText(categoria)
            self.label_categoria.setStyleSheet(f"color: {color}; padding: 15px; font-weight: bold;")
            
            # Actualizar barra de progreso
            self.progreso_imc.setValue(progreso)
            
            # Actualizar información detallada
            self.label_info.setText(f'{descripcion}\n\nTu IMC: {imc:.2f} kg/m²\nPeso: {peso} kg | Altura: {altura} cm')
            
            # Cambiar color de la ventana de información
            self.info_detallada.setStyleSheet(f"""
                QFrame {{
                    background-color: {color}15;
                    border-left: 4px solid {color};
                    border-radius: 8px;
                    padding: 15px;
                }}
            """)
            
            # Cambiar color de la barra de progreso
            self.progreso_imc.setStyleSheet(f"""
                QProgressBar {{
                    border: 2px solid #e0e6ed;
                    border-radius: 8px;
                    background-color: #f0f0f0;
                    height: 30px;
                }}
                QProgressBar::chunk {{
                    background: {color};
                    border-radius: 6px;
                }}
            """)
            # Guardar en historial
            sexo = 'Hombre' if self.radio_hombre.isChecked() else 'Mujer'
            entrada = {
                'timestamp': datetime.now().isoformat(),
                'sexo': sexo,
                'peso': peso,
                'altura': altura,
                'imc': round(imc, 2)
            }
            self.historial.append(entrada)
            # Actualizar DataFrame y guardar en disco
            try:
                self.historial_df = pd.DataFrame(self.historial)
            except Exception:
                self.historial_df = pd.DataFrame(self.historial, columns=['timestamp', 'sexo', 'peso', 'altura', 'imc'])
            self.guardar_historial()
            self.actualizar_lista_historial()
            
        except ValueError:
            QMessageBox.critical(self, 'Error de Entrada', 
                'Por favor, ingresa valores numéricos válidos.\nEj: Peso: 70.5 | Altura: 175')

    def limpiar_campos(self):
        """Limpia todos los campos de entrada"""
        self.input_peso.clear()
        self.input_altura.clear()
        self.label_resultado.setText('Esperando datos...')
        self.label_categoria.setText('')
        self.label_info.setText('')
        self.progreso_imc.setValue(0)
        self.info_detallada.setStyleSheet("""
            QFrame {
                background-color: #f8f9fa;
                border-radius: 8px;
                padding: 15px;
            }
        """)
        self.progreso_imc.setStyleSheet("""
            QProgressBar {
                border: 2px solid #e0e6ed;
                border-radius: 8px;
                background-color: #f0f0f0;
                height: 30px;
            }
            QProgressBar::chunk {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                          stop: 0 #4CAF50, stop: 1 #45a049);
                border-radius: 6px;
            }
        """)
        self.input_peso.setFocus()

    def cargar_historial(self):
        """Carga el historial desde un archivo JSON si existe"""
        try:
            if os.path.exists(self.historial_path):
                with open(self.historial_path, 'r', encoding='utf-8') as f:
                    self.historial = json.load(f)
            else:
                self.historial = []
        except Exception:
            self.historial = []
        # Sincronizar DataFrame
        try:
            if len(self.historial) > 0:
                self.historial_df = pd.DataFrame(self.historial)
            else:
                self.historial_df = pd.DataFrame(columns=['timestamp', 'sexo', 'peso', 'altura', 'imc'])
        except Exception:
            self.historial_df = pd.DataFrame(columns=['timestamp', 'sexo', 'peso', 'altura', 'imc'])
        self.actualizar_lista_historial()

    def guardar_historial(self):
        """Guarda el historial actual en un archivo JSON"""
        try:
            with open(self.historial_path, 'w', encoding='utf-8') as f:
                json.dump(self.historial, f, ensure_ascii=False, indent=2)
        except Exception as e:
            QMessageBox.warning(self, 'Error', f'No se pudo guardar el historial: {e}')
            return

        # Además guardar en formatos de Pandas (CSV y PKL)
        try:
            df = pd.DataFrame(self.historial)
            # Normalizar columnas si faltan
            for c in ['timestamp', 'sexo', 'peso', 'altura', 'imc']:
                if c not in df.columns:
                    df[c] = None
            df.to_csv(self.historial_csv_path, index=False, encoding='utf-8')
            df.to_pickle(self.historial_pkl_path)
            # mantener referencia en memoria
            self.historial_df = df
        except Exception as e:
            QMessageBox.warning(self, 'Error', f'No se pudo guardar el historial (pandas): {e}')

    def actualizar_lista_historial(self):
        """Actualiza la QListWidget que muestra el historial"""
        if not hasattr(self, 'historial_list'):
            return
        self.historial_list.clear()
        # Mostrar desde DataFrame (más fiable)
        try:
            df = self.historial_df.copy()
            # Mostrar en orden inverso (más reciente primero)
            df = df.iloc[::-1]
            for _, entrada in df.iterrows():
                ts = entrada.get('timestamp', '')
                try:
                    tsf = datetime.fromisoformat(ts).strftime('%Y-%m-%d %H:%M:%S')
                except Exception:
                    tsf = ts
                sexo = entrada.get('sexo', '')
                peso = entrada.get('peso', '')
                altura = entrada.get('altura', '')
                imc = entrada.get('imc', '')
                texto = f"{tsf} — {sexo} — IMC: {imc} (Peso: {peso} kg, Altura: {altura} cm)"
                self.historial_list.addItem(texto)
        except Exception:
            # Fallback a lista simple
            for entrada in reversed(self.historial):
                ts = entrada.get('timestamp', '')
                try:
                    tsf = datetime.fromisoformat(ts).strftime('%Y-%m-%d %H:%M:%S')
                except Exception:
                    tsf = ts
                sexo = entrada.get('sexo', '')
                peso = entrada.get('peso', '')
                altura = entrada.get('altura', '')
                imc = entrada.get('imc', '')
                texto = f"{tsf} — {sexo} — IMC: {imc} (Peso: {peso} kg, Altura: {altura} cm)"
                self.historial_list.addItem(texto)

    def borrar_historial(self):
        """Borra el historial en memoria y en el archivo después de confirmar"""
        reply = QMessageBox.question(self, 'Confirmar',
                                     '¿Deseas borrar todo el historial?',
                                     QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if reply == QMessageBox.Yes:
            self.historial = []
            try:
                if os.path.exists(self.historial_path):
                    os.remove(self.historial_path)
            except Exception as e:
                QMessageBox.warning(self, 'Error', f'No se pudo borrar el archivo: {e}')
            self.actualizar_lista_historial()


def main():
    app = QApplication(sys.argv)
    ventana = CalculadoraIMCProfesional()
    ventana.show()
    sys.exit(app.exec_())


if __name__ == '__main__':
    main()
