# -*- coding: utf-8 -*-
"""
Sistema de Diagnostico de Compensaciones Salariales
===================================================
Version Comercial - Preparada para distribucion
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score
from scipy import stats
from io import BytesIO
from datetime import datetime
import base64

# Para generacion de PDF
from fpdf import FPDF

# ============================================================================
# CONFIGURACION PERSONALIZABLE - MODIFICA ESTOS VALORES PARA TU MARCA
# ============================================================================
CONFIG = {
    "nombre_app": "Diagnostico Salarial Pro",
    "subtitulo": "Analisis Integral de Equidad y Compensaciones",
    "empresa": "Tu Consultora",  # Cambia por el nombre de tu empresa
    "version": "2.0",
    "color_primario": "#667eea",
    "color_secundario": "#764ba2",
    "mostrar_creditos": True,
    "email_soporte": "soporte@tuconsultora.com",
}
# ============================================================================

# Configuracion de pagina
st.set_page_config(
    page_title=CONFIG["nombre_app"],
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Estilos CSS personalizados
st.markdown(f"""
<style>
    .main-header {{
        background: linear-gradient(135deg, {CONFIG["color_primario"]} 0%, {CONFIG["color_secundario"]} 100%);
        padding: 2rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
    }}
    .main-header h1 {{
        margin: 0;
        font-size: 2.5rem;
    }}
    .main-header p {{
        margin: 0.5rem 0 0 0;
        opacity: 0.9;
    }}
    .metric-card {{
        background: linear-gradient(135deg, {CONFIG["color_primario"]} 0%, {CONFIG["color_secundario"]} 100%);
        padding: 20px;
        border-radius: 10px;
        color: white;
        text-align: center;
    }}
    .status-badge {{
        padding: 5px 15px;
        border-radius: 20px;
        font-weight: bold;
        display: inline-block;
    }}
    .status-excellent {{ background-color: #28a745; color: white; }}
    .status-warning {{ background-color: #ffc107; color: black; }}
    .status-critical {{ background-color: #dc3545; color: white; }}
    .footer {{
        text-align: center;
        padding: 2rem;
        color: #666;
        border-top: 1px solid #eee;
        margin-top: 3rem;
    }}
    .welcome-card {{
        background: white;
        padding: 2rem;
        border-radius: 10px;
        box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        margin: 1rem 0;
    }}
    .feature-box {{
        background: #f8f9fa;
        padding: 1.5rem;
        border-radius: 8px;
        border-left: 4px solid {CONFIG["color_primario"]};
        margin: 0.5rem 0;
    }}
</style>
""", unsafe_allow_html=True)


class AnalistaCompensaciones:
    """Motor de analisis de compensaciones salariales."""

    def __init__(self):
        self.df = None
        self.metricas = {}
        self.modelo = None
        self.puntos_estimados = False
        self.outliers = None
        self.analisis_areas = None
        self.error_datos = None
        self.columnas_originales = []
        self.columnas_mapeadas = []

    def cargar_datos(self, archivo):
        """Carga datos desde archivo Excel o CSV."""
        try:
            if archivo.name.endswith('.xlsx') or archivo.name.endswith('.xls'):
                self.df = pd.read_excel(archivo)
            else:
                self.df = pd.read_csv(archivo)
            self._limpiar_datos()
            return True, "Datos cargados correctamente"
        except Exception as e:
            return False, f"Error al cargar: {str(e)}"

    def generar_datos_demo(self):
        """Genera datos de demostracion realistas."""
        np.random.seed(42)
        n = 80

        puestos_data = [
            ('Director General', 'Direccion', 1200, 150000),
            ('Director Comercial', 'Ventas', 950, 120000),
            ('Director de Operaciones', 'Operaciones', 900, 115000),
            ('Director de TI', 'Tecnologia', 880, 110000),
            ('Director de RRHH', 'Recursos Humanos', 850, 105000),
            ('Gerente de Ventas', 'Ventas', 650, 75000),
            ('Gerente de Produccion', 'Operaciones', 620, 70000),
            ('Gerente de Desarrollo', 'Tecnologia', 640, 72000),
            ('Gerente de Nominas', 'Recursos Humanos', 580, 65000),
            ('Gerente Contable', 'Finanzas', 600, 68000),
            ('Jefe de Almacen', 'Operaciones', 420, 45000),
            ('Jefe de Reclutamiento', 'Recursos Humanos', 400, 42000),
            ('Jefe de Sistemas', 'Tecnologia', 450, 48000),
            ('Coordinador de Ventas', 'Ventas', 350, 35000),
            ('Coordinador de Calidad', 'Operaciones', 340, 34000),
            ('Especialista Senior TI', 'Tecnologia', 320, 38000),
            ('Contador Senior', 'Finanzas', 300, 32000),
            ('Analista de RRHH', 'Recursos Humanos', 240, 22000),
            ('Analista de Datos', 'Tecnologia', 260, 25000),
            ('Analista Contable', 'Finanzas', 230, 21000),
            ('Ejecutivo de Ventas', 'Ventas', 200, 18000),
            ('Asistente Administrativo', 'Admin', 150, 14000),
            ('Auxiliar Contable', 'Finanzas', 130, 12000),
            ('Recepcionista', 'Admin', 120, 11000),
            ('Operario de Produccion', 'Operaciones', 100, 10000),
        ]

        registros = []
        for i in range(n):
            puesto_base = puestos_data[i % len(puestos_data)]
            genero = np.random.choice(['M', 'F'], p=[0.55, 0.45])

            puntos = puesto_base[2] + np.random.randint(-30, 30)
            salario_base = puesto_base[3] * (1 + np.random.uniform(-0.15, 0.20))

            if genero == 'F':
                salario_base *= np.random.uniform(0.88, 0.98)

            antiguedad = np.random.randint(1, 15)
            variable = salario_base * np.random.choice([0, 0.05, 0.10, 0.15], p=[0.3, 0.3, 0.25, 0.15])

            registros.append({
                'Puesto': f"{puesto_base[0]} {i//len(puestos_data)+1}" if i >= len(puestos_data) else puesto_base[0],
                'Area': puesto_base[1],
                'Genero': genero,
                'Antiguedad': antiguedad,
                'Salario_Base': round(salario_base, 2),
                'Salario_Variable': round(variable, 2),
                'Puntos': puntos
            })

        self.df = pd.DataFrame(registros)
        self._limpiar_datos()

    def _limpiar_datos(self):
        """Estandariza columnas y prepara datos."""
        self.columnas_originales = list(self.df.columns)
        self.df.columns = self.df.columns.str.strip().str.lower().str.replace(' ', '_').str.replace('-', '_')

        mapeo_columnas = {
            'puesto': 'puesto', 'cargo': 'puesto', 'posicion': 'puesto', 'position': 'puesto',
            'job': 'puesto', 'titulo': 'puesto', 'title': 'puesto', 'nombre_puesto': 'puesto',
            'area': 'area', 'departamento': 'area', 'depto': 'area', 'dept': 'area',
            'division': 'area', 'unidad': 'area', 'gerencia': 'area',
            'genero': 'genero', 'sexo': 'genero', 'gender': 'genero', 'sex': 'genero',
            'salario_base': 'salario_base', 'sueldo_base': 'salario_base',
            'sueldo_mensual': 'salario_base', 'salario_mensual': 'salario_base',
            'sueldo': 'salario_base', 'salario': 'salario_base', 'salary': 'salario_base',
            'base': 'salario_base', 'mensual': 'salario_base', 'monthly': 'salario_base',
            'compensacion': 'salario_base', 'remuneracion': 'salario_base',
            'ingreso': 'salario_base', 'pago': 'salario_base',
            'variable': 'salario_variable', 'bono': 'salario_variable', 'bonus': 'salario_variable',
            'comision': 'salario_variable', 'incentivo': 'salario_variable',
            'puntos': 'puntos', 'valuacion': 'puntos', 'hay': 'puntos', 'points': 'puntos',
            'puntaje': 'puntos', 'score': 'puntos', 'valor': 'puntos',
            'antiguedad': 'antiguedad', 'años': 'antiguedad', 'years': 'antiguedad',
            'seniority': 'antiguedad', 'tiempo': 'antiguedad'
        }

        for key, val in mapeo_columnas.items():
            if val not in self.df.columns:
                cols = [c for c in self.df.columns if key in c]
                if cols:
                    self.df.rename(columns={cols[0]: val}, inplace=True)

        self.columnas_mapeadas = list(self.df.columns)

        if 'puntos' not in self.df.columns or self.df['puntos'].isnull().all():
            self._estimar_puntos_hay()

        if 'salario_base' not in self.df.columns:
            for col in self.df.columns:
                if col not in ['puntos', 'antiguedad']:
                    try:
                        valores = pd.to_numeric(self.df[col], errors='coerce')
                        if valores.mean() > 1000:
                            self.df['salario_base'] = valores.fillna(0)
                            break
                    except:
                        continue

        if 'salario_base' in self.df.columns:
            self.df['salario_base'] = pd.to_numeric(self.df['salario_base'], errors='coerce').fillna(0)
        else:
            self.df['salario_base'] = 0

        if 'salario_variable' in self.df.columns:
            self.df['salario_variable'] = pd.to_numeric(self.df['salario_variable'], errors='coerce').fillna(0)
        else:
            self.df['salario_variable'] = 0

        self.df['total_cash'] = self.df['salario_base'] + self.df['salario_variable']

        if self.df['total_cash'].sum() == 0:
            self.error_datos = "No se detectaron columnas de salario. Verifica los nombres de las columnas."
        else:
            self.error_datos = None

        if 'genero' in self.df.columns:
            self.df['genero'] = self.df['genero'].astype(str).str.upper().str.strip()
            self.df['genero'] = self.df['genero'].replace({
                'MASCULINO': 'M', 'FEMENINO': 'F', 'HOMBRE': 'M', 'MUJER': 'F',
                'MALE': 'M', 'FEMALE': 'F', 'H': 'M', 'MU': 'F'
            })

    def _estimar_puntos_hay(self):
        """Asigna puntos preliminares basados en titulos de puesto."""
        self.puntos_estimados = True

        jerarquia = {
            'DIRECTOR GENERAL': 1200, 'CEO': 1200, 'PRESIDENTE': 1200,
            'DIRECTOR': 850, 'VP': 900, 'VICEPRESIDENTE': 900,
            'GERENTE': 600, 'MANAGER': 600, 'SUBDIRECTOR': 700,
            'JEFE': 450, 'HEAD': 450, 'LIDER': 420,
            'COORDINADOR': 350, 'SUPERVISOR': 330,
            'ESPECIALISTA': 300, 'SENIOR': 290, 'INGENIERO': 280,
            'ANALISTA': 220, 'EJECUTIVO': 210,
            'ASISTENTE': 160, 'AUXILIAR': 140, 'SECRETARIA': 145,
            'OPERARIO': 110, 'OPERADOR': 110, 'RECEPCIONISTA': 125,
            'BECARIO': 80, 'PRACTICANTE': 80
        }

        def asignar(texto):
            if not isinstance(texto, str):
                return 150
            texto = texto.upper()
            for cargo, pts in jerarquia.items():
                if cargo in texto:
                    return pts + np.random.randint(-15, 15)
            return 150

        col_puesto = 'puesto' if 'puesto' in self.df.columns else self.df.columns[0]
        self.df['puntos'] = self.df[col_puesto].apply(asignar)

    def analizar_equidad_interna(self):
        """Regresion lineal y metricas de estructura salarial."""
        X = self.df['puntos'].values.reshape(-1, 1)
        y = self.df['total_cash'].values

        if np.sum(y) == 0 or len(y) < 2:
            self.metricas['r2'] = 0
            self.metricas['pendiente'] = 0
            self.metricas['intercepto'] = 0
            self.metricas['dispersion'] = 0
            self.metricas['cv'] = 0
            self.df['residuo'] = 0
            self.df['salario_esperado'] = 0
            self.df['desviacion_pct'] = 0
            self.df['es_outlier'] = False
            self.df['posicion_salarial'] = 'Sin Datos'
            self.outliers = self.df[self.df['es_outlier']]
            self.modelo = None
            return

        self.modelo = LinearRegression()
        self.modelo.fit(X, y)

        y_pred = self.modelo.predict(X)
        residuos = y - y_pred

        self.metricas['r2'] = r2_score(y, y_pred)
        self.metricas['pendiente'] = self.modelo.coef_[0]
        self.metricas['intercepto'] = self.modelo.intercept_
        self.metricas['dispersion'] = np.std(residuos)

        mean_y = np.mean(y)
        self.metricas['cv'] = (np.std(y) / mean_y) * 100 if mean_y > 0 else 0

        if np.std(residuos) > 0:
            z_scores = np.abs(stats.zscore(residuos))
        else:
            z_scores = np.zeros(len(residuos))

        self.df['residuo'] = residuos
        self.df['salario_esperado'] = y_pred

        with np.errstate(divide='ignore', invalid='ignore'):
            desv_pct = np.where(y_pred != 0, ((y - y_pred) / y_pred) * 100, 0)
        self.df['desviacion_pct'] = desv_pct

        self.df['es_outlier'] = z_scores > 2
        self.outliers = self.df[self.df['es_outlier']]

        self.df['posicion_salarial'] = pd.cut(
            self.df['desviacion_pct'],
            bins=[-np.inf, -15, -5, 5, 15, np.inf],
            labels=['Muy Bajo', 'Bajo', 'En Rango', 'Alto', 'Muy Alto']
        )

    def analizar_equidad_genero(self):
        """Analisis de brecha salarial por genero."""
        if 'genero' not in self.df.columns:
            self.metricas['brecha_genero'] = None
            return

        df_genero = self.df[self.df['genero'].isin(['M', 'F'])]
        if len(df_genero) == 0:
            self.metricas['brecha_bruta'] = 0
            self.metricas['salario_promedio_m'] = 0
            self.metricas['salario_promedio_f'] = 0
            self.metricas['count_m'] = 0
            self.metricas['count_f'] = 0
            return

        promedios = df_genero.groupby('genero')['total_cash'].mean()

        m_avg = promedios.get('M', 0)
        f_avg = promedios.get('F', 0)

        if m_avg > 0:
            brecha_bruta = ((m_avg - f_avg) / m_avg) * 100
        else:
            brecha_bruta = 0

        self.metricas['brecha_bruta'] = brecha_bruta
        self.metricas['salario_promedio_m'] = m_avg
        self.metricas['salario_promedio_f'] = f_avg
        self.metricas['count_m'] = len(df_genero[df_genero['genero'] == 'M'])
        self.metricas['count_f'] = len(df_genero[df_genero['genero'] == 'F'])

        df_m = df_genero[df_genero['genero'] == 'M']
        df_f = df_genero[df_genero['genero'] == 'F']

        if len(df_m) > 5 and len(df_f) > 5 and 'residuo' in df_genero.columns:
            residuos_m = df_m['residuo'].mean()
            residuos_f = df_f['residuo'].mean()
            self.metricas['brecha_ajustada'] = residuos_m - residuos_f
        else:
            self.metricas['brecha_ajustada'] = None

    def analizar_por_area(self):
        """Analisis segmentado por area/departamento."""
        if 'area' not in self.df.columns:
            self.analisis_areas = None
            return

        resumen = self.df.groupby('area').agg({
            'total_cash': ['mean', 'median', 'std', 'count'],
            'puntos': 'mean',
            'desviacion_pct': 'mean'
        }).round(2)

        resumen.columns = ['Salario_Promedio', 'Salario_Mediana', 'Desv_Std',
                          'Empleados', 'Puntos_Promedio', 'Desviacion_Media']
        resumen = resumen.sort_values('Salario_Promedio', ascending=False)

        self.analisis_areas = resumen

    def calcular_cuartiles(self):
        """Calcula distribucion por cuartiles salariales."""
        if self.df['total_cash'].sum() == 0 or self.df['total_cash'].nunique() < 4:
            self.df['cuartil'] = 'Sin Datos'
            self.metricas['q1'] = 0
            self.metricas['q2'] = 0
            self.metricas['q3'] = 0
            self.metricas['iqr'] = 0
            return

        try:
            self.df['cuartil'] = pd.qcut(
                self.df['total_cash'],
                q=4,
                labels=['Q1 (Bajo)', 'Q2', 'Q3', 'Q4 (Alto)'],
                duplicates='drop'
            )
        except ValueError:
            self.df['cuartil'] = pd.cut(
                self.df['total_cash'],
                bins=4,
                labels=['Q1 (Bajo)', 'Q2', 'Q3', 'Q4 (Alto)']
            )

        self.metricas['q1'] = self.df['total_cash'].quantile(0.25)
        self.metricas['q2'] = self.df['total_cash'].quantile(0.50)
        self.metricas['q3'] = self.df['total_cash'].quantile(0.75)
        self.metricas['iqr'] = self.metricas['q3'] - self.metricas['q1']

    def ejecutar_analisis_completo(self):
        """Ejecuta todos los analisis."""
        self.analizar_equidad_interna()
        self.analizar_equidad_genero()
        self.analizar_por_area()
        self.calcular_cuartiles()

        self.metricas['total_nomina'] = self.df['total_cash'].sum()
        self.metricas['total_empleados'] = len(self.df)
        self.metricas['salario_promedio'] = self.df['total_cash'].mean()
        self.metricas['salario_mediana'] = self.df['total_cash'].median()


# ============================================================================
# FUNCIONES DE VISUALIZACION
# ============================================================================

def crear_grafica_equidad(df, metricas, modelo):
    """Grafica de dispersion salarial con linea de tendencia."""
    if modelo is None:
        return go.Figure().add_annotation(text="Sin datos suficientes", showarrow=False)

    fig = go.Figure()

    if 'genero' in df.columns:
        for genero, color in [('M', '#3498db'), ('F', '#e74c3c')]:
            df_g = df[df['genero'] == genero]
            fig.add_trace(go.Scatter(
                x=df_g['puntos'],
                y=df_g['total_cash'],
                mode='markers',
                name=f'{"Masculino" if genero == "M" else "Femenino"}',
                marker=dict(size=10, color=color, opacity=0.7),
                hovertemplate='<b>%{text}</b><br>Puntos: %{x}<br>Salario: $%{y:,.0f}<extra></extra>',
                text=df_g['puesto'] if 'puesto' in df_g.columns else None
            ))
    else:
        fig.add_trace(go.Scatter(
            x=df['puntos'],
            y=df['total_cash'],
            mode='markers',
            name='Empleados',
            marker=dict(size=10, color='#3498db', opacity=0.7)
        ))

    x_line = np.linspace(df['puntos'].min(), df['puntos'].max(), 100)
    y_line = modelo.predict(x_line.reshape(-1, 1))

    fig.add_trace(go.Scatter(
        x=x_line, y=y_line,
        mode='lines',
        name=f'Tendencia (R2={metricas["r2"]:.2f})',
        line=dict(color='#2ecc71', width=3, dash='dash')
    ))

    fig.add_trace(go.Scatter(
        x=np.concatenate([x_line, x_line[::-1]]),
        y=np.concatenate([y_line + metricas['dispersion'], (y_line - metricas['dispersion'])[::-1]]),
        fill='toself',
        fillcolor='rgba(46, 204, 113, 0.1)',
        line=dict(color='rgba(46, 204, 113, 0)'),
        name='Banda +/- 1 Desv.'
    ))

    fig.update_layout(
        title='Analisis de Equidad Interna: Puntos vs Compensacion Total',
        xaxis_title='Puntos de Valuacion',
        yaxis_title='Compensacion Total Mensual ($)',
        hovermode='closest',
        height=500,
        legend=dict(yanchor="top", y=0.99, xanchor="left", x=0.01)
    )

    return fig


def crear_grafica_genero(df, metricas):
    """Grafica comparativa de genero."""
    fig = make_subplots(
        rows=1, cols=2,
        subplot_titles=('Distribucion Salarial por Genero', 'Comparativa de Promedios'),
        specs=[[{"type": "box"}, {"type": "bar"}]]
    )

    df_genero = df[df['genero'].isin(['M', 'F'])]

    for genero, color in [('M', '#3498db'), ('F', '#e74c3c')]:
        df_g = df_genero[df_genero['genero'] == genero]
        fig.add_trace(
            go.Box(
                y=df_g['total_cash'],
                name='Masculino' if genero == 'M' else 'Femenino',
                marker_color=color,
                boxpoints='outliers'
            ),
            row=1, col=1
        )

    fig.add_trace(
        go.Bar(
            x=['Masculino', 'Femenino'],
            y=[metricas.get('salario_promedio_m', 0), metricas.get('salario_promedio_f', 0)],
            marker_color=['#3498db', '#e74c3c'],
            text=[f"${metricas.get('salario_promedio_m', 0):,.0f}", f"${metricas.get('salario_promedio_f', 0):,.0f}"],
            textposition='outside',
            showlegend=False
        ),
        row=1, col=2
    )

    fig.update_layout(height=400, showlegend=True)
    fig.update_yaxes(title_text="Compensacion Total ($)", row=1, col=1)
    fig.update_yaxes(title_text="Promedio ($)", row=1, col=2)

    return fig


def crear_grafica_areas(analisis_areas):
    """Grafica de analisis por areas."""
    if analisis_areas is None:
        return go.Figure().add_annotation(text="Sin datos de areas", showarrow=False)

    fig = go.Figure()

    fig.add_trace(go.Bar(
        x=analisis_areas.index,
        y=analisis_areas['Salario_Promedio'],
        marker_color=CONFIG["color_primario"],
        text=[f"${v:,.0f}" for v in analisis_areas['Salario_Promedio']],
        textposition='outside',
        name='Salario Promedio'
    ))

    fig.update_layout(
        title='Analisis Salarial por Area',
        yaxis=dict(title='Salario Promedio ($)'),
        height=400
    )

    return fig


def crear_grafica_posicion(df):
    """Grafica de distribucion de posiciones salariales."""
    conteo = df['posicion_salarial'].value_counts()
    colores = {
        'Muy Bajo': '#e74c3c',
        'Bajo': '#f39c12',
        'En Rango': '#2ecc71',
        'Alto': '#3498db',
        'Muy Alto': '#9b59b6',
        'Sin Datos': '#95a5a6'
    }

    fig = go.Figure(data=[go.Pie(
        labels=conteo.index,
        values=conteo.values,
        hole=0.4,
        marker_colors=[colores.get(x, '#95a5a6') for x in conteo.index],
        textinfo='label+percent',
        textposition='outside'
    )])

    fig.update_layout(
        title='Distribucion de Posicion Salarial vs Mercado',
        height=400,
        annotations=[dict(text='Posicion<br>Salarial', x=0.5, y=0.5, font_size=14, showarrow=False)]
    )

    return fig


def crear_grafica_distribucion(df):
    """Histograma de distribucion salarial."""
    fig = go.Figure()

    fig.add_trace(go.Histogram(
        x=df['total_cash'],
        nbinsx=20,
        name='Distribucion',
        marker_color=CONFIG["color_primario"],
        opacity=0.7
    ))

    q1 = df['total_cash'].quantile(0.25)
    q2 = df['total_cash'].quantile(0.50)
    q3 = df['total_cash'].quantile(0.75)

    for q, nombre, color in [(q1, 'Q1', '#e74c3c'), (q2, 'Mediana', '#2ecc71'), (q3, 'Q3', '#3498db')]:
        fig.add_vline(x=q, line_dash="dash", line_color=color,
                     annotation_text=nombre, annotation_position="top")

    fig.update_layout(
        title='Distribucion de Compensacion Total',
        xaxis_title='Compensacion Total ($)',
        yaxis_title='Frecuencia',
        height=400
    )

    return fig


# ============================================================================
# GENERADOR DE PDF
# ============================================================================

class PDFInformeEjecutivo(FPDF):
    """Generador de PDF profesional."""

    def __init__(self):
        super().__init__()
        self.add_page()
        self.set_auto_page_break(auto=True, margin=15)

    def header(self):
        self.set_font('Helvetica', 'B', 12)
        self.set_text_color(102, 126, 234)
        self.cell(0, 10, CONFIG["nombre_app"], 0, 1, 'R')
        self.ln(5)

    def footer(self):
        self.set_y(-15)
        self.set_font('Helvetica', 'I', 8)
        self.set_text_color(128, 128, 128)
        self.cell(0, 10, f'Pagina {self.page_no()} | {CONFIG["empresa"]}', 0, 0, 'C')

    def titulo_principal(self, texto):
        self.set_font('Helvetica', 'B', 20)
        self.set_text_color(51, 51, 51)
        self.cell(0, 15, texto, 0, 1, 'C')
        self.ln(5)

    def subtitulo(self, texto):
        self.set_font('Helvetica', 'B', 14)
        self.set_text_color(102, 126, 234)
        self.cell(0, 10, texto, 0, 1, 'L')
        self.ln(2)

    def seccion(self, texto):
        self.set_font('Helvetica', 'B', 12)
        self.set_text_color(51, 51, 51)
        self.cell(0, 8, texto, 0, 1, 'L')

    def parrafo(self, texto):
        self.set_font('Helvetica', '', 10)
        self.set_text_color(68, 68, 68)
        self.multi_cell(0, 6, texto)
        self.ln(3)

    def metrica(self, label, valor, estado=""):
        self.set_font('Helvetica', 'B', 10)
        self.set_text_color(51, 51, 51)
        self.cell(60, 7, label + ":", 0, 0)
        self.set_font('Helvetica', '', 10)
        self.cell(50, 7, str(valor), 0, 0)
        if estado:
            if "EXCELENTE" in estado or "Equitativo" in estado:
                self.set_text_color(40, 167, 69)
            elif "CRITICO" in estado or "Significativo" in estado:
                self.set_text_color(220, 53, 69)
            else:
                self.set_text_color(255, 193, 7)
            self.set_font('Helvetica', 'B', 10)
            self.cell(0, 7, estado, 0, 1)
        else:
            self.ln()
        self.set_text_color(68, 68, 68)

    def tabla_simple(self, headers, datos):
        self.set_font('Helvetica', 'B', 9)
        self.set_fill_color(102, 126, 234)
        self.set_text_color(255, 255, 255)

        col_width = (self.w - 20) / len(headers)
        for h in headers:
            self.cell(col_width, 8, h, 1, 0, 'C', True)
        self.ln()

        self.set_font('Helvetica', '', 9)
        self.set_text_color(68, 68, 68)
        fill = False
        for fila in datos:
            if fill:
                self.set_fill_color(245, 245, 245)
            else:
                self.set_fill_color(255, 255, 255)
            for celda in fila:
                self.cell(col_width, 7, str(celda)[:20], 1, 0, 'C', True)
            self.ln()
            fill = not fill
        self.ln(5)

    def alerta(self, texto, tipo="info"):
        if tipo == "warning":
            self.set_fill_color(255, 243, 205)
            self.set_text_color(133, 100, 4)
        elif tipo == "danger":
            self.set_fill_color(248, 215, 218)
            self.set_text_color(114, 28, 36)
        else:
            self.set_fill_color(209, 236, 241)
            self.set_text_color(12, 84, 96)

        self.set_font('Helvetica', '', 10)
        self.multi_cell(0, 7, texto, 0, 'L', True)
        self.ln(5)
        self.set_text_color(68, 68, 68)

    def linea_separadora(self):
        self.set_draw_color(200, 200, 200)
        self.line(10, self.get_y(), self.w - 10, self.get_y())
        self.ln(5)


def generar_pdf_informe(analista, nombre_empresa=""):
    """Genera el informe ejecutivo en formato PDF."""
    m = analista.metricas

    pdf = PDFInformeEjecutivo()

    pdf.titulo_principal("INFORME EJECUTIVO")
    pdf.set_font('Helvetica', 'B', 16)
    pdf.set_text_color(102, 126, 234)
    pdf.cell(0, 10, "Diagnostico de Compensaciones Salariales", 0, 1, 'C')
    pdf.ln(10)

    pdf.set_font('Helvetica', '', 12)
    pdf.set_text_color(68, 68, 68)
    pdf.cell(0, 8, f"Empresa: {nombre_empresa if nombre_empresa else 'Analisis General'}", 0, 1, 'C')
    pdf.cell(0, 8, f"Fecha: {datetime.now().strftime('%d/%m/%Y')}", 0, 1, 'C')
    pdf.cell(0, 8, f"Empleados analizados: {m['total_empleados']}", 0, 1, 'C')

    pdf.ln(15)
    pdf.linea_separadora()

    pdf.subtitulo("1. RESUMEN EJECUTIVO")

    r2 = m['r2']
    if r2 > 0.85:
        estado = "EXCELENTE"
        desc = "Estructura salarial altamente consistente"
    elif r2 > 0.65:
        estado = "ACEPTABLE"
        desc = "Estructura definida con oportunidades de mejora"
    else:
        estado = "CRITICO"
        desc = "Requiere atencion urgente"

    pdf.parrafo(f"Este informe presenta el analisis integral de compensaciones realizado sobre {m['total_empleados']} empleados, con una nomina mensual total de ${m['total_nomina']:,.2f}.")

    pdf.ln(5)
    pdf.seccion("Indicadores Clave:")
    pdf.metrica("Equidad Interna (R2)", f"{r2:.1%}", estado)
    pdf.metrica("Brecha de Genero", f"{m.get('brecha_bruta', 0):.1f}%",
                "Equitativo" if abs(m.get('brecha_bruta', 0)) < 5 else "Requiere atencion")
    pdf.metrica("Nomina Mensual Total", f"${m['total_nomina']:,.0f}")
    pdf.metrica("Salario Promedio", f"${m['salario_promedio']:,.0f}")

    pdf.ln(5)
    pdf.linea_separadora()

    pdf.subtitulo("2. ANALISIS DE EQUIDAD INTERNA")
    pdf.seccion(f"Estado: {estado}")
    pdf.parrafo(desc)
    pdf.parrafo(f"El coeficiente R2 = {r2:.1%} indica que los puntos de valuacion explican el {r2*100:.0f}% de la variacion salarial.")

    pdf.linea_separadora()

    pdf.subtitulo("3. ANALISIS DE EQUIDAD DE GENERO")
    if m.get('count_m', 0) > 0 and m.get('count_f', 0) > 0:
        brecha = m.get('brecha_bruta', 0)
        pdf.tabla_simple(
            ['Genero', 'Empleados', 'Salario Promedio'],
            [
                ['Masculino', str(m['count_m']), f"${m['salario_promedio_m']:,.0f}"],
                ['Femenino', str(m['count_f']), f"${m['salario_promedio_f']:,.0f}"]
            ]
        )
        pdf.metrica("Brecha Salarial", f"{brecha:.1f}%",
                   "Equitativo" if abs(brecha) < 5 else "Significativo")

    pdf.linea_separadora()

    pdf.subtitulo("4. CONCLUSIONES")
    pdf.parrafo("CORTO PLAZO: Revisar casos atipicos identificados")
    pdf.parrafo("MEDIANO PLAZO: Desarrollar tabuladores salariales")
    pdf.parrafo("LARGO PLAZO: Sistema de monitoreo continuo")

    return bytes(pdf.output())


# ============================================================================
# APLICACION PRINCIPAL
# ============================================================================

def mostrar_bienvenida():
    """Muestra la pagina de bienvenida."""
    st.markdown(f"""
    <div class="main-header">
        <h1>{CONFIG["nombre_app"]}</h1>
        <p>{CONFIG["subtitulo"]}</p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("""
        <div class="feature-box">
        <h4>Equidad Interna</h4>
        <p>Analiza la relacion entre responsabilidad y compensacion usando regresion estadistica.</p>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="feature-box">
        <h4>Equidad de Genero</h4>
        <p>Detecta brechas salariales entre generos y genera recomendaciones.</p>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown("""
        <div class="feature-box">
        <h4>Informes PDF</h4>
        <p>Genera informes ejecutivos profesionales listos para presentar.</p>
        </div>
        """, unsafe_allow_html=True)


def main():
    """Aplicacion principal."""

    if 'analista' not in st.session_state:
        st.session_state.analista = None
    if 'datos_cargados' not in st.session_state:
        st.session_state.datos_cargados = False

    with st.sidebar:
        st.image("https://via.placeholder.com/200x60?text=Tu+Logo", width=200)
        st.markdown("---")

        nombre_empresa = st.text_input("Nombre de la Empresa", "Mi Empresa")

        st.subheader("Cargar Datos")

        archivo = st.file_uploader(
            "Subir archivo Excel o CSV",
            type=['xlsx', 'xls', 'csv'],
            help="Columnas: Puesto, Area, Genero, Salario"
        )

        col1, col2 = st.columns(2)
        with col1:
            if st.button("Cargar", disabled=archivo is None, use_container_width=True):
                analista = AnalistaCompensaciones()
                exito, msg = analista.cargar_datos(archivo)
                if exito:
                    if hasattr(analista, 'error_datos') and analista.error_datos:
                        st.error(analista.error_datos)
                        st.warning("Columnas detectadas:")
                        st.code(", ".join(analista.columnas_originales))
                    else:
                        analista.ejecutar_analisis_completo()
                        st.session_state.analista = analista
                        st.session_state.datos_cargados = True
                        st.success(msg)
                else:
                    st.error(msg)

        with col2:
            if st.button("Demo", use_container_width=True):
                analista = AnalistaCompensaciones()
                analista.generar_datos_demo()
                analista.ejecutar_analisis_completo()
                st.session_state.analista = analista
                st.session_state.datos_cargados = True
                st.success("Datos demo cargados")

        if st.session_state.datos_cargados:
            st.markdown("---")
            seccion = st.radio(
                "Navegacion:",
                ["Dashboard", "Equidad de Genero", "Por Area", "Outliers", "Informe", "Datos"]
            )
        else:
            seccion = None

        st.markdown("---")
        if CONFIG["mostrar_creditos"]:
            st.caption(f"v{CONFIG['version']} | {CONFIG['empresa']}")

    # Contenido principal
    if not st.session_state.datos_cargados:
        mostrar_bienvenida()

        with st.expander("Formato de datos esperado"):
            st.markdown("""
            | Columna | Descripcion | Ejemplo |
            |---------|-------------|---------|
            | Puesto | Nombre del cargo | Gerente de Ventas |
            | Area | Departamento | Comercial |
            | Genero | M o F | M |
            | Salario | Sueldo mensual | 45000 |
            | Puntos | Valuacion (opcional) | 450 |
            """)
        return

    analista = st.session_state.analista
    m = analista.metricas

    if seccion == "Dashboard":
        st.title("Dashboard de Compensaciones")

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            r2_emoji = "✅" if m['r2'] > 0.85 else "⚠️" if m['r2'] > 0.65 else "❌"
            st.metric("Equidad Interna (R2)", f"{m['r2']:.1%}")
            st.caption(f"{r2_emoji} {'Excelente' if m['r2'] > 0.85 else 'Aceptable' if m['r2'] > 0.65 else 'Critico'}")

        with col2:
            brecha = m.get('brecha_bruta', 0)
            brecha_emoji = "✅" if abs(brecha) < 5 else "⚠️" if abs(brecha) < 10 else "❌"
            st.metric("Brecha de Genero", f"{brecha:.1f}%")
            st.caption(f"{brecha_emoji} {'Equitativo' if abs(brecha) < 5 else 'Moderado' if abs(brecha) < 10 else 'Significativo'}")

        with col3:
            st.metric("Nomina Mensual", f"${m['total_nomina']:,.0f}")
            st.caption(f"{m['total_empleados']} empleados")

        with col4:
            st.metric("Precio por Punto", f"${m['pendiente']:.2f}")

        st.plotly_chart(crear_grafica_equidad(analista.df, m, analista.modelo), use_container_width=True)

        col1, col2 = st.columns(2)
        with col1:
            st.plotly_chart(crear_grafica_posicion(analista.df), use_container_width=True)
        with col2:
            st.plotly_chart(crear_grafica_distribucion(analista.df), use_container_width=True)

    elif seccion == "Equidad de Genero":
        st.title("Analisis de Equidad de Genero")

        if m.get('count_m', 0) > 0 and m.get('count_f', 0) > 0:
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Empleados M", m['count_m'])
                st.metric("Promedio M", f"${m['salario_promedio_m']:,.0f}")
            with col2:
                st.metric("Empleadas F", m['count_f'])
                st.metric("Promedio F", f"${m['salario_promedio_f']:,.0f}")
            with col3:
                st.metric("Brecha", f"{m['brecha_bruta']:.1f}%")

            st.plotly_chart(crear_grafica_genero(analista.df, m), use_container_width=True)
        else:
            st.info("No hay datos de genero disponibles")

    elif seccion == "Por Area":
        st.title("Analisis por Area")
        if analista.analisis_areas is not None:
            st.dataframe(analista.analisis_areas, use_container_width=True)
            st.plotly_chart(crear_grafica_areas(analista.analisis_areas), use_container_width=True)
        else:
            st.info("No hay datos de areas")

    elif seccion == "Outliers":
        st.title("Casos Atipicos")
        if analista.outliers is not None and len(analista.outliers) > 0:
            st.warning(f"Se detectaron {len(analista.outliers)} casos atipicos")
            cols = [c for c in ['puesto', 'area', 'total_cash', 'salario_esperado', 'desviacion_pct'] if c in analista.outliers.columns]
            st.dataframe(analista.outliers[cols], use_container_width=True)
        else:
            st.success("No se detectaron casos atipicos")

    elif seccion == "Informe":
        st.title("Informe Ejecutivo")

        col1, col2 = st.columns(2)
        with col1:
            try:
                pdf_bytes = generar_pdf_informe(analista, nombre_empresa)
                st.download_button(
                    "Descargar PDF",
                    data=pdf_bytes,
                    file_name=f"informe_{datetime.now().strftime('%Y%m%d')}.pdf",
                    mime="application/pdf",
                    use_container_width=True
                )
            except Exception as e:
                st.error(f"Error: {e}")

        # Resumen en pantalla
        st.subheader("Resumen")
        st.write(f"**Empleados:** {m['total_empleados']}")
        st.write(f"**Nomina Total:** ${m['total_nomina']:,.0f}")
        st.write(f"**Equidad (R2):** {m['r2']:.1%}")
        st.write(f"**Brecha Genero:** {m.get('brecha_bruta', 0):.1f}%")

    elif seccion == "Datos":
        st.title("Datos del Analisis")
        cols = [c for c in ['puesto', 'area', 'genero', 'puntos', 'salario_base', 'total_cash', 'posicion_salarial'] if c in analista.df.columns]
        st.dataframe(analista.df[cols], use_container_width=True)

        output = BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            analista.df.to_excel(writer, index=False)
        st.download_button(
            "Descargar Excel",
            data=output.getvalue(),
            file_name=f"datos_{datetime.now().strftime('%Y%m%d')}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )


if __name__ == "__main__":
    main()
