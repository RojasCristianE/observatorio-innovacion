import csv
import collections

with open('Respuestas.csv', 'r', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    carreras = collections.Counter()
    for row in reader:
        carreras[row.get('Carrera / Área Técnica / Grado', '').strip()] += 1

for c, count in carreras.most_common():
    print(f"{count}: {c}")
