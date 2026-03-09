import pandas as pd
import numpy as np

# Load data
df = pd.read_csv('Respuestas.csv')

# --- DATA CLEANING & NORMALIZATION ---
# 1. Strip whitespace from text columns
text_cols = df.select_dtypes(include=['object']).columns
for col in text_cols:
    df[col] = df[col].astype(str).str.strip()

# 2. Identify skill columns for filtering
skills = [
    'Diseño Gráfico',
    'Edición Multimedia',
    'Redacción y Creación de contenido',
    'Programación',
    'Robótica / Electrónica',
    'Bases de datos',
    'Análisis de Datos',
    'Inteligencia Artificial y Machine Learning'
]

# 3. Handle fake/empty responses
# Drop rows where all numerical skill self-assessments are literally empty or 0 and the person didn't explain their challenges (likely someone just clicking through)
challenges_col = next(c for c in df.columns if "mayores desafíos" in c.lower() or "desafíos" in c.lower())
df['challenge_length'] = df[challenges_col].apply(lambda x: len(str(x)) if not pd.isna(x) and str(x).lower() not in ['nan', 'ninguno', 'nada', '-'] else 0)

# We drop rows with 0 in all technical skills AND very short/empty challenge answers
df[skills] = df[skills].apply(pd.to_numeric, errors='coerce').fillna(0)
df['total_skill_score'] = df[skills].sum(axis=1)

initial_len = len(df)
df = df[~((df['total_skill_score'] == 0) & (df['challenge_length'] < 10))]
print(f"Data cleaned. Removed {initial_len - len(df)} empty/fake responses. Remaining: {len(df)}")


# Helper functions from previous script
def clean_int(val):
    try:
        if pd.isna(val) or val == '': return 0
        return int(float(str(val).strip()))
    except:
        return 0

def classify_profile(carrera):
    if pd.isna(carrera): return 'No-STEM'
    c = str(carrera).lower()
    stem_keywords = ['ing', 'sistem', 'computac', 'telecomunicac', 'electr', 'matemátic', 'físic', 'químic', 'biolog', 'informátic', 'zootecni', 'geofísic', 'forestal', 'civil', 'arquitectura', 'ciencia']
    return 'STEM' if any(k in c for k in stem_keywords) else 'No-STEM'

def has_execution(row):
    proj = str(row.get('¿Alguna vez has desarrollado un proyecto personal relacionado con tecnología, ciencia o innovación?', '')).lower()
    hack = str(row.get('¿Has participado en ferias científicas, olimpiadas de matemáticas/física, hackathons, concursos de innovación u otros similares?', '')).lower()
    return ('sí' in proj or 'si' in proj or 'sí' in hack or 'si' in hack)

# Apply basic cleans
df['Perfil_Academico'] = df['Carrera / Área Técnica / Grado'].apply(classify_profile)
df['Int_Tech'] = df['Tecnología (Programación, Redes, Ciberseguridad, IA, etc.)'].apply(clean_int)
df['Int_Emp'] = df['Emprendimiento / Innovación / Creación de Proyectos:'].apply(clean_int)
df['Alto_Interes'] = (df['Int_Tech'] >= 4) | (df['Int_Emp'] >= 4)
df['Ejecucion'] = df.apply(has_execution, axis=1)

df['Score_DG'] = df['Diseño Gráfico'].apply(clean_int)
df['Score_EM'] = df['Edición Multimedia'].apply(clean_int)
df['Score_RC'] = df['Redacción y Creación de contenido'].apply(clean_int)
df['Score_Prog'] = df['Programación'].apply(clean_int)
df['Score_Rob'] = df['Robótica / Electrónica'].apply(clean_int)
df['Score_BD'] = df['Bases de datos'].apply(clean_int)
df['Score_AD'] = df['Análisis de Datos'].apply(clean_int)

df['is_consumer'] = (df['Score_DG'] >= 4) | (df['Score_EM'] >= 4) | (df['Score_RC'] >= 4)
df['is_creator'] = (df['Score_Prog'] >= 4) | (df['Score_Rob'] >= 4) | (df['Score_BD'] >= 4) | (df['Score_AD'] >= 4)

def uses_ai(row):
    score = clean_int(row.get('Inteligencia Artificial y Machine Learning', '0'))
    text = str(row.get('Herramientas de Inteligencia Artificial y Machine Learning que usas', '')).lower()
    valid_ai_words = ["chatgpt", "gemini", "copilot", "claude", "ia", "ai", "midjourney", "deepseek"]
    has_text = any(w in text for w in valid_ai_words)
    return score > 0 or has_text
df['uses_ai'] = df.apply(uses_ai, axis=1)

# --- NEW ANALYSES ---

# 1. Hardware Gap
def classify_hardware(hw_str):
    hw_str = str(hw_str).lower()
    if pd.isna(hw_str) or hw_str == 'nan' or 'ninguno' in hw_str or 'nada' in hw_str: return 'Sin Equipo Propio'
    if 'pc' in hw_str or 'laptop' in hw_str or 'computadora' in hw_str or 'windows' in hw_str or 'mac' in hw_str: return 'PC / Laptop'
    if 'móvil' in hw_str or 'movil' in hw_str or 'celular' in hw_str or 'tablet' in hw_str or 'teléfono' in hw_str or 'telefono' in hw_str: return 'Dispositivo Móvil'
    return 'Otro'

# The actual column name
hw_col = next(c for c in df.columns if "Equipo o software que usas" in c)
df['Device_Category'] = df[hw_col].apply(classify_hardware)

print("\n--- HARDWARE GAP ---")
hw_dist = df['Device_Category'].value_counts()
print("Distribución de Hardware:")
print(hw_dist)
print("\nRelación Hardware -> Ejecución:")
print(df.groupby('Device_Category')['Ejecucion'].mean() * 100)

# 2. Arquetipos
def get_archetype(row):
    if row['Ejecucion'] and row['is_creator']: return 'Creador Resiliente'
    if row['Alto_Interes'] and not row['Ejecucion']: return 'Visionario Bloqueado'
    if row['is_consumer'] and not row['is_creator']: return 'Consumidor Ágil'
    return 'Usuario Promedio/Desconectado'

df['Arquetipo'] = df.apply(get_archetype, axis=1)

print("\n--- DISTRIBUCIÓN DE ARQUETIPOS ---")
arq_dist = df['Arquetipo'].value_counts()
print(arq_dist)
print(arq_dist / len(df) * 100)

# 3. NLP Desafíos
challenges_col = next(c for c in df.columns if "mayores desafíos" in c.lower() or "desafíos" in c.lower())

def categorize_challenge(text):
    text = str(text).lower()
    cats = []
    if any(w in text for w in ['recurso', 'econ', 'dinero', 'apoyo', 'financ', 'pobreza', 'equipo', 'computadora', 'internet', 'acces']): cats.append('Brecha Económica/Accesibilidad')
    if any(w in text for w in ['interés', 'interes', 'motivacion', 'motivación', 'pereza', 'miedo', 'actitud', 'conformismo', 'desinterés', 'desinteres', 'gana', 'deseo']): cats.append('Brecha Cultural/Motivación')
    if any(w in text for w in ['educación', 'educacion', 'oportunidad', 'capacitación', 'capacitacion', 'enseñanza', 'colegio', 'taller', 'información', 'informacion', 'conocimiento', 'aprender', 'ignorancia']): cats.append('Brecha Educativa/Metodológica')
    if not cats: cats.append('Otros/No Específica')
    return cats

all_cats = []
for t in df[challenges_col]:
    all_cats.extend(categorize_challenge(t))

from collections import Counter
cat_counts = Counter(all_cats)

print("\n--- ANÁLISIS CUALITATIVO DE DESAFÍOS ---")
for k, v in cat_counts.most_common():
    print(f"{k}: {v} menciones ({v/len(df)*100:.1f}%)")

# Export for charts
df.to_csv('processed_deep_dive.csv', index=False)
