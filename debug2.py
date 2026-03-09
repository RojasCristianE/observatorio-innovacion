import csv

with open('/home/webmaster/Software/Encuesta/Respuestas.csv', 'r', encoding='utf-8') as f:
    reader = list(csv.DictReader(f))

headers = list(reader[0].keys())

prog_col = next((c for c in headers if "Lenguaje(s) de Programación que conoces" in c), None)
da_soft_col = next((c for c in headers if "Análisis de Datos que utilizas" in c), None)
rob_hw_col = next((c for c in headers if "Hardware o equipo" in c and "Robótica" in c), None)

def has_meaningful(val):
    if not val: return False
    v = val.strip().lower()
    return not (v == "0" or "ningun" in v or "nada" in v or "no " in v or v == "no" or v == "-")

prog_c = sum(1 for r in reader if has_meaningful(r.get(prog_col, "")))
da_c = sum(1 for r in reader if has_meaningful(r.get(da_soft_col, "")))
rob_c = sum(1 for r in reader if has_meaningful(r.get(rob_hw_col, "")))

print(f"Total: {len(reader)}")
print(f"Prog > 0: {prog_c} ({prog_c/len(reader)*100:.1f}%)")
print(f"DA > 0: {da_c} ({da_c/len(reader)*100:.1f}%)")
print(f"Rob > 0: {rob_c} ({rob_c/len(reader)*100:.1f}%)")

any_c = sum(1 for r in reader if has_meaningful(r.get(prog_col, "")) or has_meaningful(r.get(da_soft_col, "")) or has_meaningful(r.get(rob_hw_col, "")))
print(f"Any > 0: {any_c} ({any_c/len(reader)*100:.1f}%)")
