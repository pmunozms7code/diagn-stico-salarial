# Diagnostico Salarial Pro

Sistema de analisis integral de compensaciones y equidad salarial.

## Despliegue en Streamlit Cloud (GRATIS)

### Paso 1: Crear cuenta en GitHub
1. Ve a https://github.com y crea una cuenta
2. Crea un nuevo repositorio llamado `diagnostico-salarial`

### Paso 2: Subir el codigo
```bash
# En la carpeta DiagnosticoSalarial
git init
git add .
git commit -m "Primera version"
git branch -M main
git remote add origin https://github.com/TU_USUARIO/diagnostico-salarial.git
git push -u origin main
```

### Paso 3: Desplegar en Streamlit Cloud
1. Ve a https://share.streamlit.io
2. Inicia sesion con tu cuenta de GitHub
3. Click en "New app"
4. Selecciona tu repositorio `diagnostico-salarial`
5. En "Main file path" escribe: `app.py`
6. Click en "Deploy"

Tu aplicacion estara disponible en:
`https://TU_USUARIO-diagnostico-salarial-app-XXXXX.streamlit.app`

## Personalizacion

Edita la seccion CONFIG en `app.py` para cambiar:
- Nombre de la aplicacion
- Nombre de tu empresa
- Colores
- Email de soporte

```python
CONFIG = {
    "nombre_app": "Tu Nombre de App",
    "empresa": "Tu Empresa",
    "color_primario": "#667eea",
    ...
}
```

## Modelo de Negocio Sugerido

### Opcion 1: SaaS (Software as a Service)
- Cobra suscripcion mensual por acceso
- $50-200 USD/mes por empresa
- Usa Streamlit Cloud + autenticacion

### Opcion 2: Licencia por Uso
- Cobra por cada analisis realizado
- $100-500 USD por diagnostico
- Incluye informe PDF personalizado

### Opcion 3: Consultoria + Herramienta
- Ofrece servicio de consultoria
- La herramienta es parte del paquete
- $2,000-10,000 USD por proyecto

## Funcionalidades

- Analisis de equidad interna (R2)
- Deteccion de brecha de genero
- Analisis por area/departamento
- Deteccion de casos atipicos (outliers)
- Generacion de informe PDF ejecutivo
- Exportacion de datos a Excel
