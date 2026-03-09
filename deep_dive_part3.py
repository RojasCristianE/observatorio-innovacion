import pandas as pd
import matplotlib.pyplot as plt
from collections import Counter

# Load clean data
df = pd.read_csv('processed_deep_dive.csv')

# --- 4. NLP DE MOTIVACIONES (INTRÍNSECA VS EXTRÍNSECA) ---
print("\n--- NLP DE MOTIVACIONES (INTRÍNSECA VS EXTRÍNSECA) ---")

metas_col = next(c for c in df.columns if "¿Qué esperas obtener o aprender al participar en actividades de innovación" in c)

def categorize_motivation(text):
    text = str(text).lower()
    if pd.isna(text) or text in ['nan', 'ninguno', 'nada', '-']: return 'Sin clasificar'
    
    # Intrínseca: Curiosidad, aprendizaje puro, mejorar, explorar, conocer, descubrir
    # Extrínseca: Dinero, emprendimiento rápido, certificado, trabajo, ganar, premio, curriculum, reconocimiento
    
    extrinseca = ['dinero', 'gano', 'ganar', 'premio', 'trabajo', 'empleo', 'negocio', 'empresa', 'certificado', 'vender', 'reconocimiento', 'financiero']
    intrinseca = ['aprender', 'conocimiento', 'mejorar', 'descubrir', 'crear', 'experiencia', 'compartir', 'ayudar', 'desarrollar', 'sociedad', 'saber']
    
    is_ext = any(w in text for w in extrinseca)
    is_int = any(w in text for w in intrinseca)
    
    if is_int and is_ext: return 'Mixta'
    if is_ext: return 'Extrínseca (Orientada a Resultados Externos)'
    if is_int: return 'Intrínseca (Orientada al Crecimiento)'
    
    return 'Sin clasificar'

df['Motivacion'] = df[metas_col].apply(categorize_motivation)

print("Distribución General de Tipos de Motivación (NLP):")
mot_dist = df['Motivacion'].value_counts()
print(mot_dist)
print((mot_dist / len(df)) * 100)

# Cross motivation type with Execution
print("\nTasa de Ejecución por Tipo de Motivación:")
print(df.groupby('Motivacion')['Ejecucion'].mean() * 100)

# Cross motivation type with Arquetipos
print("\nDistribución de Motivaciones dentro de los 'Creadores Resilientes':")
creators_mot = df[df['Arquetipo'] == 'Creador Resiliente']['Motivacion'].value_counts(normalize=True) * 100
print(creators_mot)

# VISUAL 3: Motivacion vs Ejecucion
mot_clean = df[df['Motivacion'].isin(['Extrínseca (Orientada a Resultados Externos)', 'Intrínseca (Orientada al Crecimiento)', 'Mixta'])]

exec_by_mot = mot_clean.groupby('Motivacion')['Ejecucion'].mean().sort_values(ascending=True) * 100

plt.figure(figsize=(9, 4))
colors = ['#f59e0b', '#3b82f6', '#10b981'] # orange, blue, green
bars = plt.barh(exec_by_mot.index, exec_by_mot.values, color=colors)
plt.title('Tasa de Ejecución de Proyectos según Tipo de Motivación (NLP)', fontsize=14, fontweight='bold', pad=15)
plt.xlabel('% de Usuarios que ejecuta proyectos', fontsize=12)

for i, bar in enumerate(bars):
    plt.text(bar.get_width() + 1, i, f"{bar.get_width():.1f}%", color='#1e293b', va='center', fontweight='bold')

plt.xlim(0, 80)
plt.gca().spines['top'].set_visible(False)
plt.gca().spines['right'].set_visible(False)
plt.tight_layout()
plt.savefig('chart_motivation.png', dpi=300, transparent=True)
plt.close()

print("\nSaved chart_motivation.png")
