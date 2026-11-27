from database import conectar, transacao

class Mensagem:

    COLUNAS_CONVERSA = ("id, paciente_id, nutricionista_id, ativo, criada_em")
    COLUNAS_MENSAGEM = ("id, conversa_id, remetente_id, conteudo, lido, enviada_em")

    @staticmethod
    def validar_id(valor, campo="ID"):

        if isinstance(valor, bool):
            raise ValueError(f"{campo} inválido.")

        try:
            numero = int(valor)

        except (TypeError, ValueError):
            raise ValueError(f"{campo} inválido.")

        if numero <= 0 or str(numero) != str(valor).strip():
            raise ValueError(f"{campo} inválido.")

        return numero

    @staticmethod
    def validar_conteudo(conteudo):

        if not isinstance(conteudo, str):
            raise ValueError("A mensagem precisa ser um texto.")

        conteudo = conteudo.strip()

        if not conteudo:
            raise ValueError("A mensagem não pode ficar vazia.")

        if len(conteudo) > 1000000:
            raise ValueError("A mensagem ultrapassou o limite de 1 milhão de caracteres.")

        return conteudo

    @staticmethod
    def obter_usuario_ativo(conn, usuario_id):
        usuario = conn.execute(
            """
                    SELECT id, nome, perfil, ativo
                    FROM usuarios
                    WHERE id = ?
                    LIMIT 1
                    """,
            (usuario_id,)
        ).fetchone()

        if not usuario or usuario["ativo"] != 1:
            raise ValueError("Usuário não encontrado ou inativo.")

        if usuario["perfil"] not in ("nutricionista", "paciente"):
            raise ValueError("Perfil de usuário inválido.")

        return usuario

    @staticmethod
    def obter_conversa_autorizada(conn, conversa_id, usuario_id):    
        conversa = conn.execute(
            """
                 SELECT
                    c.id,
                    c.paciente_id,
                    c.nutricionista_id,
                    c.ativa,
                    c.criada_em,
                    p.usuario_id AS usuario_paciente
                FROM conversas c
                INNER JOIN pacientes p 
                    ON p.id = c.paciente_id
                WHERE c.id = ?
                LIMIT 1
                """,
            (conversa_id,)
        ).fetchone()

        if not conversa:
            raise ValueError("Conversa não encontrada.")

        if conversa["ativo"] != 1:
            raise ValueError("Esta conversa está inativa.")

        if (conversa["nutricionista_id"] != usuario_id and conversa["usuario_paciente"] != usuario_id):
            raise PermissionError("Você não tem autorização para acessar esta conversa.")

        return conversa

    @classmethod
    def obter_ou_criar_conversa(cls, paciente_id, nutricionista_id):
        paciente_id = cls.validar_id(paciente_id, "ID do paciente")
        nutricionista_id = cls.validar_id(nutricionista_id, "ID da nutricionista")

        with transacao() as conn:

            nutricionista = cls.obter_usuario_ativo(conn, nutricionista_id)

            if nutricionista["perfil"] != "nutricionista":
                raise ValueError("O usuário informado não é nutricionista.")

            paciente = conn.execute(
                """
                        SELECT id, usuario_id, ativo
                        FROM pacientes
                        WHERE id = ?
                        LIMIT 1
                        """,
                (paciente_id,)
            ).fetchone()

            if not paciente or paciente["ativo"] != 1:
                raise ValueError("Paciente não encontrado ou inativo.")

            if paciente["usuario_id"] is None:
                raise ValueError("O paciente ainda não possui uma conta de acesso.")

            usuario_paciente = cls.obter_usuario_ativo(conn, paciente["usuario_id"])

            if usuario_paciente["perfil"] != "paciente":
                raise ValueError("A conta vinculada ao paciente possui perfil inválido.")

            conn.execute(
                """
                        INSERT OR IGNORE INTO conversas (
                            paciente_id,
                            nutricionista_id
                        )
                        VALUES (?, ?)
                        """,
                (paciente_id, nutricionista_id)
            )

            conversa = conn.execute(
                f"""
                        SELECT {cls.COLUNAS_CONVERSA}
                        FROM conversas
                        WHERE paciente_id = ?
                            AND nutricionista_id = ?
                        LIMIT 1
                        """,
                (paciente_id, nutricionista_id)
            ).fetchone()

            if not conversa:
                raise RuntimeError("Não foi possível localizar a conversa.")

            if conversa["ativa"] != 1:
                raise ValueError("A conversa está inativa.")

            return dict(conversa)

    @classmethod
    def buscar_conversa(cls, conversa_id, usuario_id):
        conversa_id = cls.validar_id(conversa_id, "ID da conversa")

        usuario_id = cls.validar_id(usuario_id, "ID do usuário")

        conn = conectar()

        try:
            cls.obter_usuario_ativo(conn, usuario_id)

            conversa = cls.obter_conversa_autorizada(conn, conversa_id, usuario_id)
            return dict(conversa)

        finally:
            conn.close()


    @classmethod
    def listar_conversas(cls, usuario_id):
        usuario_id = cls._validar_id(usuario_id, "ID do usuário")

        conn = conectar()

        try:
            usuario = cls._obter_usuario_ativo(conn, usuario_id)
    
            if usuario["perfil"] == "nutricionista":
                conversas = conn.execute(
                    """
                            SELECT
                                c.id,
                                c.paciente_id,
                                c.nutricionista_id,
                                c.ativa,
                                c.criada_em,
                                p.nome AS nome_paciente,

                                (
                                    SELECT m.conteudo
                                    FROM mensagens m
                                    WHERE m.conversa_id = c.id
                                    ORDER BY m.id DESC
                                    LIMIT 1
                                ) AS ultima_mensagem,
 
                                (
                                    SELECT m.enviada_em
                                    FROM mensagens m
                                    WHERE m.conversa_id = c.id
                                    ORDER BY m.id DESC
                                    LIMIT 1
                                ) AS ultima_mensagem_em,
 
                                (
                                    SELECT COUNT(*)
                                    FROM mensagens m
                                    WHERE m.conversa_id = c.id
                                    AND m.remetente_id != ?
                                    AND m.lida = 0
                                ) AS nao_lidas
                            FROM conversas c
                            INNER JOIN pacientes p ON p.id = c.paciente_id
                            WHERE c.nutricionista_id = ? AND c.ativa = 1 ORDER BY ultima_mensagem_em DESC, c.criada_em DESC
                            """,
                    (usuario_id, usuario_id)
                ).fetchall()
            else:
                conversas = conn.execute(
                        """
                                SELECT
                                    c.id,  

                                    c.paciente_id,
                                    c.nutricionista_id,
                                    c.ativa,
                                    c.criada_em,
                                    u.nome AS nome_nutricionista,
                                    (
                                        SELECT m.conteudo
                                        FROM mensagens m
                                        WHERE m.conversa_id = c.id
                                        ORDER BY m.id DESC
                                        LIMIT 1
                                    ) AS ultima_mensagem,
    
                                    (
                                            SELECT m.enviada_em
                                            FROM mensagens m
                                            WHERE m.conversa_id = c.id
                                            ORDER BY m.id DESC
                                            LIMIT 1
                                    ) AS ultima_mensagem_em,
 
                                    (
                                        SELECT COUNT(*)
                                        FROM mensagens m
                                        WHERE m.conversa_id = c.id
                                        AND m.remetente_id != ?
                                        AND m.lida = 0
                                    ) AS nao_lidas
                                FROM conversas c
                                INNER JOIN pacientes p ON p.id = c.paciente_id
                                INNER JOIN usuarios u ON u.id = c.nutricionista_id
                                WHERE p.usuario_id = ? AND c.ativa = 1
                                ORDER BY ultima_mensagem_em DESC,c.criada_em DESC
                                """,
                        (usuario_id, usuario_id)
                    ).fetchall()
 
                return [dict(item) for item in conversas]

        finally:
            conn.close()


    @classmethod
    def enviar(cls, conversa_id, remetente_id, conteudo):
        conversa_id = cls._validar_id(conversa_id, "ID da conversa")
 
        remetente_id = cls._validar_id(remetente_id, "ID do remetente")
 
        conteudo = cls._validar_conteudo(conteudo)
 
        with transacao() as conn:
    
            cls._obter_usuario_ativo(conn, remetente_id)
 
            cls._obter_conversa_autorizada(conn, conversa_id, remetente_id)
 
            cursor = conn.execute(
                """
                    INSERT INTO mensagens (conversa_id, remetente_id, conteudo)
                    VALUES (?, ?, ?)
                    """,
                (conversa_id, remetente_id, conteudo)
            )

            mensagem_id = cursor.lastrowid
            
            mensagem = conn.execute(
                f"""
                    SELECT {cls.COLUNAS_MENSAGEM}
                    FROM mensagens
                    WHERE id = ?
                    """,
                (mensagem_id,)
            ).fetchone()

            return dict(mensagem)
 
 
    @classmethod
    def enviar_para_paciente(cls, paciente_id, nutricionista_id, conteudo):
        conversa = cls.obter_ou_criar_conversa(paciente_id, nutricionista_id)
 
        return cls.enviar(conversa["id"], nutricionista_id, conteudo)


    @classmethod
    def listar_mensagens(cls, conversa_id, usuario_id, marcar_como_lidas=True):
        conversa_id = cls._validar_id(conversa_id, "ID da conversa")
 
        usuario_id = cls._validar_id(usuario_id, "ID do usuário")
 
        if not isinstance(marcar_como_lidas, bool):
            raise ValueError("O parâmetro marcar_como_lidas precisa ser booleano.")
        
        if marcar_como_lidas:
            
            with transacao() as conn:
 
                cls._obter_usuario_ativo(conn, usuario_id)
                cls._obter_conversa_autorizada(conn, conversa_id, usuario_id)
            
                conn.execute(
                    """
                            UPDATE mensagens
                            SET lida = 1
                            WHERE conversa_id = ? AND remetente_id != ? AND lida = 0
                            """,
                    (conversa_id, usuario_id)
                )

                mensagens = conn.execute(
                    f"""
                            SELECT {cls.COLUNAS_MENSAGEM}
                            FROM mensagens
                            WHERE conversa_id = ?
                            ORDER BY id ASC
                            """,
                    (conversa_id,)
                ).fetchall()
 
                return [dict(item) for item in mensagens]
 
        conn = conectar()
        
        try:
            cls._obter_usuario_ativo(conn, usuario_id)
 
            cls._obter_conversa_autorizada(conn, conversa_id, usuario_id)
    
            mensagens = conn.execute(
                f"""
                        SELECT {cls.COLUNAS_MENSAGEM}
                        FROM mensagens
                        WHERE conversa_id = ?
                        ORDER BY id ASC
                        """,
                (conversa_id,)
            ).fetchall()
 
            return [dict(item) for item in mensagens]
 
        finally:
            conn.close()


    @classmethod
    def marcar_como_lida(cls, mensagem_id, usuario_id):
        mensagem_id = cls._validar_id(mensagem_id, "ID da mensagem")
        
        usuario_id = cls._validar_id(usuario_id, "ID do usuário")
 
        with transacao() as conn:

            cls._obter_usuario_ativo(conn, usuario_id)
 
            mensagem = conn.execute(
                """
                        SELECT id, conversa_id, remetente_id, lida
                        FROM mensagens
                        WHERE id = ?
                        LIMIT 1
                        """,
                (mensagem_id,)
            ).fetchone()
 
            if not mensagem:
                raise ValueError("Mensagem não encontrada.")
 
            cls._obter_conversa_autorizada(conn, mensagem["conversa_id"], usuario_id)
 
            if mensagem["remetente_id"] == usuario_id:
                raise ValueError("Não é possível marcar sua própria mensagem como recebida.")
 
            conn.execute(
                """
                        UPDATE mensagens
                        SET lida = 1
                        WHERE id = ?
                        """,
                (mensagem_id,)
            )
            
            return True


    @classmethod
    def contar_nao_lidas(cls, usuario_id, conversa_id=None):
        usuario_id = cls._validar_id(usuario_id, "ID do usuário")
 
        conn = conectar()
        
        try:
            usuario = cls._obter_usuario_ativo(conn, usuario_id)

            if usuario["perfil"] == "nutricionista":
                filtro = """c.nutricionista_id = ?"""
 
            else:
                filtro = """p.usuario_id = ?"""
                
            parametros = [usuario_id]
 
            if conversa_id is not None:
                conversa_id = cls._validar_id(conversa_id, "ID da conversa")
                
                cls._obter_conversa_autorizada(conn, conversa_id, usuario_id)
                
                filtro += " AND c.id = ?"
                parametros.append(conversa_id)
 
            resultado = conn.execute(
                f"""
                        SELECT COUNT(*) AS total
                        FROM mensagens m
                        INNER JOIN conversas c ON c.id = m.conversa_id
                        INNER JOIN pacientes p ON p.id = c.paciente_id
                        WHERE {filtro}
                        AND c.ativa = 1
                        AND m.remetente_id != ?
                        AND m.lida = 0
                        """,
                (*parametros, usuario_id)
            ).fetchone()
        
            return resultado["total"]
        
        finally:
            conn.close()


    @classmethod
    def desativar_conversa(cls, conversa_id, nutricionista_id):
        conversa_id = cls._validar_id(conversa_id, "ID da conversa")
 
        nutricionista_id = cls._validar_id(nutricionista_id, "ID da nutricionista")
 
        with transacao() as conn:
 
            nutricionista = cls._obter_usuario_ativo(conn, nutricionista_id)
 
            if nutricionista["perfil"] != "nutricionista":
                raise PermissionError("Somente a nutricionista pode desativar conversas.")
 
            conversa = conn.execute(
                """
                        SELECT id, nutricionista_id, ativa
                        FROM conversas
                        WHERE id = ?
                        LIMIT 1
                        """,
                (conversa_id,)
            ).fetchone()
 
            if not conversa:
                raise ValueError("Conversa não encontrada.")
 
            if conversa["nutricionista_id"] != nutricionista_id:
                raise PermissionError("Você não pode alterar esta conversa.")
        
            if conversa["ativa"] != 1:
                raise ValueError("A conversa já está inativa.")
            
            conn.execute(
                """
                        UPDATE conversas
                        SET ativa = 0
                        WHERE id = ?
                        """,
                (conversa_id,)
            )
 
            return True