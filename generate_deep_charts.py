import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# Set style
plt.style.use('default')
colors = ['#0f172a', '#3b82f6', '#10b981', '#ef4444', '#f59e0b']

df = pd.read_csv('processed_deep_dive.csv')

# 1. Donut Chart - Arquetipos
plt.figure(figsize=(10, 8))
arq_counts = df['Arquetipo'].value_counts()
labels = arq_counts.index
sizes = arq_counts.values
center_circle = plt.Circle((0,0), 0.70, fc='white')

fig, ax = plt.subplots(figsize=(9, 9))
wedges, texts, autotexts = ax.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=90, 
                                  colors=['#ef4444', '#94a3b8', '#3b82f6', '#10b981'],
                                  textprops=dict(color="w", weight="bold", fontsize=12),
                                  pctdistance=0.85, explode=[0.05, 0.05, 0.05, 0.05])

for text in texts:
    text.set_color('#1e293b')
    text.set_fontsize(11)

ax.add_artist(center_circle)
plt.title('Segmentación de Usuarios (Arquetipos)', fontsize=18, fontweight='bold', color='#0f172a', pad=20)
plt.annotate('Talento\nLatente', xy=(0, 0), fontsize=16, ha='center', va='center', fontweight='bold', color='#475569')
plt.tight_layout()
plt.savefig('chart_archetypes.png', dpi=300, transparent=True)
plt.close('all')

# 2. Dual Axis - Hardware
hw_dist = df['Device_Category'].value_counts().reset_index()
hw_dist.columns = ['Device', 'Count']
hw_exec = df.groupby('Device_Category')['Ejecucion'].mean().reset_index()
hw_exec.columns = ['Device', 'Exec_Rate']
hw_exec['Exec_Rate'] *= 100

hw_merged = pd.merge(hw_dist, hw_exec, on='Device')

fig, ax1 = plt.subplots(figsize=(12, 7))
ax2 = ax1.twinx()

x = np.arange(len(hw_merged['Device']))
width = 0.6

ax1.bar(x, hw_merged['Count'], width, color='#e2e8f0', edgecolor='#94a3b8', label='Frecuencia')
ax2.plot(x, hw_merged['Exec_Rate'], color='#3b82f6', marker='o', markersize=10, linewidth=3, label='Tasa de Ejecución (%)')

ax1.set_ylabel('Número de Jóvenes', fontsize=12, color='#475569')
ax2.set_ylabel('Tasa de Ejecución (%)', fontsize=12, color='#3b82f6', fontweight='bold')
ax1.set_xlabel('Tipo de Dispositivo Principal', fontsize=12)
ax1.set_xticks(x)
ax1.set_xticklabels(hw_merged['Device'])
plt.title('Propiedad de Hardware vs Tasa de Ejecución Real', fontsize=16, fontweight='bold', pad=20)

for i, v in enumerate(hw_merged['Count']):
    ax1.text(i, v + 5, str(v), color='#475569', ha='center', fontweight='bold')
for i, v in enumerate(hw_merged['Exec_Rate']):
    ax2.text(i, v + 1.5, f"{v:.1f}%", color='#1e3a8a', ha='center', fontweight='bold')

ax2.set_ylim(0, 100)
# Clean borders
ax1.spines['top'].set_visible(False)
ax2.spines['top'].set_visible(False)
plt.tight_layout()
plt.savefig('chart_hw_exec.png', dpi=300, transparent=True)
plt.close('all')

# 3. Horizontal Bar - NLP Challenges
challenges = {
    'Brecha Económica/Accesibilidad': 33.1,
    'Brecha Educativa/Metodológica': 20.1,
    'Brecha Cultural/Motivación': 17.3
}
plt.figure(figsize=(10, 5))
labels = list(challenges.keys())
values = list(challenges.values())
y = np.arange(len(labels))

plt.barh(y, values, color=['#ef4444', '#f59e0b', '#3b82f6'])
plt.yticks(y, labels, fontsize=11)
plt.xlabel('% de Menciones Espontáneas', fontsize=12)
plt.title('Análisis Cualitativo: Principales Barreras Percibidas (NLP)', fontsize=16, fontweight='bold', pad=20)

for i, v in enumerate(values):
    plt.text(v + 0.5, i, f" {v}%", color='#0f172a', va='center', fontweight='bold')

plt.xlim(0, 40)
plt.gca().spines['top'].set_visible(False)
plt.gca().spines['right'].set_visible(False)
plt.gca().invert_yaxis()  # top-down order
plt.tight_layout()
plt.savefig('chart_nlp_challenges.png', dpi=300, transparent=True)
plt.close('all')

print("Charts created: chart_archetypes.png, chart_hw_exec.png, chart_nlp_challenges.png")
