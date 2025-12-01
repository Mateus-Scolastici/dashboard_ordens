import random
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path

DB_PATH = Path("data/producao.db")

setores = ["Soldagem", "Pintura", "Montagem", "Elétrica", "Acabamento"]
responsaveis = ["Carlos", "Ana", "Mateus", "João", "Beatriz", "Mariana", "Pedro"]
status_list = ["Em andamento", "Concluída", "Pendente"]

def popular_banco(qtd=30):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    for _ in range(qtd):
        data = datetime.now() - timedelta(days=random.randint(0, 30))
        setor = random.choice(setores)
        responsavel = random.choice(responsaveis)
        status = random.choice(status_list)
        tempo_execucao = round(random.uniform(1.0, 10.0), 1)

        cursor.execute("""
            INSERT INTO ordens (data, setor, responsavel, status, tempo_execucao)
            VALUES (?, ?, ?, ?, ?)
        """, (data.date().isoformat(), setor, responsavel, status, tempo_execucao))

    conn.commit()
    conn.close()
    print(f"✅ Banco populado com {qtd} ordens de produção!")

if __name__ == "__main__":
    popular_banco()
