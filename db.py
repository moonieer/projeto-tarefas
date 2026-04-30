import sqlite3
import os

def conectar():
    caminho = os.path.join(os.path.dirname(__file__), "tarefas.db")
    return sqlite3.connect(caminho)

def criar_tabela():
    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS tarefas (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        titulo TEXT NOT NULL,
        categoria TEXT,
        status TEXT DEFAULT 'pendente',
        criada_em TEXT,
        concluida_em TEXT,
        prioridade TEXT DEFAULT 'media'
    )
     """)               
    
    conn.commit()
    conn.close()