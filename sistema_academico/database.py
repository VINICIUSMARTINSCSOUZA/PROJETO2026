import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sistema_academico.db")


def get_connection():
    """Retorna uma conexao com o banco de dados SQLite."""
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def criar_tabelas():
    """Cria todas as tabelas do sistema se nao existirem."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS alunos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cpf TEXT UNIQUE NOT NULL,
            nome TEXT NOT NULL,
            data_nascimento TEXT,
            sexo TEXT,
            telefone TEXT,
            email TEXT,
            cep TEXT,
            endereco TEXT,
            numero TEXT,
            complemento TEXT,
            bairro TEXT,
            cidade TEXT,
            uf TEXT,
            data_cadastro TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS cursos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            codigo TEXT UNIQUE NOT NULL,
            nome TEXT NOT NULL,
            carga_horaria INTEGER,
            data_cadastro TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS disciplinas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            codigo TEXT UNIQUE NOT NULL,
            nome TEXT NOT NULL,
            data_cadastro TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS professores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cpf TEXT UNIQUE NOT NULL,
            nome TEXT NOT NULL,
            data_nascimento TEXT,
            sexo TEXT,
            telefone TEXT,
            email TEXT,
            cep TEXT,
            endereco TEXT,
            numero TEXT,
            complemento TEXT,
            bairro TEXT,
            cidade TEXT,
            uf TEXT,
            instituicao TEXT,
            curso_formacao TEXT,
            grau TEXT,
            periodo_inicio TEXT,
            periodo_fim TEXT,
            data_cadastro TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()


# --- FUNCOES CRUD ALUNOS ---

def inserir_aluno(dados):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO alunos (cpf, nome, data_nascimento, sexo, telefone, email,
                            cep, endereco, numero, complemento, bairro, cidade, uf)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        dados["cpf"], dados["nome"], dados["data_nascimento"], dados["sexo"],
        dados["telefone"], dados["email"], dados["cep"], dados["endereco"],
        dados["numero"], dados["complemento"], dados["bairro"], dados["cidade"],
        dados["uf"]
    ))
    conn.commit()
    conn.close()


def listar_alunos():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM alunos ORDER BY nome")
    rows = cursor.fetchall()
    cols = [desc[0] for desc in cursor.description]
    conn.close()
    return [dict(zip(cols, row)) for row in rows]


# --- FUNCOES CRUD CURSOS ---

def inserir_curso(dados):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO cursos (codigo, nome, carga_horaria)
        VALUES (?, ?, ?)
    """, (dados["codigo"], dados["nome"], dados["carga_horaria"]))
    conn.commit()
    conn.close()


def listar_cursos():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM cursos ORDER BY nome")
    rows = cursor.fetchall()
    cols = [desc[0] for desc in cursor.description]
    conn.close()
    return [dict(zip(cols, row)) for row in rows]


# --- FUNCOES CRUD DISCIPLINAS ---

def inserir_disciplina(dados):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO disciplinas (codigo, nome)
        VALUES (?, ?)
    """, (dados["codigo"], dados["nome"]))
    conn.commit()
    conn.close()


def listar_disciplinas():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM disciplinas ORDER BY nome")
    rows = cursor.fetchall()
    cols = [desc[0] for desc in cursor.description]
    conn.close()
    return [dict(zip(cols, row)) for row in rows]


# --- FUNCOES CRUD PROFESSORES ---

def inserir_professor(dados):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO professores (cpf, nome, data_nascimento, sexo, telefone, email,
                                  cep, endereco, numero, complemento, bairro, cidade, uf,
                                  instituicao, curso_formacao, grau, periodo_inicio, periodo_fim)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        dados["cpf"], dados["nome"], dados["data_nascimento"], dados["sexo"],
        dados["telefone"], dados["email"], dados["cep"], dados["endereco"],
        dados["numero"], dados["complemento"], dados["bairro"], dados["cidade"],
        dados["uf"], dados.get("instituicao", ""), dados.get("curso_formacao", ""),
        dados.get("grau", ""), dados.get("periodo_inicio", ""), dados.get("periodo_fim", "")
    ))
    conn.commit()
    conn.close()


def listar_professores():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM professores ORDER BY nome")
    rows = cursor.fetchall()
    cols = [desc[0] for desc in cursor.description]
    conn.close()
    return [dict(zip(cols, row)) for row in rows]


# --- FUNCOES DE ESTATISTICAS PARA RELATORIOS ---

def contar_registros():
    """Retorna contagem de cada entidade."""
    conn = get_connection()
    cursor = conn.cursor()
    resultado = {}
    for tabela in ["alunos", "cursos", "disciplinas", "professores"]:
        cursor.execute(f"SELECT COUNT(*) FROM {tabela}")
        resultado[tabela] = cursor.fetchone()[0]
    conn.close()
    return resultado


def alunos_por_cidade():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT cidade, COUNT(*) as qtd FROM alunos GROUP BY cidade ORDER BY qtd DESC")
    rows = cursor.fetchall()
    conn.close()
    return rows


def alunos_por_sexo():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT sexo, COUNT(*) as qtd FROM alunos GROUP BY sexo ORDER BY qtd DESC")
    rows = cursor.fetchall()
    conn.close()
    return rows


def professores_por_grau():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT grau, COUNT(*) as qtd FROM professores WHERE grau != '' GROUP BY grau ORDER BY qtd DESC")
    rows = cursor.fetchall()
    conn.close()
    return rows


def cursos_por_carga():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT nome, carga_horaria FROM cursos ORDER BY carga_horaria DESC")
    rows = cursor.fetchall()
    conn.close()
    return rows


def cadastros_por_mes():
    """Retorna cadastros agrupados por mes (todas as entidades)."""
    conn = get_connection()
    cursor = conn.cursor()
    resultado = {}
    for tabela in ["alunos", "cursos", "disciplinas", "professores"]:
        cursor.execute(f"""
            SELECT strftime('%Y-%m', data_cadastro) as mes, COUNT(*) as qtd 
            FROM {tabela} 
            WHERE data_cadastro IS NOT NULL 
            GROUP BY mes ORDER BY mes
        """)
        resultado[tabela] = cursor.fetchall()
    conn.close()
    return resultado


# Inicializa as tabelas ao importar o modulo
criar_tabelas()
