from datetime import datetime, timezone
from database import conectar, transacao

class Publicacao:
    """Gerencia a publicação e a consulta de conteúdos disponibilizados pelo nutricionista para o paciente.
    
    Tipos aceitos:
        - AVALIACAO
        - ARQUIVO
        - DIETA
    A publicação de dietas permanece sob responsabilidade de models/dieta.py."""
    
    TIPOS_VALIDOS = ("AVALIACAO", "ARQUIVO", "DIETA")
 
    @staticmethod
    def _validar_id(valor, campo="ID"):
        if isinstance(valor, bool):
            raise ValueError(f"{campo} inválido.")
 
        try:
            numero = int(valor)
 
        except (TypeError, ValueError):
            raise ValueError(f"{campo} inválido.")
        
        if numero <= 0 or str(numero) != str(valor).strip():
            raise ValueError(f"{campo} deve ser maior que zero.")
 
        return numero
 
 
    @staticmethod
    def _validar_titulo(titulo, padrao):
        if titulo is None:
            titulo = padrao
 
        if not isinstance(titulo, str):
            raise ValueError("O título deve ser um texto.")

        titulo = titulo.strip()
        
        if not titulo:
            raise ValueError("O título não pode ficar vazio.")
 
        if len(titulo) > 150:
            raise ValueError("O título deve ter no máximo 150 caracteres.")

        return titulo
 
 
    @classmethod
    def _validar_tipo(cls, tipo):
        if not isinstance(tipo, str):
            raise ValueError("Tipo de publicação inválido.")

        tipo = tipo.strip().upper()
 
        if tipo not in cls.TIPOS_VALIDOS:
            raise ValueError("Tipo de publicação não permitido.")
 
        return tipo
 
 
    @staticmethod
    def _data_atual_iso():
        """Padroniza timestamps em UTC ISO-8601 (mesmo padrão de services/auth.py)."""
        return datetime.now(timezone.utc).replace(tzinfo=None).isoformat(timespec="seconds")
 
    
    @staticmethod
    def _registrar_auditoria(conn, usuario_id, acao, entidade, entidade_id, detalhes=None):
        conn.execute(
            """
                    INSERT INTO auditoria (
                        usuario_id, acao, entidade, entidade_id, detalhes
                    )
                    VALUES (?, ?, ?, ?, ?)
                    """,
            (usuario_id, acao, entidade, entidade_id, detalhes),
        )
 
 
    @staticmethod
    def _registrar_notificacao(conn, usuario_paciente_id, titulo, mensagem, tipo, referencia_id):
        if usuario_paciente_id:
            conn.execute(
                """
                        INSERT INTO notificacoes (
                            usuario_id, titulo, mensagem, tipo, referencia_id
                        )
                        VALUES (?, ?, ?, ?, ?)
                        """,
                (usuario_paciente_id, titulo, mensagem, tipo, referencia_id),
            )
 
 
    @staticmethod
    def _obter_nutricionista(conn, nutricionista_id):
        return conn.execute(
            """
                SELECT id, nome, perfil, ativo
                FROM usuarios
                WHERE id = ?
                    AND perfil = 'nutricionista'
                    AND ativo = 1
                """,
            (nutricionista_id,),
        ).fetchone()
 
 
    @staticmethod
    def _obter_paciente(conn, paciente_id):
            return conn.execute(
                """
                        SELECT id, usuario_id, nome, ativo
                        FROM pacientes
                        WHERE id = ?
                            AND ativo = 1
                        """,
                (paciente_id,),
            ).fetchone()
 
 
    @classmethod
    def publicar_avaliacao(cls, avaliacao_id, nutricionista_id, titulo=None,):
        avaliacao_id = cls._validar_id(avaliacao_id, "ID da avaliação")
        nutricionista_id = cls._validar_id(nutricionista_id, "ID do nutricionista")
 
        with transacao() as conn:
            nutricionista = cls._obter_nutricionista(conn, nutricionista_id)
 
            if not nutricionista:
                raise PermissionError("Nutricionista não encontrado ou inativo.")
 
            avaliacao = conn.execute(
                """
                    SELECT
                        a.id,
                        a.paciente_id,
                        a.nutricionista_id,
                        a.estado,
                        p.nome AS nome_paciente,
                        p.usuario_id AS usuario_paciente,
                        p.ativo AS paciente_ativo
                    FROM avaliacoes a
                    INNER JOIN pacientes p ON p.id = a.paciente_id
                    WHERE a.id = ?
                    """,
                (avaliacao_id,),
            ).fetchone()
 
            if not avaliacao:
                raise ValueError("Avaliação não encontrada.")
 
            if avaliacao["nutricionista_id"] != nutricionista_id:
                raise PermissionError("Esta avaliação não pertence a este nutricionista.")
 
            if avaliacao["estado"] != "FINALIZADA":
                raise ValueError("Somente avaliações finalizadas podem ser publicadas.")
 
            if not avaliacao["paciente_ativo"]:
                raise ValueError("O paciente está inativo.")
 
            titulo = cls._validar_titulo(titulo, f"Avaliação nutricional - {avaliacao['nome_paciente']}",)
            agora = cls._data_atual_iso()
            
            existente = conn.execute(
                """
                        SELECT id
                        FROM publicacoes
                        WHERE paciente_id = ?
                            AND nutricionista_id = ?
                            AND tipo = 'AVALIACAO'
                            AND referencia_id = ?
                        ORDER BY id DESC
                        LIMIT 1
                        """,
                (avaliacao["paciente_id"], nutricionista_id, avaliacao_id),
            ).fetchone()

            if existente:
                conn.execute(
                    """
                        UPDATE publicacoes
                        SET titulo = ?, publicada_em = ?, ativa = 1
                        WHERE id = ?
                        """,
                    (titulo, agora, existente["id"]),
                )
 
                publicacao_id = existente["id"]

            else:
                cursor = conn.execute(
                    """
                        INSERT INTO publicacoes (
                            paciente_id,
                            nutricionista_id,
                            tipo,
                            referencia_id,
                            titulo,
                            publicada_em,
                            ativa
                        )
                        VALUES (?, ?, 'AVALIACAO', ?, ?, ?, 1)
                        """,
                        (
 
                            avaliacao["paciente_id"],
                            nutricionista_id,
                            avaliacao_id,
                            titulo,
                            agora,
                        ),
                )
 
                publicacao_id = cursor.lastrowid
            
            conn.execute(
                """
                        UPDATE avaliacoes
                        SET publicada_em = ?
                        WHERE id = ?
                        """,
                (agora, avaliacao_id),
            )
 
            cls._registrar_notificacao(
                conn,
                avaliacao["usuario_paciente"],
                "Nova avaliação publicada",
                f"Sua nutricionista liberou: {titulo}.",
                "AVALIACAO",
                avaliacao_id,
            )
 
            cls._registrar_auditoria(
                conn,
                nutricionista_id,
                "PUBLICAR",
                "AVALIACAO",
                avaliacao_id,
                f"Publicação ID {publicacao_id} liberada para paciente ID{avaliacao['paciente_id']}.",
            )
 
            return publicacao_id
 
 
    @classmethod
    def publicar_arquivo(cls, arquivo_id, nutricionista_id, titulo=None,):
        arquivo_id = cls._validar_id(arquivo_id, "ID do arquivo")
        nutricionista_id = cls._validar_id(nutricionista_id, "ID do nutricionista")
 
        with transacao() as conn:
            nutricionista = cls._obter_nutricionista(conn, nutricionista_id)
 
        if not nutricionista:
            raise PermissionError("Nutricionista não encontrado ou inativo.")

        arquivo = conn.execute(
            """
                SELECT
                    ar.id,
                    ar.paciente_id,
                    ar.nome_arquivo,
                    p.nome AS nome_paciente,
                    p.usuario_id AS usuario_paciente,
                    p.ativo AS paciente_ativo
                FROM arquivos_pacientes ar
                INNER JOIN pacientes p ON p.id = ar.paciente_id
                WHERE ar.id = ?
                """,
            (arquivo_id,),
        ).fetchone()
 
        if not arquivo:
            raise ValueError("Arquivo não encontrado.")
 
        if not arquivo["paciente_ativo"]:
            raise ValueError("O paciente está inativo.")
 
        vinculo = conn.execute(
            """
                SELECT id
                FROM pacientes_nutricionistas
                WHERE paciente_id = ?
                    AND nutricionista_id = ?
                    AND ativo = 1
                LIMIT 1
                """,
            (arquivo["paciente_id"], nutricionista_id),
        ).fetchone()
        
        if not vinculo:
            raise PermissionError("Este paciente não está vinculado a este nutricionista.")
        
        titulo = cls._validar_titulo(titulo, arquivo["nome_arquivo"])
        agora = cls._data_atual_iso()
 
        existente = conn.execute(
            """
                    SELECT id
                    FROM publicacoes
                    WHERE paciente_id = ?
                        AND nutricionista_id = ?
                        AND tipo = 'ARQUIVO'
                        AND referencia_id = ?
                    ORDER BY id DESC
                    LIMIT 1
                    """,
            (arquivo["paciente_id"], nutricionista_id, arquivo_id),
        ).fetchone()

        if existente:
            conn.execute(
                """
                    UPDATE publicacoes
                    SET titulo = ?, publicada_em = ?, ativa = 1
                    WHERE id = ?
                    """,
                (titulo, agora, existente["id"]),
            )
 
            publicacao_id = existente["id"]
        
        else:
            cursor = conn.execute(
                """
                    INSERT INTO publicacoes (
                        paciente_id,
                        nutricionista_id,
                        tipo,
                        referencia_id,
                        titulo,
                        publicada_em,
                        ativa
                    )
                    VALUES (?, ?, 'ARQUIVO', ?, ?, ?, 1)
                    """,
                (arquivo["paciente_id"], nutricionista_id, arquivo_id, titulo, agora,),
            )
    
            publicacao_id = cursor.lastrowid
 
            cls._registrar_notificacao(
                conn,
                arquivo["usuario_paciente"],
                "Novo arquivo compartilhado",
                f"Sua nutricionista compartilhou: {titulo}.",
                "ARQUIVO",
                arquivo_id,
            )
 
            cls._registrar_auditoria(
                conn,
                nutricionista_id,
                "PUBLICAR",
                "ARQUIVO",
                arquivo_id,
                f"Publicação ID {publicacao_id} liberada para paciente ID {arquivo['paciente_id']}.",
            )
 
            return publicacao_id
    @classmethod
    def listar_para_paciente(cls, usuario_id, tipo=None):
        usuario_id = cls._validar_id(usuario_id, "ID do usuário")
        parametros: list[object] = [usuario_id]
        filtro_tipo = ""
 
        if tipo is not None:
            tipo = cls._validar_tipo(tipo)
            filtro_tipo = " AND pub.tipo = ?"
            parametros.append(tipo)
 
        conn = conectar()
 
        try:
            usuario = conn.execute(
                """
                    SELECT id, perfil, ativo
                    FROM usuarios
                    WHERE id = ?
                    """,
                (usuario_id,),
            ).fetchone()
 
            if not usuario or usuario["perfil"] != "paciente":
                raise PermissionError("Acesso permitido somente a pacientes.")
 
            if not usuario["ativo"]:
                raise PermissionError("A conta do paciente está inativa.")

            registros = conn.execute(
                f"""
                    SELECT
                        pub.id,
                        pub.paciente_id,
                        pub.nutricionista_id,
                        pub.tipo,
                        pub.referencia_id,
                        pub.titulo,
                        pub.publicada_em
                    FROM publicacoes pub
                    INNER JOIN pacientes p ON p.id = pub.paciente_id
                    WHERE p.usuario_id = ?
                        AND p.ativo = 1
                        AND pub.ativa = 1
                        {filtro_tipo}
                    ORDER BY pub.publicada_em DESC, pub.id DESC
                    """,
                    parametros,
            ).fetchall()
 
            return [dict(item) for item in registros]
 
        finally:
            conn.close()
 
 
    @classmethod
    def buscar_para_paciente(cls, publicacao_id, usuario_id):
        publicacao_id = cls._validar_id(publicacao_id, "ID da publicação")
        usuario_id = cls._validar_id(usuario_id, "ID do usuário")
 
        conn = conectar()
        
        try:
            publicacao = conn.execute(
                """
                    SELECT
                        pub.id,
                        pub.paciente_id,
                        pub.nutricionista_id,
                        pub.tipo,
                        pub.referencia_id,
                        pub.titulo,
                        pub.publicada_em
                    FROM publicacoes pub
                    INNER JOIN pacientes p ON p.id = pub.paciente_id
                    INNER JOIN usuarios u ON u.id = p.usuario_id
                    WHERE pub.id = ?
                        AND p.usuario_id = ?
                        AND p.ativo = 1
                        AND u.perfil = 'paciente'
                        AND u.ativo = 1
                        AND pub.ativa = 1
                    """,
                (publicacao_id, usuario_id),
            ).fetchone()
        
            if not publicacao:
                raise PermissionError("Publicação não encontrada ou sem permissão de acesso.")
            
            return dict(publicacao)
 
        finally:
            conn.close()


    @classmethod
    def revogar(cls, publicacao_id, nutricionista_id):
        publicacao_id = cls._validar_id(publicacao_id, "ID da publicação")
        nutricionista_id = cls._validar_id(nutricionista_id, "ID do nutricionista")
 
        with transacao() as conn:
            nutricionista = cls._obter_nutricionista(conn, nutricionista_id)
    
            if not nutricionista:
                raise PermissionError("Nutricionista não encontrado ou inativo.")
 
            pub = conn.execute(
                """
                    SELECT id, paciente_id, tipo, referencia_id, ativa
                    FROM publicacoes
                    WHERE id = ?
                        AND nutricionista_id = ?
                    LIMIT 1
                    """,
                (publicacao_id, nutricionista_id),
            ).fetchone()
 
            if not pub or pub["ativa"] != 1:
                raise ValueError("Publicação não encontrada, já revogada ou sem permissão.")
 
            conn.execute(
                """
                    UPDATE publicacoes
                    SET ativa = 0
                    WHERE id = ?
                    """,
                (publicacao_id,),
            )
 
            cls._registrar_auditoria(
                conn,
                nutricionista_id,
                "REVOGAR_PUBLICACAO",
                pub["tipo"],
                pub["referencia_id"],
                f"Publicação ID {publicacao_id} revogada para paciente ID {pub['paciente_id']}.",
            )
    
            return True
 
 
    @classmethod
    def listar_da_nutricionista(cls, nutricionista_id, paciente_id=None, tipo=None, incluir_inativas=False,):
        nutricionista_id = cls._validar_id(nutricionista_id, "ID do nutricionista")
 
        if paciente_id is not None:
            paciente_id = cls._validar_id(paciente_id, "ID do paciente")
 
        if tipo is not None:
            tipo = cls._validar_tipo(tipo)
 
        conn = conectar()
 
        try:
            nutricionista = cls._obter_nutricionista(conn, nutricionista_id)
 
            if not nutricionista:
                raise PermissionError("Nutricionista não encontrado ou inativo.")
 
            filtros = ["pub.nutricionista_id = ?"]
            parametros: list[object] = [nutricionista_id]
 
            if paciente_id is not None:
                filtros.append("pub.paciente_id = ?")
                parametros.append(paciente_id)
 
            if tipo is not None:
                filtros.append("pub.tipo = ?")
                parametros.append(tipo)
 
            if not incluir_inativas:
                filtros.append("pub.ativa = 1")
 
            where = " AND ".join(filtros)
            registros = conn.execute(
                f"""
                    SELECT
                        pub.id,
                        pub.paciente_id,
                        p.nome AS nome_paciente,
                        pub.tipo,
                        pub.referencia_id,
                        pub.titulo,
                        pub.publicada_em,
                        pub.ativa
                    FROM publicacoes pub
                    INNER JOIN pacientes p ON p.id = pub.paciente_id
                    WHERE {where}
                    ORDER BY pub.publicada_em DESC, pub.id DESC
                    """,
                    parametros,
            ).fetchall()
                
            return [dict(item) for item in registros]
        
        finally:
            conn.close()