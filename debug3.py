import csv
from collections import Counter

with open('/home/webmaster/Software/Encuesta/Respuestas.csv', 'r', encoding='utf-8') as f:
    reader = list(csv.DictReader(f))

headers = list(reader[0].keys())
prog_col = next((c for c in headers if c == "Programación"), None)
print("Prog col:", prog_col)

prog_scores = Counter()
dg_scores = Counter()

for row in reader:
    s = row.get("Programación", "").strip()
    if s: prog_scores[s] += 1
    
    d = row.get("Diseño Gráfico", "").strip()
    if d: dg_scores[d] += 1

print("Prog scores:", prog_scores)
print("Diseño Gráfico scores:", dg_scores)
