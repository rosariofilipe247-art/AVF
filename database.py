from contextlib import contextmanager
import sqlite3
from config import BANCO

VERSAO_BANCO = 2

def conectar():
    """Abre uma conexão configurada com o banco de dados."""
    BANCO.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(BANCO), timeout=30)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.execute("PRAGMA journal_mode = WAL;")
    conn.execute("PRAGMA busy_timeout = 30000;")
    return conn

@contextmanager
def transacao():
    """Gerencia uma transação com commit automático, rollback em caso de erro e fechamento da conexão."""

    conn = conectar()
    try:
        conn.execute("BEGIN")
        yield conn
        conn.commit()
    except Exception:
        raise
    finally:
        conn.close()


def colunas_existentes(conn, tabela):
    """Retorna os nomes das colunas de uma tabela existente."""
    resultado = conn.execute(f'PRAGMA table_info("{tabela}")').fetchall()
    return {linha["name"] for linha in resultado}


def adicionar_coluna(conn, tabela, coluna, definicao):
    """Adiciona uma coluna somente se ela ainda não existir. Não remove nem substitui colunas existentes."""

    existentes = colunas_existentes(conn, tabela)
    if coluna not in existentes:
        conn.execute(f'ALTER TABLE"{tabela}" ADD COLUMN "{coluna}" {definicao}')

def migrar_colunas(conn):
    """Atualizações aditivas para ampliar o banco existente. Os dados e as colunas atuais são preservados."""

    adicionar_coluna(conn, "arquivos_pacientes", "categoria", "TEXT")
    adicionar_coluna(conn, "arquivos_pacientes", "tipo_mine", "TEXT")
    adicionar_coluna(conn, "arquivos_pacientes", "hash_sha256", "TEXT")
    adicionar_coluna(conn, "arquivos_pacientes", "enviado_por", "INTEGER")

    adicionar_coluna(conn, "avaliacoes", "publicada_em", "TEXT")

def inicializar_banco():
    """Cria as tabelas do nutri1.0.0 e executa atualizações aditivas. As tabelas e os dados existentes são preservados."""
    conn = conectar()
    try:
        conn.executescript("""
                BEGIN IMMEDIATE;

                CREATE TABLE IF NOT EXISTS usuarios (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nome TEXT NOT NULL,
                    email TEXT NOT NULL UNIQUE,
                    senha_hash TEXT NOT NULL,
                    perfil TEXT NOT NULL,
                    ativo INTEGER NOT NULL DEFAULT 1,
                    criado_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );

                CREATE TABLE IF NOT EXISTS pacientes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    usuario_id INTEGER UNIQUE,
                    nome TEXT NOT NULL,
                    data_nascimento TEXT,
                    sexo TEXT,
                    telefone TEXT,
                    email TEXT,
                    observacoes TEXT,
                    ativo INTEGER NOT NULL DEFAULT 1,
                    criado_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (usuario_id)
                    REFERENCES usuarios(id)
                );

                CREATE TABLE IF NOT EXISTS avaliacoes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    paciente_id INTEGER NOT NULL,
                    nutricionista_id INTEGER NOT NULL,
                    data_avaliacao TEXT NOT NULL,
                    estado TEXT NOT NULL DEFAULT 'RASCUNHO',
                    observacoes TEXT,
                    criado_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    atualizado_em TEXT,
                    FOREIGN KEY (paciente_id)
                        REFERENCES pacientes(id),
                    FOREIGN KEY (nutricionista_id)
                        REFERENCES usuarios(id)
                );

                CREATE TABLE IF NOT EXISTS arquivos_pacientes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    paciente_id INTEGER NOT NULL,
                    avaliacao_id INTEGER,
                    nome_arquivo TEXT NOT NULL,
                    caminho_arquivo TEXT NOT NULL,
                    tamanho_bytes INTEGER NOT NULL,
                    criado_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (paciente_id)
                        REFERENCES pacientes(id) ON DELETE CASCADE,
                    FOREIGN KEY (avaliacao_id)
                        REFERENCES avaliacoes(id) ON DELETE SET NULL
                );

                CREATE TABLE IF NOT EXISTS pacientes_nutricionistas (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    paciente_id INTEGER NOT NULL,
                    nutricionista_id INTEGER NOT NULL,
                    ativo INTEGER NOT NULL DEFAULT 1,
                    criado_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE (paciente_id, nutricionista_id),
                    FOREIGN KEY (paciente_id)
                        REFERENCES pacientes(id),
                    FOREIGN KEY (nutricionista_id)
                        REFERENCES usuarios(id)
                );

                CREATE TABLE IF NOT EXISTS medidas_avaliacao (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    avaliacao_id INTEGER NOT NULL UNIQUE,
                    peso_kg REAL,
                    altura_m REAL,
                    imc REAL,
                    cintura_cm REAL,
                    quadril_cm REAL,
                    abdomen_cm REAL,
                    braco_cm REAL,
                    coxa_cm REAL,
                    percentual_gordura REAL,
                    massa_magra_kg REAL,
                    observacoes TEXT,
                    criado_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    atualizado_em TEXT,
                    FOREIGN KEY (avaliacao_id)
                    REFERENCES avaliacoes(id) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS modelos_avaliacao (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nutricionista_id INTEGER NOT NULL,
                    nome TEXT NOT NULL,
                    descricao TEXT,
                    ativo INTEGER NOT NULL DEFAULT 1,
                    criado_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (nutricionista_id)
                        REFERENCES usuarios(id)
                );

                CREATE TABLE IF NOT EXISTS campos_modelo_avaliacao (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    modelo_id INTEGER NOT NULL,
                    identificador TEXT NOT NULL,
                    rotulo TEXT NOT NULL,
                    tipo TEXT NOT NULL DEFAULT 'texto',
                    obrigatorio INTEGER NOT NULL DEFAULT 0,
                    opcoes TEXT,
                    ordem INTEGER NOT NULL DEFAULT 0,
                    FOREIGN KEY (modelo_id)
                        REFERENCES modelos_avaliacao(id) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS respostas_avaliacao (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    avaliacao_id INTEGER NOT NULL,
                    campo_id INTEGER,
                    identificador TEXT NOT NULL,
                    pergunta TEXT,
                    resposta TEXT,
                    criado_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    atualizado_em TEXT,
                    FOREIGN KEY (avaliacao_id)
                        REFERENCES avaliacoes(id) ON DELETE CASCADE,
                    FOREIGN KEY (campo_id)
                        REFERENCES campos_modelo_avaliacao(id) ON DELETE SET NULL,
                    UNIQUE (avaliacao_id, identificador)
                );

                CREATE TABLE IF NOT EXISTS dietas (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    paciente_id INTEGER NOT NULL,
                    nutricionista_id INTEGER NOT NULL,
                    nome TEXT NOT NULL,
                    descricao TEXT,
                    estado TEXT NOT NULL DEFAULT 'RASCUNHO',
                    versao_atual INTEGER NOT NULL DEFAULT 1,
                    criada_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    atualizada_em TEXT,
                    FOREIGN KEY (paciente_id)
                        REFERENCES pacientes(id),
                    FOREIGN KEY (nutricionista_id)
                        REFERENCES usuarios(id)
                );

                CREATE TABLE IF NOT EXISTS dietas_versoes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    dieta_id INTEGER NOT NULL,
                    numero_versao INTEGER NOT NULL,
                    titulo TEXT,
                    orientacoes_gerais TEXT,
                    observacoes TEXT,
                    estado TEXT NOT NULL DEFAULT 'RASCUNHO',
                    criada_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    publicada_em TEXT,
                    UNIQUE (dieta_id, numero_versao),
                    FOREIGN KEY (dieta_id)
                        REFERENCES dietas(id) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS refeicoes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    versao_id INTEGER NOT NULL,
                    nome TEXT NOT NULL,
                    horario TEXT,
                    descricao TEXT,
                    ordem INTEGER NOT NULL DEFAULT 0,
                    FOREIGN KEY (versao_id)
                        REFERENCES dietas_versoes(id) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS alimentos_refeicao (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    refeicao_id INTEGER NOT NULL,
                    nome TEXT NOT NULL,
                    quantidade REAL,
                    unidade TEXT,
                    medida_caseira TEXT,
                    observacoes TEXT,
                    ordem INTEGER NOT NULL DEFAULT 0,
                    FOREIGN KEY (refeicao_id)
                    REFERENCES refeicoes(id) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS orientacoes_dieta (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    versao_id INTEGER NOT NULL,
                    titulo TEXT,
                    conteudo TEXT NOT NULL,
                    ordem INTEGER NOT NULL DEFAULT 0,
                    FOREIGN KEY (versao_id)
                        REFERENCES dietas_versoes(id) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS conversas (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    paciente_id INTEGER NOT NULL,
                    nutricionista_id INTEGER NOT NULL,
                    ativa INTEGER NOT NULL DEFAULT 1,
                    criada_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE (paciente_id, nutricionista_id),
                    FOREIGN KEY (paciente_id)
                        REFERENCES pacientes(id),
                    FOREIGN KEY (nutricionista_id)
                        REFERENCES usuarios(id)
                );

                CREATE TABLE IF NOT EXISTS mensagens (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    conversa_id INTEGER NOT NULL,
                    remetente_id INTEGER NOT NULL,
                    conteudo TEXT NOT NULL,
                    lida INTEGER NOT NULL DEFAULT 0,
                    enviada_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (conversa_id)
                        REFERENCES conversas(id) ON DELETE CASCADE,
                    FOREIGN KEY (remetente_id)
                        REFERENCES usuarios(id)
                );

                CREATE TABLE IF NOT EXISTS publicacoes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    paciente_id INTEGER NOT NULL,
                    nutricionista_id INTEGER NOT NULL,
                    tipo TEXT NOT NULL,
                    referencia_id INTEGER NOT NULL,
                    titulo TEXT,
                    publicada_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    ativa INTEGER NOT NULL DEFAULT 1,
                    FOREIGN KEY (paciente_id)
                    REFERENCES pacientes(id),
                    FOREIGN KEY (nutricionista_id)
                    REFERENCES usuarios(id)
                );

                CREATE TABLE IF NOT EXISTS sessoes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    usuario_id INTEGER NOT NULL,
                    token_hash TEXT NOT NULL UNIQUE,
                    expira_em TEXT NOT NULL,
                    revogada INTEGER NOT NULL DEFAULT 0,
                    criada_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (usuario_id)
                        REFERENCES usuarios(id) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS recuperacao_senha (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    usuario_id INTEGER NOT NULL,
                    token_hash TEXT NOT NULL UNIQUE,
                    expira_em TEXT NOT NULL,
                    utilizado INTEGER NOT NULL DEFAULT 0,
                    criado_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (usuario_id)
                        REFERENCES usuarios(id) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS auditoria (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    usuario_id INTEGER,
                    acao TEXT NOT NULL,
                    entidade TEXT,
                    entidade_id INTEGER,
                    detalhes TEXT,
                    endereco_ip TEXT,
                    criado_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (usuario_id)
                        REFERENCES usuarios(id) ON DELETE SET NULL
                );

                CREATE TABLE IF NOT EXISTS notificacoes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    usuario_id INTEGER NOT NULL,
                    titulo TEXT NOT NULL,
                    mensagem TEXT NOT NULL,
                    tipo TEXT,
                    referencia_id INTEGER,
                    lida INTEGER NOT NULL DEFAULT 0,
                    criada_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (usuario_id)
                        REFERENCES usuarios(id) ON DELETE CASCADE
                );

                CREATE INDEX IF NOT EXISTS idx_avaliacoes_paciente 
                    ON avaliacoes(paciente_id);
                CREATE INDEX IF NOT EXISTS idx_avaliacoes_nutricionista
                    ON avaliacoes(nutricionista_id);
                CREATE INDEX IF NOT EXISTS idx_arquivos_paciente 
                    ON arquivos_pacientes(paciente_id);
                CREATE INDEX IF NOT EXISTS idx_dietas_paciente 
                    ON dietas(paciente_id);
                CREATE INDEX IF NOT EXISTS idx_dietas_nutricionista
                    ON dietas(nutricionista_id);
                CREATE INDEX IF NOT EXISTS idx_versoes_dieta
                    ON dietas_versoes(dieta_id);
                CREATE INDEX IF NOT EXISTS idx_refeicoes_versao
                    ON refeicoes(versao_id);
                CREATE INDEX IF NOT EXISTS idx_mensagens_conversa
                    ON mensagens(conversa_id);
                CREATE INDEX IF NOT EXISTS idx_publicacoes_paciente
                    ON publicacoes(paciente_id);
                CREATE INDEX IF NOT EXISTS idx_sessoes_usuario
                    ON sessoes(usuario_id);
                CREATE INDEX IF NOT EXISTS idx_auditoria_usuario
                    ON auditoria(usuario_id);
                CREATE INDEX IF NOT EXISTS idx_notificacoes_usuario
                    ON notificacoes(usuario_id);
                CREATE TABLE IF NOT EXISTS controle_versao_banco (
                    id INTEGER PRIMARY KEY,
                    versao INTEGER NOT NULL,
                    atualizado_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                INSERT OR IGNORE INTO controle_versao_banco (id, versao)
                VALUES (1, 1);

                COMMIT;
                """
        )

        conn.execute("BEGIN IMMEDIATE")
        migrar_colunas(conn)
        conn.execute(
            """
                    UPDATE controle_versao_banco
                    SET versao = ?, atualizado_em = CURRENT_TIMESTAMP
                    WHERE id = 1
                    """,
            (VERSAO_BANCO,),
        )
        conn.commit()

    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

if __name__ == "__main__":
    inicializar_banco()
    print("Banco de dados do NutriCare inicializado com sucesso!")
    print(f"Versão: {VERSAO_BANCO}")
    print(f"Arquivo: {BANCO}")   