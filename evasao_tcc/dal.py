import os
import sys
from typing import List, Dict, Any, Tuple
import pandas as pd
from database.connection import Database

TABLE = "tabela_evasao_tcc"

class MatriculasDAL:
    def __init__(self):
        self.db_instance = Database()

    def _build_dynamic_where(self, filtros: Dict[str, List[Any]]) -> Tuple[str, List[Any]]:
        """Gera WHERE e parâmetros para qualquer campo enviado."""
        conditions = []
        params = []

        for coluna, valores in filtros.items():
            if valores and len(valores) > 0:
                placeholders = ",".join(["%s"] * len(valores))
                conditions.append(f"{coluna} IN ({placeholders})")
                params.extend(valores)

        where_clause = ("WHERE " + " AND ".join(conditions)) if conditions else ""
        return where_clause, params

    def get_filter_options(self, coluna: str) -> List[Any]:
        """Busca valores únicos para popular os componentes de seleção."""
        with self.db_instance.get_cursor() as cur:
            query = f"SELECT DISTINCT {coluna} FROM {TABLE} WHERE {coluna} IS NOT NULL ORDER BY {coluna}"
            cur.execute(query)
            return [row[0] for row in cur.fetchall()]

    def get_kpi_stats(self, filtros: Dict[str, List[Any]]) -> Dict[str, int]:
        """Retorna os números principais (Matrículas e Evasões)."""
        where, params = self._build_dynamic_where(filtros)
        
        query = f"""
            SELECT 
                COUNT(*) as total_matriculas,
                SUM(CASE WHEN categoria_da_situacao IN ('Evasão', 'Evadidos') THEN 1 ELSE 0 END) as total_evadidos
            FROM {TABLE}
            {where}
        """
        with self.db_instance.get_cursor() as cur:
            cur.execute(query, params)
            row = cur.fetchone()
            return {
                "matriculas": row[0] if row[0] else 0,
                "evadidos": row[1] if row[1] else 0
            }

    def get_distribuicao_por_coluna(self, coluna_agrupamento: str, filtros: Dict[str, List[Any]]) -> List[Dict]:
        """Gera dados para qualquer gráfico (Evolução Anual, Renda, Sexo, etc)."""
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
   
   #qui quadrado
    def get_tabela_contingencia(self, coluna: str, filtros: Dict[str, List[Any]]) -> List[Dict]:
        """
        Gera a tabela cruzada (contingência) necessária para testes estatísticos.
        Conta quantos alunos evadiram e quantos se mantiveram, agrupados pela coluna alvo.
        """
        where, params = self._build_dynamic_where(filtros)
        
        query = f"""
            SELECT 
                {coluna},
                SUM(CASE WHEN categoria_da_situacao IN ('Evasão', 'Evadidos') THEN 1 ELSE 0 END) AS evadidos,
                SUM(CASE WHEN categoria_da_situacao NOT IN ('Evasão', 'Evadidos') THEN 1 ELSE 0 END) AS mantidos
            FROM {TABLE}
            {where}
            GROUP BY {coluna}
            HAVING {coluna} IS NOT NULL
            ORDER BY {coluna}
        """
        with self.db_instance.get_cursor() as cur:
            cur.execute(query, params)
            columns = [desc[0] for desc in cur.description]
            return [dict(zip(columns, row)) for row in cur.fetchall()]
    def get_dados_brutos_pandas(self, filtros: Dict[str, List[Any]], limit: int = 50000) -> 'pd.DataFrame':
            """
            Exporta dados brutos para DataFrames Pandas.
            Usado para treinar modelos de Machine Learning. Tem limite para não estourar a memória (RAM).
            """
            import pandas as pd
            where, params = self._build_dynamic_where(filtros)
            
            # Seleciona tudo respeitando os filtros, mas limita a 50 mil linhas para o treino ser rápido
            query = f"SELECT * FROM {TABLE} {where} LIMIT {limit}"
            
            with self.db_instance.get_cursor() as cur:
                cur.execute(query, params)
                columns = [desc[0] for desc in cur.description]
                data = cur.fetchall()
                return pd.DataFrame(data, columns=columns)