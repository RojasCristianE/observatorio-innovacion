import csv
import sys

def main():
    try:
        with open('Respuestas.csv', 'r', encoding='utf-8') as f:
            reader = list(csv.DictReader(f))
    except Exception as e:
        print("Error reading file:", e)
        sys.exit(1)
        
    total_responses = len(reader)
    if total_responses == 0:
        print("No responses found")
        return

    def clean_int(val):
        try:
            return float(val.strip())
        except:
            return 0

    def contains_any(text, words):
        t = (text or "").lower()
        return any(w in t for w in words)

    # Metrics
    # 1. Frustration Funnel
    high_interest_count = 0
    high_interest_action = 0

    # 2. Consumers vs Creators
    consumers = 0
    creators = 0

    # 3. AI Adoption
    ai_users = 0

    # Headers inspection
    headers = list(reader[0].keys())
    
    # Try to find exactly the columns needed
    # Interes en tecnología
    tech_col = next((c for c in headers if "Tecnología (" in c or "Tecnología (Programación" in c), None)
    emp_col = next((c for c in headers if "Emprendimiento /" in c), None)
    
    # Proyectos y Hackathons
    proj_col = next((c for c in headers if "¿Alguna vez has desarrollado un proyecto" in c), None)
    hack_col = next((c for c in headers if "¿Has participado en ferias científicas" in c), None)
    
    # Herramientas
    dg_soft_col = next((c for c in headers if "Diseño Gráfico" in c and "aplicaciones" in c), None)
    mul_soft_col = next((c for c in headers if "Edición Multimedia" in c and "aplicaciones" in c), None)
    prog_col = next((c for c in headers if "Lenguaje(s) de Programación que conoces" in c), None)
    da_soft_col = next((c for c in headers if "Análisis de Datos que utilizas" in c), None)
    rob_hw_col = next((c for c in headers if "Hardware o equipo" in c and "Robótica" in c), None)
    
    ai_col = next((c for c in headers if "Herramientas de Inteligencia Artificial" in c), None)

    for row in reader:
        # Frustration Funnel
        t_int = clean_int(row.get(tech_col, "0")) if tech_col else 0
        e_int = clean_int(row.get(emp_col, "0")) if emp_col else 0
        
        is_high_interest = (t_int >= 4 or e_int >= 4)
        
        if is_high_interest:
            high_interest_count += 1
            proj_ans = row.get(proj_col, "").strip().lower() if proj_col else ""
            hack_ans = row.get(hack_col, "").strip().lower() if hack_col else ""
            
            has_action = "sí" in proj_ans or "si" in proj_ans or "sí" in hack_ans or "si" in hack_ans
            if has_action:
                high_interest_action += 1

        # 2. Consumers vs Creators (Based on 0-5 scale columns)
        def get_score(col_name):
            try:
                return int(row.get(col_name, "0").strip())
            except:
                return 0

        dg_score = get_score("Diseño Gráfico")
        em_score = get_score("Edición Multimedia")
        rc_score = get_score("Redacción y Creación de contenido")
        
        # Consider consumer if they have any basic skill >= 4 (Dominio)
        if dg_score >= 4 or em_score >= 4 or rc_score >= 4:
            consumers += 1

        prog_score = get_score("Programación")
        rob_score = get_score("Robótica / Electrónica")
        bd_score = get_score("Bases de datos")
        ad_score = get_score("Análisis de Datos")
        
        # Consider creator if they have any deep skill >= 4 (Dominio)
        if prog_score >= 4 or rob_score >= 4 or bd_score >= 4 or ad_score >= 4:
            creators += 1

        # 3. AI Adoption
        # First, check the 0-5 scale
        ai_score = get_score("Inteligencia Artificial y Machine Learning")
        if ai_score > 0:
            ai_users += 1
        else:
            # Fallback to check if they typed an AI tool just in case
            ai_ans = row.get(ai_col, "").strip().lower() if ai_col else ""
            valid_ai_words = ["chatgpt", "gemini", "copilot", "claude", "ia", "ai", "midjourney", "deepseek"]
            if contains_any(ai_ans, valid_ai_words):
                 ai_users += 1

    print(f"Total surveyed: {total_responses}")
    print(f"High interest in tech/emp: {high_interest_count} ({high_interest_count/total_responses*100:.1f}%)")
    if high_interest_count > 0:
        action_rate = high_interest_action/high_interest_count*100
        print(f"Of those with high interest, {high_interest_action} ({action_rate:.1f}%) actually took action (project or hackathon).")
        print(f"This implies a frustration/inaction gap of {100 - action_rate:.1f}%!")
    
    print(f"Consumers (Canva/CapCut/General Design): {consumers} ({consumers/total_responses*100:.1f}%)")
    print(f"Creators (Programming/Data Analysis/Robotics): {creators} ({creators/total_responses*100:.1f}%)")
    print(f"AI Adopters: {ai_users} ({ai_users/total_responses*100:.1f}%)")

if __name__ == "__main__":
    main()
