import streamlit as st
import pandas as pd
import altair as alt


# 1. Cargar datos
@st.cache_data
def load_data():
    df = pd.read_csv('Employee_data.csv')

    # Asegurarse de que las fechas se lean como fecha:
    df['birth_date'] = pd.to_datetime(df['birth_date'], dayfirst=True, errors='coerce')
    df['hiring_date'] = pd.to_datetime(df['hiring_date'], dayfirst=True, errors='coerce')
    df['last_performance_date'] = pd.to_datetime(df['last_performance_date'], dayfirst=True, errors='coerce')

    # 2. Filtrar columnas solo solicitadas
    columnas = [
        'name_employee',        # Nombre del empleado
        'birth_date',           # Fecha de nacimiento
        'age',                  # Edad
        'gender',               # Género
        'marital_status',       # Estado civil
        'hiring_date',          # Fecha de contratación
        'position',             # Puesto
        'salary',               # Salario
        'performance_score',    # Puntaje de desempeño
        'last_performance_date',# Fecha última revisión
        'average_work_hours',   # Promedio de horas mensuales
        'satisfaction_level',   # Nivel de satisfacción
        'absences'              # Ausencias
    ]

    df = df[columnas]
    return df

df = load_data()



# -------------------------------------------------------------------
# CONFIGURACIÓN INICIAL DE LA PÁGINA
# -------------------------------------------------------------------
st.set_page_config(
    page_title='Socialize your knowledge',
    page_icon='🐺',
    layout='wide'
)


col1, col2 = st.columns([1, 4])

   
# -------------------------------------------------------------------
# DESPLIEGUE TÍTULO Y DESCRIPCIÓN
# -------------------------------------------------------------------
with col2:
    st.title('Panel de Gestión de Empleados')
    st.write(
        '''
        Esta aplicación web ha sido desarrollada para apoyar a la Gerencia de Socialize your knowledge
    en la publicación y consulta del análisis de desempeño de los colaboradores. Su propósito es
    ofrecer un espacio práctico, intuitivo y accesible donde cada empleado pueda visualizar sus
    indicadores clave (KPI’s), conocer sus fortalezas y detectar áreas de oportunidad.

    Mediante gráficos interactivos y métricas relevantes, el sistema facilita la comprensión del
    rendimiento individual y colectivo, permitiendo impulsar la mejora continua, aumentar la
    productividad y fortalecer la calidad de los servicios ofrecidos por la organización.
        '''
    )

# -------------------------------------------------------------------
# DESPLIEGUE DEL LOGOTIPO
# -------------------------------------------------------------------
with col1:
    st.image('Logo_blanco.png', width=180) 

    
st.markdown('---')

# -------------------------------------------------------------------
# CONTROLES DE FILTRO
# -------------------------------------------------------------------
st.subheader('Filtros de empleados')

col_f1, col_f2, col_f3 = st.columns(3)

# 1) Control para seleccionar el género del empleado
with col_f1:
    generos = ['Todos'] + sorted(df['gender'].dropna().unique().tolist())
    genero_sel = st.selectbox('Selecciona género:', generos)

# 2) Control para seleccionar rango de puntaje de desempeño
with col_f2:
    min_perf = int(df['performance_score'].min())
    max_perf = int(df['performance_score'].max())
    rango_perf = st.slider(
        'Rango de puntaje de desempeño:',
        min_value=min_perf,
        max_value=max_perf,
        value=(min_perf, max_perf),
        step=1
    )

# 3) Control para seleccionar estado civil del empleado
with col_f3:
    estados_civiles = ['Todos'] + sorted(df['marital_status'].dropna().unique().tolist())
    edo_civil_sel = st.selectbox('Selecciona estado civil:', estados_civiles)

# Aplicar filtros
df_filtrado = df.copy()

if genero_sel != 'Todos':
    df_filtrado = df_filtrado[df_filtrado['gender'] == genero_sel]

df_filtrado = df_filtrado[
    (df_filtrado['performance_score'] >= rango_perf[0]) &
    (df_filtrado['performance_score'] <= rango_perf[1])
]

if edo_civil_sel != 'Todos':
    df_filtrado = df_filtrado[df_filtrado['marital_status'] == edo_civil_sel]

st.markdown('---')

# -------------------------------------------------------------------
# TABLA DE DATOS FILTRADOS
# -------------------------------------------------------------------
st.subheader('Datos del personal (según filtros seleccionados)')
st.dataframe(df_filtrado, use_container_width=True)

st.markdown('---')

# -------------------------------------------------------------------
# MÉTRICAS RESUMEN
# -------------------------------------------------------------------
st.subheader('Resumen general de los empleados filtrados')

colA, colB, colC = st.columns(3)

with colA:
    st.metric('Total de empleados', len(df_filtrado))

with colB:
    st.metric('Salario promedio', f"${df_filtrado['salary'].mean():,.2f}")

with colC:
    st.metric('Satisfacción promedio', round(df_filtrado['satisfaction_level'].mean(), 2))

st.markdown('---')

# -------------------------------------------------------------------
# GRÁFICOS
# -------------------------------------------------------------------
st.subheader('Análisis gráfico')

# 4) Distribución de puntajes de desempeño
st.markdown('### Distribución de los puntajes de desempeño')
chart_desempeno = (
    alt.Chart(df_filtrado)
    .mark_bar()
    .encode(
        x=alt.X('performance_score:O', title='Puntaje de desempeño'),
        y=alt.Y('count():Q', title='Número de empleados'),
        tooltip=['performance_score', 'count()']
    )
    .properties(height=300)
)
st.altair_chart(chart_desempeno, use_container_width=True)

# 5) Promedio de horas trabajadas por género
st.markdown('### Promedio de horas mensuales trabajadas por género')
if df_filtrado['gender'].notna().sum() > 0:
    chart_horas_genero = (
        alt.Chart(df_filtrado)
        .mark_bar()
        .encode(
            x=alt.X('gender:N', title='Género'),
            y=alt.Y('mean(average_work_hours):Q', title='Promedio de horas mensuales'),
            tooltip=['gender', 'mean(average_work_hours)']
        )
        .properties(height=300)
    )
    st.altair_chart(chart_horas_genero, use_container_width=True)
else:
    st.info('No hay datos de género disponibles con los filtros seleccionados.')

# 6) Edad vs salario
st.markdown('### Relación entre edad y salario')
if df_filtrado[['age', 'salary']].dropna().shape[0] > 0:
    chart_edad_salario = (
        alt.Chart(df_filtrado)
        .mark_circle(size=60, opacity=0.7)
        .encode(
            x=alt.X('age:Q', title='Edad'),
            y=alt.Y('salary:Q', title='Salario'),
            tooltip=['name_employee', 'age', 'salary', 'position']
        )
        .properties(height=300)
    )
    st.altair_chart(chart_edad_salario, use_container_width=True)
else:
    st.info('No hay datos suficientes de edad y salario para mostrar el gráfico.')

# 7) Promedio de horas trabajadas vs puntaje de desempeño
st.markdown('### Relación entre promedio de horas trabajadas y puntaje de desempeño')
if df_filtrado[['average_work_hours', 'performance_score']].dropna().shape[0] > 0:
    chart_horas_desempeno = (
        alt.Chart(df_filtrado)
        .mark_circle(size=60, opacity=0.7)
        .encode(
            x=alt.X('average_work_hours:Q', title='Promedio de horas mensuales trabajadas'),
            y=alt.Y('performance_score:Q', title='Puntaje de desempeño'),
            tooltip=['name_employee', 'average_work_hours', 'performance_score']
        )
        .properties(height=300)
    )
    st.altair_chart(chart_horas_desempeno, use_container_width=True)
else:
    st.info('No hay datos suficientes de horas trabajadas y desempeño para mostrar el gráfico.')

st.markdown('---')

# -------------------------------------------------------------------
# 8) CONCLUSIÓN DEL ANÁLISIS
# -------------------------------------------------------------------
st.subheader('Conclusión del análisis')

if len(df_filtrado) > 0:
    avg_perf = df_filtrado['performance_score'].mean()
    avg_hours = df_filtrado['average_work_hours'].mean()
    avg_salary = df_filtrado['salary'].mean()

    st.write(
        f'''
        A partir de los filtros aplicados, se observa que el grupo de empleados seleccionado 
        tiene un **puntaje de desempeño promedio de {avg_perf:.2f}**, con un 
        **promedio de horas mensuales trabajadas de {avg_hours:.1f}** y un 
        **salario promedio de ${avg_salary:,.2f}**.

        La distribución de los puntajes de desempeño permite identificar si existe concentración 
        en calificaciones altas o bajas, mientras que la gráfica de edad versus salario ofrece 
        una idea de cómo se retribuye la experiencia. Asimismo, la relación entre horas trabajadas 
        y desempeño ayuda a detectar si el incremento en carga laboral se traduce en un mejor rendimiento 
        o si podría estar asociado a posibles riesgos de desgaste.

        Estos resultados pueden servir como base para revisar políticas de compensación, 
        planes de capacitación y estrategias de bienestar laboral orientadas a equilibrar 
        el desempeño, la carga de trabajo y la satisfacción de los empleados.
        '''
    )
else:
    st.info('No hay empleados con los filtros seleccionados. Ajusta los criterios para ver una conclusión.')