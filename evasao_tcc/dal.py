"""
dal.py
------
Camada de acesso a dados (Data Access Layer) do Dashboard de Matrículas & Evasão.

Responsável por toda comunicação com o banco PostgreSQL. Nenhuma query SQL
deve existir fora deste módulo — isso centraliza as decisões de performance
e facilita substituir o banco no futuro sem tocar no restante da aplicação.

Convenções adotadas:
    - Todos os métodos recebem `filtros: Dict[str, List[Any]]`, que representa
      as seleções ativas do usuário no painel de filtros.
    - A cláusula WHERE é sempre construída via `_build_dynamic_where`, que
      retorna `WHERE 1=1` mesmo quando não há filtros, permitindo encadear
      cláusulas AND adicionais sem verificação condicional no chamador.
    - Registros sem informação (S/I, vazio, etc.) são excluídos apenas nos
      métodos estatísticos, onde eles distorceriam os resultados. Nos métodos
      de visualização eles são mantidos para refletir a base real.
"""

from typing import List, Dict, Any, Tuple
import pandas as pd
from database.connection import Database

TABLE = "tabela_evasao_tcc"

# Categorias que indicam ausência de dado, não um grupo real.
# Excluídas automaticamente em qualquer consulta estatística.
VALORES_SEM_INFORMACAO = ("S/I", "SI", "", "Não informado", "Nao informado")


class MatriculasDAL:
    def __init__(self):
        self.db_instance = Database()

    def _build_dynamic_where(self, filtros: Dict[str, List[Any]]) -> Tuple[str, List[Any]]:
        """
        Constrói a cláusula WHERE e a lista de parâmetros correspondente
        a partir dos filtros ativos.

        Sempre retorna pelo menos `WHERE 1=1` para que os chamadores possam
        encadear ANDs adicionais sem verificar se um WHERE já existe.

        Parâmetros
        ----------
        filtros : dict
            Mapeamento de nome de coluna para lista de valores selecionados.
            Colunas com lista vazia são ignoradas.

        Retorna
        -------
        tuple[str, list]
            Cláusula WHERE formatada e lista de parâmetros para o cursor.
        """
        conditions = ["1=1"]
        params: List[Any] = []

        for coluna, valores in filtros.items():
            if valores:
                placeholders = ",".join(["%s"] * len(valores))
                conditions.append(f"{coluna} IN ({placeholders})")
                params.extend(valores)

        return "WHERE " + " AND ".join(conditions), params

    def get_filter_options(self, coluna: str) -> List[Any]:
        """
        Retorna os valores distintos de uma coluna para popular os dropdowns
        de filtro na interface.

        Nulos são excluídos — não faz sentido oferecer NULL como opção de filtro.
        """
        with self.db_instance.get_cursor() as cur:
            cur.execute(
                f"SELECT DISTINCT {coluna} FROM {TABLE} "
                f"WHERE {coluna} IS NOT NULL ORDER BY {coluna}"
            )
            return [row[0] for row in cur.fetchall()]

    def get_kpi_stats(self, filtros: Dict[str, List[Any]]) -> Dict[str, int]:
        """
        Retorna o total de matrículas e o total de evasões para os cards
        de KPI no topo do dashboard.

        A contagem de evasões segue a definição do negócio:
        categoria_da_situacao IN ('Evasão', 'Evadidos').
        """
        where, params = self._build_dynamic_where(filtros)

        query = f"""
            SELECT
                COUNT(*) AS total_matriculas,
                SUM(CASE WHEN categoria_da_situacao IN ('Evasão', 'Evadidos') THEN 1 ELSE 0 END) AS total_evadidos
            FROM {TABLE}
            {where}
        """
        with self.db_instance.get_cursor() as cur:
            cur.execute(query, params)
            row = cur.fetchone()
            return {
                "matriculas": row[0] or 0,
                "evadidos":   row[1] or 0,
            }

    def get_distribuicao_por_coluna(self, coluna_agrupamento: str, filtros: Dict[str, List[Any]]) -> List[Dict]:
        """
        Agrega matrículas e evasões agrupadas por qualquer coluna.

        Usado pelo gráfico de evolução anual (agrupado por 'ano') e pela
        tabela de detalhamento de renda familiar.

        Registros sem informação são mantidos aqui porque o objetivo é
        mostrar a distribuição real da base, não fazer inferência estatística.
        """
        where, params = self._build_dynamic_where(filtros)

        query = f"""
            SELECT
                {coluna_agrupamento},
                COUNT(*) AS total,
                SUM(CASE WHEN categoria_da_situacao IN ('Evasão', 'Evadidos') THEN 1 ELSE 0 END) AS evadidos
            FROM {TABLE}
            {where}
            GROUP BY {coluna_agrupamento}
            ORDER BY {coluna_agrupamento}
        """
        with self.db_instance.get_cursor() as cur:
            cur.execute(query, params)
            columns = [desc[0] for desc in cur.description]
            return [dict(zip(columns, row)) for row in cur.fetchall()]

    def get_tabela_contingencia(self, coluna: str, filtros: Dict[str, List[Any]]) -> List[Dict]:
        """
        Gera a tabela de contingência usada pelos testes estatísticos
        (Qui-Quadrado, Odds Ratio, Teste Z).

        Para cada categoria da coluna informada, retorna a contagem de alunos
        que evadiram e de alunos que permaneceram.

        Registros com valores sem informação (S/I, vazio, etc.) são excluídos
        diretamente no SQL. Eles não representam um grupo real e, se mantidos,
        tendem a dominar os resultados por volume, mascarando as diferenças
        entre os grupos com dado preenchido.

        Parâmetros
        ----------
        coluna : str
            Variável a ser analisada (ex: 'sexo', 'renda_familiar').
        filtros : dict
            Filtros ativos selecionados pelo usuário.

        Retorna
        -------
        list[dict]
            Lista de dicts com as chaves: coluna, evadidos, mantidos.
        """
        where, params = self._build_dynamic_where(filtros)

        si_placeholders = ",".join(["%s"] * len(VALORES_SEM_INFORMACAO))

        query = f"""
            SELECT
                {coluna},
                SUM(CASE WHEN categoria_da_situacao IN ('Evasão', 'Evadidos') THEN 1 ELSE 0 END) AS evadidos,
                SUM(CASE WHEN categoria_da_situacao NOT IN ('Evasão', 'Evadidos') THEN 1 ELSE 0 END) AS mantidos
            FROM {TABLE}
            {where}
            AND {coluna} IS NOT NULL
            AND {coluna} NOT IN ({si_placeholders})
            GROUP BY {coluna}
            ORDER BY {coluna}
        """
        with self.db_instance.get_cursor() as cur:
            cur.execute(query, params + list(VALORES_SEM_INFORMACAO))
            columns = [desc[0] for desc in cur.description]
            return [dict(zip(columns, row)) for row in cur.fetchall()]

    def get_dados_brutos_pandas(self, filtros: Dict[str, List[Any]], limit: int = 50000) -> pd.DataFrame:
        """
        Exporta os dados brutos filtrados como DataFrame do Pandas.

        Usado para análises que precisam de acesso linha a linha, como
        modelos de aprendizado de máquina ou testes que o SQL não consegue
        expressar diretamente.

        O parâmetro `limit` existe para proteger a memória: com 4,8 milhões
        de registros na base, trazer tudo sem restrição quebraria o processo.
        O padrão de 50 mil linhas é suficiente para treinos exploratórios.

        Parâmetros
        ----------
        filtros : dict
            Filtros ativos selecionados pelo usuário.
        limit : int
            Número máximo de linhas retornadas. Padrão: 50000.
        """
        where, params = self._build_dynamic_where(filtros)

        query = f"SELECT * FROM {TABLE} {where} LIMIT {limit}"

        with self.db_instance.get_cursor() as cur:
            cur.execute(query, params)
            columns = [desc[0] for desc in cur.description]
            return pd.DataFrame(cur.fetchall(), columns=columns)