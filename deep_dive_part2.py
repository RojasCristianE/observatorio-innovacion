import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# Load clean data
df = pd.read_csv('processed_deep_dive.csv')

# --- 2. LA BRECHA DE GÉNERO (INTERSECCIONALIDAD) ---
print("\n--- LA BRECHA DE GÉNERO OCULTA ---")

# Let's standardize Sexo
df['Sexo'] = df['Sexo'].astype(str).str.strip().str.lower()
def clean_sex(val):
    if 'mujer' in val or 'femenino' in val: return 'Mujer'
    if 'hombre' in val or 'masculino' in val: return 'Hombre'
    return 'Otro/Prefiero no decirlo'
df['Genero'] = df['Sexo'].apply(clean_sex)

# Distribution
print("Distribución de Género en la Muestra:")
print(df['Genero'].value_counts())

# Interest vs Execution by Gender
gender_group = df.groupby('Genero').agg(
    High_Interest=('Alto_Interes', 'mean'),
    Execution_Rate=('Ejecucion', 'mean'),
    Creator_Prc=('is_creator', 'mean')
) * 100

print("\nInterés, Ejecución y % Creadores por Género:")
print(gender_group)

# --- 3. EFECTO DUNNING-KRUGER (AUTOPERCEPCIÓN VS REALIDAD) ---
print("\n--- EL EFECTO DUNNING-KRUGER EN PROGRAMACIÓN ---")
# Compare Score_Prog (0-5 self assessment) vs Lenguajes de Programación que conoces
prog_text_col = next(c for c in df.columns if "Lenguaje(s) de Programación" in c)

def count_valid_languages(text):
    text = str(text).lower()
    if pd.isna(text) or text in ['nan', 'ninguno', 'nada', '-']: return 0
    
    # We strip out fake/non-programming languages often listed
    fake_langs = ['html', 'css', 'word', 'excel', 'powerpoint', 'office', 'canva', 'photoshop', 'windows']
    # List of real langs (partial)
    real_langs = ['python', 'c++', 'c#', 'java', 'javascript', 'js', 'php', 'sql', 'ruby', 'go', 'rust', 'swift', 'kotlin', 'c', 'arduino', 'r']
    
    count = 0
    words = text.replace(',', ' ').split()
    matched = set()
    for w in words:
        w_clean = "".join(c for c in w if c.isalnum() or c in ['+','#'])
        for rl in real_langs:
            if rl in w_clean and rl not in matched:
                count += 1
                matched.add(rl)
    
    # Also penalty if they list HTML as programming but nothing else
    has_fake = any(f in text for f in fake_langs)
    if count == 0 and has_fake:
        # they think html/word is programming
        return -1 
    return count

df['Real_Lang_Count'] = df[prog_text_col].apply(count_valid_languages)
df['Self_Prog_Score'] = df['Score_Prog']

# The Overconfident: Claimed a 4 or 5 in Programming, but listed 0 real languages or listed only HTML/Word (-1)
dk_over = df[(df['Self_Prog_Score'] >= 4) & (df['Real_Lang_Count'] <= 0)]
# The Humble: Claimed 1, 2 or 3 in Programming, but know 2+ real languages
dk_under = df[(df['Self_Prog_Score'] <= 3) & (df['Real_Lang_Count'] >= 2)]

print(f"Total overconfident (Dunning-Kruger): {len(dk_over)} ({(len(dk_over)/len(df))*100:.1f}%)")
print(f"Total humble (Imposter Syndrome): {len(dk_under)} ({(len(dk_under)/len(df))*100:.1f}%)")

# Average real languages listed by self-assigned score
print("\nPromedio de lenguajes reales listados por Puntuación Autoevaluada (0-5):")
print(df[df['Real_Lang_Count'] >= 0].groupby('Self_Prog_Score')['Real_Lang_Count'].mean())

# VISUAL 2: Autopercepción (Dunning Kruger)
scores = [0, 1, 2, 3, 4, 5]
avg_langs = df[df['Real_Lang_Count'] >= 0].groupby('Self_Prog_Score')['Real_Lang_Count'].mean().reindex(scores).fillna(0)

plt.figure(figsize=(9, 5))
plt.plot(scores, avg_langs, marker='o', color='#ef4444', linewidth=3, markersize=10)
plt.fill_between(scores, avg_langs, color='#ef4444', alpha=0.1)
plt.title('Relación entre Autoevaluación en Programación y Conocimiento Real', fontsize=14, fontweight='bold', pad=15)
plt.xlabel('Puntuación Autodeclarada (0-5)', fontsize=12)
plt.ylabel('Promedio de Lenguajes Reales Listados', fontsize=12)
plt.grid(axis='y', linestyle='--', alpha=0.7)

for i, txt in enumerate(avg_langs):
    plt.annotate(f"{txt:.1f}", (scores[i], avg_langs.iloc[i]), textcoords="offset points", xytext=(0,10), ha='center', fontweight='bold', color='#1e293b')

plt.gca().spines['top'].set_visible(False)
plt.gca().spines['right'].set_visible(False)
plt.tight_layout()
plt.savefig('chart_dunning_kruger.png', dpi=300, transparent=True)
plt.close()

print("\nSaved chart_dunning_kruger.png")
