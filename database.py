import sqlite3
import os

# Caminho absoluto até o arquivo data/producao.db
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "data", "producao.db")

def conectar():
    return sqlite3.connect(DB_PATH)

def criar_tabela():
    conn = conectar()
    c = conn.cursor()
    c.execute("""
    CREATE TABLE IF NOT EXISTS ordens (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        data TEXT,
        setor TEXT,
        responsavel TEXT,
        status TEXT,
        tempo_execucao REAL
    )
    """)
    conn.commit()
    conn.close()

def inserir_ordem(data, setor, responsavel, status, tempo_execucao):
    conn = conectar()
    c = conn.cursor()
    c.execute("""
    INSERT INTO ordens (data, setor, responsavel, status, tempo_execucao)
    VALUES (?, ?, ?, ?, ?)
    """, (data, setor, responsavel, status, tempo_execucao))
    conn.commit()
    conn.close()

def listar_ordens():
    conn = conectar()
    c = conn.cursor()
    c.execute("SELECT * FROM ordens ORDER BY data DESC")
    dados = c.fetchall()
    conn.close()
    return dados

def atualizar_ordem(id_ordem, data, setor, responsavel, status, tempo_execucao):
    conn = conectar()
    c = conn.cursor()
    c.execute("""
    UPDATE ordens
    SET data=?, setor=?, responsavel=?, status=?, tempo_execucao=?
    WHERE id=?
    """, (data, setor, responsavel, status, tempo_execucao, id_ordem))
    conn.commit()
    conn.close()

def deletar_ordem(id_ordem):
    conn = conectar()
    c = conn.cursor()
    c.execute("DELETE FROM ordens WHERE id=?", (id_ordem,))
    conn.commit()
    conn.close()
