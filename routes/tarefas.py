from flask import Blueprint, request, jsonify
from db import conectar

tarefas_bp = Blueprint("tarefas", __name__)

@tarefas_bp.route("/tarefas", methods=["GET"])
def listar_tarefas():
    from datetime import datetime

    conn = conectar()
    cursor = conn.cursor()

    categoria = request.args.get("categoria")
    busca = request.args.get("busca")
    ordem = request.args.get("ordem", "asc")
    status = request.args.get("status")
    prioridade = request.args.get("prioridade")

    try:
        limit = int(request.args.get("limit", 10))
        offset = int(request.args.get("offset", 0))
    except ValueError:
        return jsonify({"erro": "limit e offset devem ser números"}), 400

    if limit < 1:
        return jsonify({"erro": "limit deve ser maior que zero"}), 400

    if offset < 0:
        return jsonify({"erro": "offset não pode ser negativo"}), 400

    if limit > 50:
        return jsonify({"erro": "limit máximo é 50"}), 400
    

    query = "SELECT * FROM tarefas WHERE 1=1"
    params = []

    if categoria:
        query += " AND categoria = ?"
        params.append(categoria)

    if status:
        query += " AND status = ?"
        params.append(status)

    if prioridade:
        query += " AND prioridade = ?"
        params.append(prioridade)

    if busca:
        query += " AND titulo LIKE ?"
        params.append(f"%{busca}%")

    if ordem == "desc":
        query += " ORDER BY id DESC"
    else:
        query += " ORDER BY id ASC"

    query += " LIMIT ? OFFSET ?"
    params.append(limit)
    params.append(offset)

    cursor.execute("SELECT COUNT(*) FROM tarefas")
    total = cursor.fetchone()[0]
    cursor.execute(query, params)
        
    dados = cursor.fetchall()
    conn.close()

    tarefas = []

    for linha in dados:
            criada = linha[4]
            concluida = linha[5]

            tempo_conclusao = None

            if criada and concluida:
                inicio = datetime.fromisoformat(criada)
                fim = datetime.fromisoformat(concluida)
                tempo_conclusao = str(fim - inicio)

            tarefas.append({
                 "id": linha[0],
                 "titulo": linha[1],
                 "categoria": linha[2],
                 "status": linha[3],
                 "criada_em": linha[4],
                 "concluida_em": linha[5],
                 "prioridade": linha[6],
                 "tempo_conclusao": tempo_conclusao
         })
            
    return jsonify({
         "total": total,
         "limit": limit,
         "offset": offset,
         "dados": tarefas
    })

@tarefas_bp.route("/tarefas/<int:id>", methods=["GET"])
def obter_tarefa(id):
    from datetime import datetime

    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM tarefas WHERE id = ?", (id,))
    linha = cursor.fetchone()

    conn.close()

    if not linha:
        return jsonify({"erro": "tarefa não encontrada"}), 404

    criada = linha[4]
    concluida = linha[5]

    tempo_conclusao = None

    if criada and concluida:
        inicio = datetime.fromisoformat(criada)
        fim = datetime.fromisoformat(concluida)
        tempo_conclusao = str(fim - inicio)

    tarefa = {
        "id": linha[0],
        "titulo": linha[1],
        "categoria": linha[2],
        "status": linha[3],
        "criada_em": linha[4],
        "concluida_em": linha[5],
        "prioridade": linha[6],
        "tempo_conclusao": tempo_conclusao
    }

    return jsonify(tarefa)


@tarefas_bp.route("/tarefas", methods=["POST"])
def criar_tarefa():
    from datetime import datetime

    dados = request.json

    if not dados:
        return jsonify({"erro": "dados não enviados"}), 400
    
    titulo = dados.get("titulo")
    categoria = dados.get("categoria")
    prioridade = dados.get("prioridade", "media").lower().strip()

    if not titulo or not titulo.strip():
        return jsonify({"erro": "titulo é obrigatório"}), 400
    
    if categoria:
        categoria = categoria.lower()

    if prioridade not in ["baixa", "media", "alta"]:
        return jsonify({"erro": "prioridade deve ser 'baixa', 'media' ou 'alta'"}), 400

    conn = conectar()
    cursor = conn.cursor()
    criada_em = datetime.now().isoformat()

    cursor.execute(
        "INSERT INTO tarefas (titulo, categoria, criada_em, prioridade) VALUES (?, ?, ?, ?)",
        (titulo, categoria, criada_em, prioridade)
    )

    id_novo = cursor.lastrowid
    
    conn.commit()
    conn.close()

    return jsonify({
        "id": id_novo,
        "titulo": titulo,
        "categoria": categoria,
        "status": "pendente",
        "criada_em": criada_em,
        "concluida_em": None,
        "prioridade": prioridade
    }), 201

@tarefas_bp.route("/tarefas/<int:id>", methods=["DELETE"])
def deletar_tarefa(id):
    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM tarefas WHERE id = ?", (id,))
    conn.commit()

    if cursor.rowcount == 0:
        conn.close()
        return jsonify({"erro": "tarefa não encontrada"}), 404

    conn.close()
    return jsonify({"mensagem": "tarefa deletada"})


@tarefas_bp.route("/tarefas/<int:id>", methods=["PUT"])
def atualizar_tarefa(id):
    dados = request.json

    if not dados or "titulo" not in dados:
        return jsonify({"erro": "titulo é obrigatório"}), 400

    conn = conectar()
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE tarefas SET titulo = ? WHERE id = ?",
        (dados["titulo"], id)
    )

    conn.commit()

    if cursor.rowcount == 0:
        conn.close()
        return jsonify({"erro": "tarefa não encontrada"}), 404

    conn.close()
    return jsonify({"mensagem": "tarefa atualizada"})

@tarefas_bp.route("/tarefas/<int:id>/status", methods=["PATCH"])
def atualizar_status(id):
    from datetime import datetime

    dados = request.json

    if not dados or "status" not in dados:
        return jsonify({"erro": "status é obrigatório"}), 400

    status = dados["status"].lower().strip()

    if status not in ["pendente", "concluida"]:
        return jsonify({"erro": "status deve ser 'pendente' ou 'concluída'"}), 400
    
    if status == "concluida":
        concluida_em = datetime.now().isoformat()
    else:
        concluida_em = None

    conn = conectar()
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE tarefas SET status = ?, concluida_em = ? WHERE id = ?",
        (status, concluida_em, id)
    )

    conn.commit()

    if cursor.rowcount == 0:
        conn.close()
        return jsonify({"erro": "tarefa não encontrada"}), 404
    
    cursor.execute("SELECT * FROM tarefas WHERE id = ?", (id,))
    linha = cursor.fetchone()

    conn.close()

    tarefa = {
        "id": linha[0],
        "titulo": linha[1],
        "categoria": linha[2],
        "status": linha[3],
        "criada_em": linha[4],
        "concluida_em": linha[5],
        "prioridade": linha[6]
    }

    return jsonify(tarefa)