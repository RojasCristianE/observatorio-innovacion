import csv

with open('/home/webmaster/Software/Encuesta/Respuestas.csv', 'r', encoding='utf-8') as f:
    reader = list(csv.DictReader(f))

headers = list(reader[0].keys())

prog_col = next((c for c in headers if "Lenguaje(s) de Programación que conoces" in c), None)
da_soft_col = next((c for c in headers if "Análisis de Datos que utilizas" in c), None)
rob_hw_col = next((c for c in headers if "Hardware o equipo" in c and "Robótica" in c), None)

from collections import Counter

prog_c = Counter()
da_c = Counter()
rob_c = Counter()

for row in reader:
    p = row.get(prog_col, "").strip()
    d = row.get(da_soft_col, "").strip()
    r = row.get(rob_hw_col, "").strip()
    if p: prog_c[p] += 1
    if d: da_c[d] += 1
    if r: rob_c[r] += 1

print("PROG:")
for k, v in prog_c.most_common(10): print(f"{v}: {k[0:30]}")
print("\nDA:")
for k, v in da_c.most_common(10): print(f"{v}: {k[0:30]}")
print("\nROB:")
for k, v in rob_c.most_common(10): print(f"{v}: {k[0:30]}")
