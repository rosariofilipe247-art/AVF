
from __future__ import annotations

from datetime import date, datetime, timedelta
from typing import Any
import math

import flet as ft

from database import conectar
from views.componentes import (
    COR_VERDE_ESCURO,
    COR_VERDE_MEDIO,
    COR_VERDE_MENTA,
    COR_DOURADO,
    COR_ROSA_VIBRANTE,
    COR_BRANCO,
    COR_TEXTO,
    COR_TEXTO_SUAVE,
    COR_BORDA,
    mostrar_aviso,
    criar_cartao,
    construir_layout_principal,
)


# Indicadores disponíveis para nutricionista e paciente.
INDICADORES = {
    "peso_kg": {
        "titulo": "Evolução do peso",
        "unidade": "kg",
        "cor": COR_VERDE_MEDIO,
    },
    "altura_m": {
        "titulo": "Altura",
        "unidade": "m",
        "cor": COR_DOURADO,
    },
    "imc": {
        "titulo": "Evolução do IMC",
        "unidade": "kg/m²",
        "cor": COR_DOURADO,
    },
    "percentual_gordura": {
        "titulo": "Percentual de gordura",
        "unidade": "%",
        "cor": COR_ROSA_VIBRANTE,
    },
    "massa_magra_kg": {
        "titulo": "Evolução da massa magra",
        "unidade": "kg",
        "cor": COR_VERDE_MEDIO,
    },
    "pescoco_cm": {
        "titulo": "Medida do pescoço",
        "unidade": "cm",
        "cor": COR_DOURADO,
    },
    "ombros_cm": {
        "titulo": "Medida dos ombros",
        "unidade": "cm",
        "cor": COR_VERDE_MEDIO,
    },
    "torax_cm": {
        "titulo": "Medida do tórax / peitoral",
        "unidade": "cm",
        "cor": COR_ROSA_VIBRANTE,
    },
    "cintura_cm": {
        "titulo": "Medida da cintura",
        "unidade": "cm",
        "cor": COR_VERDE_MEDIO,
    },
    "abdomen_cm": {
        "titulo": "Medida do abdômen",
        "unidade": "cm",
        "cor": COR_DOURADO,
    },
    "quadril_cm": {
        "titulo": "Medida do quadril",
        "unidade": "cm",
        "cor": COR_ROSA_VIBRANTE,
    },
    "braco_direito_cm": {
        "titulo": "Braço direito",
        "unidade": "cm",
        "cor": COR_VERDE_MEDIO,
    },
    "braco_esquerdo_cm": {
        "titulo": "Braço esquerdo",
        "unidade": "cm",
        "cor": COR_DOURADO,
    },
    "antebraco_direito_cm": {
        "titulo": "Antebraço direito",
        "unidade": "cm",
        "cor": COR_ROSA_VIBRANTE,
    },
    "antebraco_esquerdo_cm": {
        "titulo": "Antebraço esquerdo",
        "unidade": "cm",
        "cor": COR_VERDE_MEDIO,
    },
    "coxa_direita_cm": {
        "titulo": "Coxa direita",
        "unidade": "cm",
        "cor": COR_DOURADO,
    },
    "coxa_esquerda_cm": {
        "titulo": "Coxa esquerda",
        "unidade": "cm",
        "cor": COR_ROSA_VIBRANTE,
    },
    "panturrilha_direita_cm": {
        "titulo": "Panturrilha direita",
        "unidade": "cm",
        "cor": COR_VERDE_MEDIO,
    },
    "panturrilha_esquerda_cm": {
        "titulo": "Panturrilha esquerda",
        "unidade": "cm",
        "cor": COR_DOURADO,
    },
    # Campos antigos mantidos para compatibilidade.
    "braco_cm": {
        "titulo": "Braço",
        "unidade": "cm",
        "cor": COR_VERDE_MEDIO,
    },
    "coxa_cm": {
        "titulo": "Coxa",
        "unidade": "cm",
        "cor": COR_ROSA_VIBRANTE,
    },
}


CIRCUNFERENCIAS = {
    "pescoco_cm": "Pescoço",
    "ombros_cm": "Ombros",
    "torax_cm": "Tórax / Peitoral",
    "cintura_cm": "Cintura",
    "abdomen_cm": "Abdômen",
    "quadril_cm": "Quadril",
    "braco_direito_cm": "Braço direito",
    "braco_esquerdo_cm": "Braço esquerdo",
    "antebraco_direito_cm": "Antebraço direito",
    "antebraco_esquerdo_cm": "Antebraço esquerdo",
    "coxa_direita_cm": "Coxa direita",
    "coxa_esquerda_cm": "Coxa esquerda",
    "panturrilha_direita_cm": "Panturrilha direita",
    "panturrilha_esquerda_cm": "Panturrilha esquerda",
    "braco_cm": "Braço (registro antigo)",
    "coxa_cm": "Coxa (registro antigo)",
}


PERIODOS = {
    "Todo o período": None,
    "Últimos 30 dias": 30,
    "Últimos 3 meses": 90,
    "Últimos 6 meses": 180,
    "Último ano": 365,
}


def _numero_valido(valor: Any) -> bool:
    if valor is None or isinstance(valor, bool):
        return False

    try:
        return math.isfinite(float(valor))
    except (TypeError, ValueError):
        return False


def _formatar_data(valor: str) -> str:
    try:
        return datetime.strptime(
            str(valor)[:10], "%Y-%m-%d"
        ).strftime("%d/%m/%Y")
    except (TypeError, ValueError):
        return str(valor or "Data não informada")


def _obter_id_nutricionista(usuario: dict) -> int:
    identificador = usuario.get("id") or usuario.get("usuario_id")

    if (
        isinstance(identificador, bool)
        or not isinstance(identificador, int)
        or identificador <= 0
    ):
        raise ValueError(
            "Não foi possível identificar a nutricionista conectada."
        )

    return identificador


def _obter_id_paciente(usuario: dict) -> int:
    identificador = (
        usuario.get("paciente_id")
        or usuario.get("id")
        or usuario.get("usuario_id")
    )

    if (
        isinstance(identificador, bool)
        or not isinstance(identificador, int)
        or identificador <= 0
    ):
        raise ValueError(
            "Não foi possível identificar o paciente conectado."
        )

    return identificador


def _eh_paciente(usuario: dict) -> bool:
    perfil = (
        usuario.get("perfil")
        or usuario.get("tipo")
        or usuario.get("tipo_usuario")
        or ""
    )

    return str(perfil).strip().lower() == "paciente"


def _buscar_pacientes(nutricionista_id: int) -> list[dict]:
    """Lista pacientes vinculados a avaliações da nutricionista."""
    conn = conectar()

    try:
        linhas = conn.execute(
            """
            SELECT DISTINCT p.id, p.nome
            FROM pacientes AS p
            INNER JOIN avaliacoes AS a
                ON a.paciente_id = p.id
            WHERE a.nutricionista_id = ?
              AND p.ativo = 1
            ORDER BY p.nome COLLATE NOCASE
            """,
            (nutricionista_id,),
        ).fetchall()

        return [dict(linha) for linha in linhas]

    finally:
        conn.close()


def _buscar_historico(
    paciente_id: int,
    nutricionista_id: int,
    dias: int | None = None,
) -> list[dict]:
    """
    Busca avaliações finalizadas diretamente na tabela avaliacoes.

    As medidas são colunas da própria tabela, conforme o model Avaliacao.
    """

    campos_medidas = ", ".join(
        f"a.{campo}" for campo in INDICADORES
    )

    sql = f"""
        SELECT
            a.id AS avaliacao_id,
            a.paciente_id,
            a.nutricionista_id,
            a.data_avaliacao,
            a.estado,
            {campos_medidas}
        FROM avaliacoes AS a
        WHERE a.paciente_id = ?
          AND a.nutricionista_id = ?
          AND a.estado = 'FINALIZADA'
    """

    parametros: list[Any] = [
        paciente_id,
        nutricionista_id,
    ]

    if dias is not None:
        data_limite = (
            date.today() - timedelta(days=dias)
        ).isoformat()

        sql += " AND a.data_avaliacao >= ?"
        parametros.append(data_limite)

    sql += " ORDER BY a.data_avaliacao ASC, a.id ASC"

    conn = conectar()

    try:
        linhas = conn.execute(sql, parametros).fetchall()
        return [dict(linha) for linha in linhas]

    finally:
        conn.close()


def _buscar_historico_paciente(
    paciente_id: int,
    dias: int | None = None,
) -> list[dict]:
    """
    Busca somente avaliações finalizadas do próprio paciente.
    Não recebe nem permite escolher outro paciente.
    """

    campos_medidas = ", ".join(
        f"a.{campo}" for campo in INDICADORES
    )

    sql = f"""
        SELECT
            a.id AS avaliacao_id,
            a.paciente_id,
            a.data_avaliacao,
            a.estado,
            {campos_medidas}
        FROM avaliacoes AS a
        WHERE a.paciente_id = ?
          AND a.estado = 'FINALIZADA'
    """

    parametros: list[Any] = [paciente_id]

    if dias is not None:
        data_limite = (
            date.today() - timedelta(days=dias)
        ).isoformat()

        sql += " AND a.data_avaliacao >= ?"
        parametros.append(data_limite)

    sql += " ORDER BY a.data_avaliacao ASC, a.id ASC"

    conn = conectar()

    try:
        linhas = conn.execute(sql, parametros).fetchall()
        return [dict(linha) for linha in linhas]

    finally:
        conn.close()


def _criar_estado_vazio(
    mensagem: str,
    icone: str = "insert_chart_outlined",
):
    return ft.Container(
        content=ft.Column(
            [
                ft.Icon(
                    icone,
                    size=34,
                    color=COR_TEXTO_SUAVE,
                ),
                ft.Text(
                    mensagem,
                    color=COR_TEXTO_SUAVE,
                    size=13,
                    text_align=ft.TextAlign.CENTER,
                ),
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            alignment=ft.MainAxisAlignment.CENTER,
            spacing=10,
        ),
        height=180,
        alignment=ft.alignment.center,
        padding=18,
    )


def _criar_grafico_linha(
    registros: list[dict],
    campo: str,
    cor: str,
    unidade: str,
    titulo: str,
):
    pontos = []

    for indice, registro in enumerate(registros):
        valor = registro.get(campo)

        if not _numero_valido(valor):
            continue

        numero = float(valor)

        pontos.append(
            ft.LineChartDataPoint(
                indice,
                numero,
                tooltip=(
                    f"{_formatar_data(registro.get('data_avaliacao'))}: "
                    f"{numero:.2f} {unidade}"
                ),
            )
        )

    if not pontos:
        return _criar_estado_vazio(
            "Ainda não existem medidas registradas para este indicador."
        )

    valores = [ponto.y for ponto in pontos]
    menor = min(valores)
    maior = max(valores)

    amplitude = maior - menor
    margem = (
        amplitude * 0.15
        if amplitude
        else max(abs(maior) * 0.08, 1)
    )

    serie = ft.LineChartData(
        data_points=pontos,
        stroke_width=3,
        color=cor,
        curved=True,
        stroke_cap_round=True,
        point=True,
    )

    try:
        grafico = ft.LineChart(
            data_series=[serie],
            min_y=menor - margem,
            max_y=maior + margem,
            min_x=0,
            max_x=max(len(registros) - 1, 1),
            expand=True,
            height=230,
            left_axis=ft.ChartAxis(
                labels_size=38,
                title=ft.Text(
                    unidade,
                    size=10,
                    color=COR_TEXTO_SUAVE,
                ),
            ),
            bottom_axis=ft.ChartAxis(labels_size=35),
            border=ft.Border(
                left=ft.BorderSide(1, COR_BORDA),
                bottom=ft.BorderSide(1, COR_BORDA),
                top=ft.BorderSide(0, COR_BORDA),
                right=ft.BorderSide(0, COR_BORDA),
            ),
            horizontal_grid_lines=ft.ChartGridLines(
                interval=max(
                    (maior + margem - (menor - margem)) / 4,
                    0.1,
                ),
                color=COR_BORDA,
                width=1,
            ),
            tooltip_bgcolor=COR_VERDE_ESCURO,
        )

    except Exception:
        grafico = ft.LineChart(
            data_series=[serie],
            min_y=menor - margem,
            max_y=maior + margem,
            min_x=0,
            max_x=max(len(registros) - 1, 1),
            expand=True,
            height=230,
        )

    legenda = ft.Row(
        [
            ft.Container(
                width=9,
                height=9,
                bgcolor=cor,
                border_radius=10,
            ),
            ft.Text(
                titulo,
                size=12,
                color=COR_TEXTO_SUAVE,
                expand=True,
            ),
            ft.Text(
                f"{valores[-1]:.2f} {unidade}",
                size=13,
                weight=ft.FontWeight.BOLD,
                color=COR_TEXTO,
            ),
        ],
        spacing=7,
    )

    return ft.Column(
        [legenda, grafico],
        spacing=8,
    )


def _criar_grafico_circunferencias(
    registros: list[dict],
):
    series = []

    cores = [
        COR_VERDE_MEDIO,
        COR_DOURADO,
        COR_ROSA_VIBRANTE,
        "#688EAD",
        "#8B78A8",
    ]

    encontrou = False

    for indice_campo, (campo, rotulo) in enumerate(
        CIRCUNFERENCIAS.items()
    ):
        pontos = []

        for indice_registro, registro in enumerate(registros):
            valor = registro.get(campo)

            if not _numero_valido(valor):
                continue

            pontos.append(
                ft.LineChartDataPoint(
                    indice_registro,
                    float(valor),
                    tooltip=(
                        f"{rotulo} — "
                        f"{_formatar_data(registro.get('data_avaliacao'))}: "
                        f"{float(valor):.1f} cm"
                    ),
                )
            )

        if pontos:
            encontrou = True

            series.append(
                ft.LineChartData(
                    data_points=pontos,
                    stroke_width=2.5,
                    color=cores[indice_campo % len(cores)],
                    curved=False,
                    point=True,
                    stroke_cap_round=True,
                )
            )

    if not encontrou:
        return _criar_estado_vazio(
            "Ainda não existem circunferências registradas."
        )

    todos_valores = [
        ponto.y
        for serie in series
        for ponto in serie.data_points
    ]

    menor = min(todos_valores)
    maior = max(todos_valores)

    margem = (
        (maior - menor) * 0.15
        if maior != menor
        else max(abs(maior) * 0.08, 1)
    )

    try:
        grafico = ft.LineChart(
            data_series=series,
            min_y=menor - margem,
            max_y=maior + margem,
            min_x=0,
            max_x=max(len(registros) - 1, 1),
            expand=True,
            height=280,
            left_axis=ft.ChartAxis(labels_size=38),
            bottom_axis=ft.ChartAxis(labels_size=35),
            horizontal_grid_lines=ft.ChartGridLines(
                interval=max(
                    (maior + margem - (menor - margem)) / 4,
                    1,
                ),
                color=COR_BORDA,
                width=1,
            ),
        )

    except Exception:
        grafico = ft.LineChart(
            data_series=series,
            min_y=menor - margem,
            max_y=maior + margem,
            min_x=0,
            max_x=max(len(registros) - 1, 1),
            expand=True,
            height=280,
        )

    itens_legenda = []

    for indice_campo, (campo, rotulo) in enumerate(
        CIRCUNFERENCIAS.items()
    ):
        possui_valor = any(
            _numero_valido(registro.get(campo))
            for registro in registros
        )

        if possui_valor:
            cor = cores[indice_campo % len(cores)]

            itens_legenda.append(
                ft.Row(
                    [
                        ft.Container(
                            width=9,
                            height=9,
                            bgcolor=cor,
                            border_radius=10,
                        ),
                        ft.Text(
                            rotulo,
                            size=11,
                            color=COR_TEXTO_SUAVE,
                        ),
                    ],
                    spacing=5,
                )
            )

    legenda = ft.Wrap(
        spacing=14,
        run_spacing=8,
        controls=itens_legenda,
    )

    return ft.Column(
        [legenda, grafico],
        spacing=10,
    )


def _criar_resumo_item(rotulo: str, valor: str):
    return ft.Container(
        content=ft.Column(
            [
                ft.Text(
                    rotulo,
                    size=11,
                    color=COR_TEXTO_SUAVE,
                ),
                ft.Text(
                    valor,
                    size=17,
                    weight=ft.FontWeight.BOLD,
                    color=COR_VERDE_ESCURO,
                ),
            ],
            spacing=4,
        ),
        padding=ft.padding.symmetric(
            horizontal=15,
            vertical=11,
        ),
        bgcolor=COR_VERDE_MENTA,
        border_radius=12,
        expand=True,
    )


def _criar_historico(
    registros: list[dict],
    indicador: str,
):
    linhas = []

    for registro in reversed(registros):
        if indicador == "circunferencias":
            valores = [
                f"{rotulo}: {float(registro[campo]):.1f} cm"
                for campo, rotulo in CIRCUNFERENCIAS.items()
                if _numero_valido(registro.get(campo))
            ]

            descricao = (
                " • ".join(valores)
                if valores
                else "Sem circunferências registradas"
            )

        else:
            valor = registro.get(indicador)
            definicao = INDICADORES[indicador]

            descricao = (
                f"{float(valor):.2f} {definicao['unidade']}"
                if _numero_valido(valor)
                else "Sem valor registrado"
            )

        linhas.append(
            ft.Row(
                [
                    ft.Text(
                        _formatar_data(
                            registro.get("data_avaliacao")
                        ),
                        size=12,
                        color=COR_TEXTO,
                        weight=ft.FontWeight.W_600,
                    ),
                    ft.Container(
                        content=ft.Text(
                            descricao,
                            size=12,
                            color=COR_TEXTO_SUAVE,
                            text_align=ft.TextAlign.RIGHT,
                        ),
                        expand=True,
                    ),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                vertical_alignment=ft.CrossAxisAlignment.START,
            )
        )

    return criar_cartao(
        ft.Column(
            [
                ft.Text(
                    "Histórico das avaliações",
                    size=15,
                    weight=ft.FontWeight.BOLD,
                    color=COR_VERDE_ESCURO,
                ),
                ft.Column(
                    linhas,
                    spacing=12,
                ),
            ],
            spacing=12,
        ),
        padding=18,
    )


def construir_tela_graficos(
    page: ft.Page,
    usuario: dict,
    ao_trocar_aba=None,
    ao_sair=None,
):
    """
    Tela de evolução nutricional.

    Nutricionista:
        Seleciona um paciente e consulta suas avaliações finalizadas.

    Paciente:
        Consulta exclusivamente a própria evolução.
    """

    eh_paciente = _eh_paciente(usuario)

    try:
        if eh_paciente:
            paciente_id = _obter_id_paciente(usuario)
            nutricionista_id = None
            pacientes = []
        else:
            nutricionista_id = _obter_id_nutricionista(usuario)
            paciente_id = None
            pacientes = _buscar_pacientes(nutricionista_id)

    except Exception as erro:
        mostrar_aviso(page, str(erro), "erro")
        return ft.Container()

    paciente_selecionado = {"id": paciente_id}
    historico_atual: list[dict] = []

    indicador_selecionado = {"valor": "peso_kg"}
    periodo_selecionado = {"valor": "Todo o período"}

    titulo = ft.Text(
        "Minha evolução" if eh_paciente else "Gráficos de evolução",
        size=23,
        weight=ft.FontWeight.BOLD,
        color=COR_VERDE_ESCURO,
    )

    subtitulo = ft.Text(
        (
            "Acompanhe suas medidas e resultados ao longo do tempo."
            if eh_paciente
            else "Acompanhe a evolução dos pacientes a partir das avaliações registradas."
        ),
        size=13,
        color=COR_TEXTO_SUAVE,
    )

    area_graficos = ft.Column(spacing=14)
    resumo = ft.Row(
        wrap=True,
        spacing=10,
        run_spacing=10,
    )

    opcoes_indicadores = [
        ft.dropdown.Option(
            key="peso_kg",
            text="Peso",
        ),
        ft.dropdown.Option(
            key="altura_m",
            text="Altura",
        ),
        ft.dropdown.Option(
            key="imc",
            text="IMC",
        ),
        ft.dropdown.Option(
            key="percentual_gordura",
            text="Percentual de gordura",
        ),
        ft.dropdown.Option(
            key="massa_magra_kg",
            text="Massa magra",
        ),
    ]

    opcoes_indicadores.extend(
        ft.dropdown.Option(
            key=campo,
            text=definicao["titulo"],
        )
        for campo, definicao in INDICADORES.items()
        if campo not in {
            "peso_kg",
            "altura_m",
            "imc",
            "percentual_gordura",
            "massa_magra_kg",
        }
    )

    opcoes_indicadores.append(
        ft.dropdown.Option(
            key="circunferencias",
            text="Comparação de circunferências",
        )
    )

    campo_indicador = ft.Dropdown(
        label="Indicador",
        value="peso_kg",
        options=opcoes_indicadores,
        expand=True,
        border_color=COR_BORDA,
        focused_border_color=COR_VERDE_MEDIO,
        bgcolor=COR_BRANCO,
        text_size=13,
        on_change=lambda e: selecionar_indicador(
            e.control.value
        ),
    )

    campo_periodo = ft.Dropdown(
        label="Período",
        value="Todo o período",
        options=[
            ft.dropdown.Option(
                key=nome,
                text=nome,
            )
            for nome in PERIODOS
        ],
        expand=True,
        border_color=COR_BORDA,
        focused_border_color=COR_VERDE_MEDIO,
        bgcolor=COR_BRANCO,
        text_size=13,
        on_change=lambda e: selecionar_periodo(
            e.control.value
        ),
    )

    campo_paciente = None

    if not eh_paciente:
        opcoes_pacientes = [
            ft.dropdown.Option(
                key=str(paciente["id"]),
                text=paciente["nome"],
            )
            for paciente in pacientes
        ]

        campo_paciente = ft.Dropdown(
            label="Paciente",
            hint_text="Selecione um paciente",
            options=opcoes_pacientes,
            expand=True,
            border_color=COR_BORDA,
            focused_border_color=COR_VERDE_MEDIO,
            bgcolor=COR_BRANCO,
            text_size=13,
            on_change=lambda e: selecionar_paciente(
                e.control.value
            ),
        )

        if not pacientes:
            campo_paciente.disabled = True

    def atualizar_resumo():
        resumo.controls.clear()

        resumo.controls.append(
            _criar_resumo_item(
                "Avaliações no período",
                str(len(historico_atual)),
            )
        )

        if not historico_atual:
            return

        indicadores_resumo = (
            ("peso_kg", "Peso mais recente", "kg"),
            ("imc", "IMC mais recente", ""),
            (
                "percentual_gordura",
                "Gordura corporal",
                "%",
            ),
            (
                "massa_magra_kg",
                "Massa magra",
                "kg",
            ),
        )

        for campo, rotulo, unidade in indicadores_resumo:
            valores = [
                registro.get(campo)
                for registro in reversed(historico_atual)
                if _numero_valido(registro.get(campo))
            ]

            valor = (
                f"{float(valores[0]):.1f} {unidade}".strip()
                if valores
                else "—"
            )

            resumo.controls.append(
                _criar_resumo_item(rotulo, valor)
            )

    def carregar_historico():
        if paciente_selecionado["id"] is None:
            historico_atual.clear()
            return

        dias = PERIODOS.get(
            periodo_selecionado["valor"]
        )

        if eh_paciente:
            dados = _buscar_historico_paciente(
                paciente_selecionado["id"],
                dias,
            )
        else:
            dados = _buscar_historico(
                paciente_selecionado["id"],
                nutricionista_id,
                dias,
            )

        historico_atual.clear()
        historico_atual.extend(dados)

    def atualizar_graficos():
        area_graficos.controls.clear()

        if paciente_selecionado["id"] is None:
            area_graficos.controls.append(
                _criar_estado_vazio(
                    "Selecione um paciente para visualizar os gráficos."
                )
            )
            atualizar_resumo()
            page.update()
            return

        if not historico_atual:
            area_graficos.controls.append(
                _criar_estado_vazio(
                    "Ainda não há avaliações finalizadas neste período."
                )
            )
            atualizar_resumo()
            page.update()
            return

        indicador = indicador_selecionado["valor"]

        if indicador == "circunferencias":
            conteudo_grafico = (
                _criar_grafico_circunferencias(
                    historico_atual
                )
            )
            titulo_grafico = (
                "Comparação das circunferências"
            )

        else:
            definicao = INDICADORES[indicador]

            conteudo_grafico = _criar_grafico_linha(
                historico_atual,
                indicador,
                definicao["cor"],
                definicao["unidade"],
                definicao["titulo"],
            )

            titulo_grafico = definicao["titulo"]

        area_graficos.controls.append(
            ft.Container(
                content=ft.Column(
                    [
                        ft.Text(
                            titulo_grafico,
                            size=16,
                            weight=ft.FontWeight.BOLD,
                            color=COR_VERDE_ESCURO,
                        ),
                        conteudo_grafico,
                    ],
                    spacing=12,
                ),
                bgcolor=COR_BRANCO,
                padding=18,
                border=ft.border.all(1, COR_BORDA),
                border_radius=16,
            )
        )

        area_graficos.controls.append(
            _criar_historico(
                historico_atual,
                indicador,
            )
        )

        atualizar_resumo()
        page.update()

    def selecionar_paciente(valor):
        if not valor:
            paciente_selecionado["id"] = None
        else:
            paciente_selecionado["id"] = int(valor)

        try:
            carregar_historico()
            atualizar_graficos()

        except Exception as erro:
            mostrar_aviso(
                page,
                f"Não foi possível carregar os gráficos: {erro}",
                "erro",
            )

    def selecionar_indicador(valor):
        if valor not in INDICADORES and valor != "circunferencias":
            return

        indicador_selecionado["valor"] = valor
        atualizar_graficos()

    def selecionar_periodo(valor):
        if valor not in PERIODOS:
            return

        periodo_selecionado["valor"] = valor

        try:
            carregar_historico()
            atualizar_graficos()

        except Exception as erro:
            mostrar_aviso(
                page,
                f"Não foi possível atualizar o período: {erro}",
                "erro",
            )

    controles_filtro = []

    if campo_paciente is not None:
        controles_filtro.append(
            ft.Container(
                content=campo_paciente,
                col={"xs": 12, "md": 5},
            )
        )

    controles_filtro.extend(
        [
            ft.Container(
                content=campo_indicador,
                col={
                    "xs": 12,
                    "md": 5 if eh_paciente else 4,
                },
            ),
            ft.Container(
                content=campo_periodo,
                col={"xs": 12, "md": 2 if eh_paciente else 3},
            ),
        ]
    )

    filtros = ft.Container(
        content=ft.ResponsiveRow(
            controles_filtro,
            spacing=10,
            run_spacing=8,
        ),
        padding=16,
        bgcolor=COR_BRANCO,
        border=ft.border.all(1, COR_BORDA),
        border_radius=15,
    )

    conteudo = ft.Column(
        [
            ft.Column(
                [titulo, subtitulo],
                spacing=5,
            ),
            filtros,
            resumo,
            area_graficos,
        ],
        spacing=16,
        expand=True,
        scroll=ft.ScrollMode.AUTO,
    )

    # Carrega automaticamente o histórico do paciente.
    if eh_paciente:
        try:
            carregar_historico()
            atualizar_graficos()
        except Exception as erro:
            mostrar_aviso(
                page,
                f"Não foi possível carregar sua evolução: {erro}",
                "erro",
            )
    else:
        atualizar_graficos()

    return construir_layout_principal(
        page=page,
        usuario=usuario,
        aba_ativa="graficos",
        conteudo_principal=conteudo,
        ao_trocar_aba=ao_trocar_aba,
        ao_sair=ao_sair,
    )
