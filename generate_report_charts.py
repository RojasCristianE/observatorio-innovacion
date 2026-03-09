import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# Set style
plt.style.use('bmh')

# Load data
df = pd.read_csv('Respuestas.csv')

# 1. Feature Engineering: Perfil_Academico
def classify_profile(carrera):
    if pd.isna(carrera):
        return 'No-STEM'
    c = str(carrera).lower()
    stem_keywords = ['ing', 'sistem', 'computac', 'telecomunicac', 'electr', 'matemátic', 'físic', 'químic', 'biolog', 'informátic', 'zootecni', 'geofísic', 'forestal', 'civil', 'arquitectura', 'ciencia']
    if any(k in c for k in stem_keywords):
        return 'STEM'
    return 'No-STEM'

df['Perfil_Academico'] = df['Carrera / Área Técnica / Grado'].apply(classify_profile)

# Define Alto Interes
def clean_int(val):
    try:
        if pd.isna(val) or val == '': return 0
        return int(float(str(val).strip()))
    except:
        return 0

df['Int_Tech'] = df['Tecnología (Programación, Redes, Ciberseguridad, IA, etc.)'].apply(clean_int)
df['Int_Emp'] = df['Emprendimiento / Innovación / Creación de Proyectos:'].apply(clean_int)
df['Alto_Interes'] = (df['Int_Tech'] >= 4) | (df['Int_Emp'] >= 4)

# Define Execution (Project or Hackathon)
def has_execution(row):
    proj = str(row.get('¿Alguna vez has desarrollado un proyecto personal relacionado con tecnología, ciencia o innovación?', '')).lower()
    hack = str(row.get('¿Has participado en ferias científicas, olimpiadas de matemáticas/física, hackathons, concursos de innovación u otros similares?', '')).lower()
    return ('sí' in proj or 'si' in proj or 'sí' in hack or 'si' in hack)

df['Ejecucion'] = df.apply(has_execution, axis=1)

# Frustration Funnel Data
frust_data = df.groupby('Perfil_Academico').agg(
    Total=('Alto_Interes', 'size'),
    Alto_Interes=('Alto_Interes', 'sum'),
    Ejecucion=('Ejecucion', lambda x: x[df.loc[x.index, 'Alto_Interes']].sum()) # Ejecución DENTRO de los que tienen Alto Interés
).reset_index()

frust_data['% Alto Interés'] = (frust_data['Alto_Interes'] / frust_data['Total']) * 100
frust_data['% Ejecución (del Alto Interés)'] = (frust_data['Ejecucion'] / frust_data['Alto_Interes']) * 100

print("--- Frustration Funnel ---")
print(frust_data)

# Chart 1: Frustration Funnel
fig, ax = plt.subplots(figsize=(8, 6))
x = np.arange(len(frust_data['Perfil_Academico']))
width = 0.35

ax.bar(x - width/2, frust_data['% Alto Interés'], width, label='Alto Interés (%)', color='#3498db')
ax.bar(x + width/2, frust_data['% Ejecución (del Alto Interés)'], width, label='Ejecución (%)', color='#e74c3c')

ax.set_ylabel('Porcentaje (%)')
ax.set_title('El Embudo de la Frustración por Perfil Académico', fontsize=14)
ax.set_xticks(x)
ax.set_xticklabels(frust_data['Perfil_Academico'])
ax.legend()
for i in range(len(x)):
    ax.text(x[i] - width/2, frust_data['% Alto Interés'].iloc[i] + 1, f"{frust_data['% Alto Interés'].iloc[i]:.1f}%", ha='center')
    ax.text(x[i] + width/2, frust_data['% Ejecución (del Alto Interés)'].iloc[i] + 1, f"{frust_data['% Ejecución (del Alto Interés)'].iloc[i]:.1f}%", ha='center')

plt.tight_layout()
plt.savefig('frustration_funnel.png')
plt.close()

# 2. Creacion vs Consumo
df['Score_DG'] = df['Diseño Gráfico'].apply(clean_int)
df['Score_EM'] = df['Edición Multimedia'].apply(clean_int)
df['Score_RC'] = df['Redacción y Creación de contenido'].apply(clean_int)

df['Score_Prog'] = df['Programación'].apply(clean_int)
df['Score_Rob'] = df['Robótica / Electrónica'].apply(clean_int)
df['Score_BD'] = df['Bases de datos'].apply(clean_int)
df['Score_AD'] = df['Análisis de Datos'].apply(clean_int)

df['is_consumer'] = (df['Score_DG'] >= 4) | (df['Score_EM'] >= 4) | (df['Score_RC'] >= 4)
df['is_creator'] = (df['Score_Prog'] >= 4) | (df['Score_Rob'] >= 4) | (df['Score_BD'] >= 4) | (df['Score_AD'] >= 4)

total = len(df)
consumers_pct = df['is_consumer'].sum() / total * 100
creators_pct = df['is_creator'].sum() / total * 100

print("\n--- Creation vs Consumption ---")
print(f"Consumers: {df['is_consumer'].sum()} ({consumers_pct:.1f}%)")
print(f"Creators: {df['is_creator'].sum()} ({creators_pct:.1f}%)")

fig, ax = plt.subplots(figsize=(8, 4))
y_pos = np.arange(2)
ax.barh(y_pos, [consumers_pct, creators_pct], color=['#9b59b6', '#2ecc71'])
ax.set_yticks(y_pos)
ax.set_yticklabels(['Edición Rápida\n(Consumo)', 'Lógica/Programación\n(Creación)'])
ax.set_xlabel('Porcentaje de Jóvenes (%)')
ax.set_title('Brecha de Creación vs. Consumo (Dominio Alto: >=4)', fontsize=14)

# Place text logic to handle when percentage is small
for i, v in enumerate([consumers_pct, creators_pct]):
    ax.text(v - 4 if v > 10 else v + 1, i, f"{v:.1f}%", va='center', color='white' if v > 10 else 'black', fontweight='bold')

plt.tight_layout()
plt.savefig('creation_vs_consumption.png')
plt.close()

# 3. AI Adoption
def uses_ai(row):
    score = clean_int(row.get('Inteligencia Artificial y Machine Learning', '0'))
    text = str(row.get('Herramientas de Inteligencia Artificial y Machine Learning que usas', '')).lower()
    valid_ai_words = ["chatgpt", "gemini", "copilot", "claude", "ia", "ai", "midjourney", "deepseek"]
    has_text = any(w in text for w in valid_ai_words)
    return score > 0 or has_text

df['uses_ai'] = df.apply(uses_ai, axis=1)

ai_data = df[df['uses_ai'] == True]
ai_by_profile = ai_data['Perfil_Academico'].value_counts()

total_ai = df['uses_ai'].sum()
print("\n--- AI Adoption ---")
print(f"Total AI Adopters: {total_ai} ({total_ai/total*100:.1f}%)")
print(ai_by_profile)
ai_stem_pct = len(df[(df['Perfil_Academico'] == 'STEM') & (df['uses_ai'] == True)]) / len(df[df['Perfil_Academico'] == 'STEM']) * 100
ai_nostem_pct = len(df[(df['Perfil_Academico'] == 'No-STEM') & (df['uses_ai'] == True)]) / len(df[df['Perfil_Academico'] == 'No-STEM']) * 100

print(f"AI Adoption in STEM: {ai_stem_pct:.1f}%")
print(f"AI Adoption within No-STEM profiles: {ai_nostem_pct:.1f}%") # Clarified to show penetration inside the group

# Donut chart
fig, ax = plt.subplots(figsize=(7, 7))
labels = ai_by_profile.index
sizes = ai_by_profile.values
colors = ['#f39c12', '#1abc9c']

ax.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=90, colors=colors, pctdistance=0.85, wedgeprops=dict(width=0.3))
ax.set_title(f'Distribución de Usuarios de IA por Perfil\n(Adopción Global: {total_ai/total*100:.1f}%)', fontsize=14)
plt.tight_layout()
plt.savefig('ai_adoption_profile.png')
plt.close()

print("\n--- Overall Report Data ---")
overall_high_interest = df['Alto_Interes'].sum()
overall_execution = df[df['Alto_Interes'] == True]['Ejecucion'].sum()
print(f"Global High Interest: {overall_high_interest/total*100:.1f}%")
print(f"Global Execution (of High Int): {overall_execution/overall_high_interest*100:.1f}%")
