import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# Load clean data
df = pd.read_csv('processed_deep_dive.csv')

# --- 1. THE ILLUSION OF AI COMPETENCE ---
print("--- THE ILLUSION OF AI COMPETENCE ---")

# Let's break down AI users by Archetype
ai_users = df[df['uses_ai'] == True]
print(f"Total AI Users: {len(ai_users)} ({(len(ai_users)/len(df))*100:.1f}%)")

ai_dist = ai_users['Arquetipo'].value_counts()
print("\nDistribución de Usuarios de IA por Arquetipo:")
print(ai_dist)
print("\nPorcentajes dentro de los usuarios de IA:")
print((ai_dist / len(ai_users)) * 100)

df['Logic_Score'] = df['Score_Prog'] + df['Score_BD'] + df['Score_AD']

ai_text_col = next(c for c in df.columns if "Inteligencia Artificial y Machine Learning que usas" in c)

def explicitly_lists_genai(text):
    text = str(text).lower()
    return any(w in text for w in ["chatgpt", "gemini", "copilot", "claude"])

df['Explicit_GenAI'] = df[ai_text_col].apply(explicitly_lists_genai)
genai_users = df[df['Explicit_GenAI'] == True]

print(f"\nGenerative AI Users (Explicit mention): {len(genai_users)}")
print("Average Logic Score of GenAI users vs Non-GenAI users (Max possible roughly 15):")
print(f"GenAI Users Logic Score: {genai_users['Logic_Score'].mean():.2f}")
print(f"Non-GenAI Users Logic Score: {df[df['Explicit_GenAI'] == False]['Logic_Score'].mean():.2f}")

cross_ai_creator = pd.crosstab(df['Explicit_GenAI'], df['is_creator'], normalize='index') * 100
print("\nPorcentaje de 'Creadores Duros' entre quienes usan vs no usan GenAI:")
print(cross_ai_creator)

# Visual 1: AI Usage by Archetype Stacked Bar
plt.figure(figsize=(10, 6))
# Calculate usage rate within each archetype
usage_rates = df.groupby('Arquetipo')['Explicit_GenAI'].mean() * 100
# Sort for logical progression
order = ['Usuario Promedio/Desconectado', 'Visionario Bloqueado', 'Consumidor Ágil', 'Creador Resiliente']
usage_rates = usage_rates.reindex(order)

colors = ['#94a3b8', '#ef4444', '#f59e0b', '#10b981']
bars = plt.barh(usage_rates.index, usage_rates.values, color=colors)

plt.title('Adopción de Inteligencia Artificial (GenAI) por Arquetipo', fontsize=14, fontweight='bold', pad=15)
plt.xlabel('% de Usuarios que declaran usar GenAI', fontsize=11)
plt.ylabel('')
for i, bar in enumerate(bars):
    plt.text(bar.get_width() + 1, i, f"{bar.get_width():.1f}%", color='#1e293b', va='center', fontweight='bold')
    
plt.xlim(0, 100)
plt.gca().spines['top'].set_visible(False)
plt.gca().spines['right'].set_visible(False)
plt.gca().invert_yaxis()
plt.tight_layout()
plt.savefig('chart_ai_illusion.png', dpi=300, transparent=True)
plt.close()

print("\nSaved chart_ai_illusion.png")
