import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import unicodedata
import pandas as pd
from database.connection import Database

COLUNAS_DESEJADAS = [
    "Ano",
    "Carga Horaria",
    "Categoria da Situação",
    "Co Inst",
    "Cor / Raça",
    "Código da Matricula",
    "Código da Unidade de Ensino - SISTEC",
    "Código do Ciclo Matricula",
    "Data de Fim Previsto do Ciclo",
    "Data de Inicio do Ciclo",
    "Data de Ocorrencia da Matricula",
    "Eixo Tecnológico",
    "Faixa Etária",
    "Fonte de Financiamento",
    "Idade",
    "Instituição",
    "Modalidade de Ensino",
    "Município",
    "Mês De Ocorrência da Situação",
    "Nome de Curso",
    "Número de registros",
    "Região",
    "Renda Familiar",
    "Sexo",
    "Situação de Matrícula",
    "Subeixo Tecnológico",
    "Tipo de Curso",
    "Tipo de Oferta",
    "Turno",
    "UF",
    "Unidade de Ensino",
    "Vagas Extraordinárias AC",
]

NOME_TABELA = "tabela_evasao_tcc"
BATCH_SIZE = 100_000

def normalizar_nome_coluna(nome: str) -> str:
    nome = unicodedata.normalize("NFKD", nome)
    nome = nome.encode("ascii", "ignore").decode("ascii")
    nome = nome.lower()
    nome = nome.replace("/", "").replace("-", " ")
    nome = "_".join(nome.split())
    return nome

class LeitorCSV:
    def __init__(self, path: str):
        self.path = path

    def _listar_arquivos(self):
        return [
            os.path.join(self.path, f)
            for f in os.listdir(self.path)
            if f.lower().endswith(".csv")
        ]

    def _ler_arquivo(self, file: str) -> pd.DataFrame | None:
        for encoding in ("utf-8", "latin-1"):
            try:
                df = pd.read_csv(file, sep=";", encoding=encoding)
                print(f"  OK ({encoding}): {os.path.basename(file)}")
                return df
            except Exception:
                continue
        try:
            df = pd.read_csv(file, sep=";", encoding="latin-1", engine="python", on_bad_lines="skip")
            print(f"  OK (fallback): {os.path.basename(file)}")
            return df
        except Exception as e:
            print(f"  ERRO: {os.path.basename(file)} -> {e}")
            return None

    def _corrigir_encoding_colunas(self, df: pd.DataFrame) -> pd.DataFrame:
        novas = []
        for col in df.columns:
            if "Ã" in col or "?" in col:
                try:
                    col = col.encode("latin-1").decode("utf-8")
                except Exception:
                    pass
            novas.append(col)
        df.columns = novas
        return df

    def carregar(self) -> pd.DataFrame:
        arquivos = self._listar_arquivos()
        print(f"[LeitorCSV] {len(arquivos)} arquivo(s) encontrado(s)\n")
        dfs = []
        for file in arquivos:
            df = self._ler_arquivo(file)
            if df is not None:
                df = self._corrigir_encoding_colunas(df)
                dfs.append(df)
        if not dfs:
            raise Exception("Nenhum arquivo válido foi carregado")
        return pd.concat(dfs, ignore_index=True)

class Transformador:
    def __init__(self, colunas_desejadas: list[str]):
        self.colunas_desejadas = colunas_desejadas

    def _filtrar_colunas(self, df: pd.DataFrame) -> pd.DataFrame:
        colunas_existentes = [c for c in self.colunas_desejadas if c in df.columns]
        colunas_ausentes = [c for c in self.colunas_desejadas if c not in df.columns]
        if colunas_ausentes:
            print(f"  Colunas ausentes no CSV: {colunas_ausentes}")
        return df[colunas_existentes]

    def _renomear_colunas(self, df: pd.DataFrame) -> pd.DataFrame:
        df.columns = [normalizar_nome_coluna(c) for c in df.columns]
        return df

    def _transformar_valores(self, df: pd.DataFrame) -> pd.DataFrame:
        df = df.copy()
        if "ano" in df.columns:
            df["ano"] = pd.to_numeric(df["ano"], errors="coerce").astype("Int64")
        if "sexo" in df.columns:
            df["sexo"] = df["sexo"].replace({"F": "Feminino", "M": "Masculino"})
        return df

    def transformar(self, df: pd.DataFrame) -> pd.DataFrame:
        df = self._filtrar_colunas(df)
        df = self._renomear_colunas(df)
        df = self._transformar_valores(df)
        return df

class CarregadorPostgres:
    def __init__(self, nome_tabela: str, batch_size: int = BATCH_SIZE):
        self.nome_tabela = nome_tabela
        self.batch_size = batch_size
        self.conn = Database().get_connection()

    def _tipo_sql(self, dtype) -> str:
        if pd.api.types.is_integer_dtype(dtype):
            return "INTEGER"
        if pd.api.types.is_float_dtype(dtype):
            return "FLOAT"
        if pd.api.types.is_datetime64_any_dtype(dtype):
            return "DATE"
        return "TEXT"

    def _criar_tabela(self, df: pd.DataFrame):
        colunas_sql = ", ".join(
            f"{col} {self._tipo_sql(df[col].dtype)}" for col in df.columns
        )
        with self.conn.cursor() as cur:
            cur.execute(f"DROP TABLE IF EXISTS {self.nome_tabela};")
            cur.execute(f"CREATE TABLE {self.nome_tabela} ({colunas_sql});")
        self.conn.commit()
        print(f"  Tabela '{self.nome_tabela}' criada com {len(df.columns)} colunas")

    def _inserir_dados(self, df: pd.DataFrame):
        colunas = ", ".join(df.columns)
        placeholders = ", ".join(["%s"] * len(df.columns))
        sql = f"INSERT INTO {self.nome_tabela} ({colunas}) VALUES ({placeholders})"

        total = len(df)
        inseridos = 0

        with self.conn.cursor() as cur:
            for inicio in range(0, total, self.batch_size):
                batch = df.iloc[inicio:inicio + self.batch_size]
                registros = [
                    tuple(None if pd.isna(v) else v for v in row)
                    for row in batch.itertuples(index=False)
                ]
                cur.executemany(sql, registros)
                self.conn.commit()
                inseridos += len(registros)
                pct = (inseridos / total) * 100
                print(f"  {inseridos:,} / {total:,} linhas inseridas ({pct:.1f}%)", end="\r")

        print(f"\n  Concluído: {inseridos:,} registros inseridos em '{self.nome_tabela}'")

    def carregar(self, df: pd.DataFrame):
        self._criar_tabela(df)
        self._inserir_dados(df)

class Pipeline:
    def __init__(self, input_path: str):
        self.leitor = LeitorCSV(input_path)
        self.transformador = Transformador(COLUNAS_DESEJADAS)
        self.carregador = CarregadorPostgres(NOME_TABELA)

    def executar(self):
        print("=" * 50)
        print("[1/3] Lendo arquivos CSV...")
        df = self.leitor.carregar()
        print(f"\n  Total bruto: {len(df):,} linhas | {len(df.columns)} colunas")

        print("\n[2/3] Transformando dados...")
        df = self.transformador.transformar(df)
        print(f"  Total final: {len(df):,} linhas | {len(df.columns)} colunas")

        print("\n[3/3] Carregando no PostgreSQL...")
        self.carregador.carregar(df)

        print("\n" + "=" * 50)
        print("Pipeline concluído com sucesso.")
        print("=" * 50)


input_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "banco")
Pipeline(input_path).executar()