"""
estatisticas/machine_learning.py
--------------------------------
Módulo para treinamento de Random Forest para extração de Feature Importance.
Identifica quais variáveis têm maior peso na decisão de evasão do aluno.
"""

import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder

def rankear_importancia(df: pd.DataFrame) -> dict:
    if df.empty or 'categoria_da_situacao' not in df.columns:
        return {
            "coluna": "Modelo Preditivo", 
            "significativo": False, 
            "texto": "Falta de dados na amostra para treinar a IA."
        }

    # Removemos a variável alvo e colunas de identificação que não geram padrão (ajuste conforme seu banco)
    colunas_para_remover = ['categoria_da_situacao']
    for col_lixo in ['id', 'cpf', 'matricula', 'nome', 'email']:
        if col_lixo in df.columns:
            colunas_para_remover.append(col_lixo)
            
    # O Random Forest do scikit-learn não lida bem com valores nulos por padrão.
    df = df.dropna()
    
    if len(df) < 50:
        return {
            "coluna": "Amostra Insuficiente", 
            "significativo": False, 
            "texto": "Após a limpeza de dados nulos, restaram menos de 50 registros válidos. Impossível treinar o modelo com segurança."
        }

    # Binarizar a variável alvo: 1 para Evasão, 0 para o resto
    y = df['categoria_da_situacao'].apply(lambda x: 1 if x in ['Evasão', 'Evadidos'] else 0)
    X = df.drop(columns=[c for c in colunas_para_remover if c in df.columns])

    # Converter textos (categorias) em números para a IA entender
    for col in X.columns:
        if X[col].dtype == 'object':
            X[col] = LabelEncoder().fit_transform(X[col].astype(str))

    # Treinamento da Árvore de Decisão (configurado para ser rápido e não travar o PC)
    modelo = RandomForestClassifier(n_estimators=50, max_depth=5, random_state=42, n_jobs=-1)
    modelo.fit(X, y)

    # Extrair os pesos das variáveis
    importancias = zip(X.columns, modelo.feature_importances_)
    rank = sorted(importancias, key=lambda x: x[1], reverse=True)

    top_features = rank[:3] # Pegamos o Top 3
    
    texto = (
        f"A Inteligência Artificial analisou uma amostra de {len(df)} registros. "
        f"O fator que mais impulsiona a evasão nesta base é '{top_features[0][0].replace('_', ' ').title()}' "
        f"(Peso: {top_features[0][1]*100:.1f}% de influência na decisão). "
    )
    
    if len(top_features) > 1 and top_features[1][1] > 0.05:
         texto += f"Em segundo lugar de importância está '{top_features[1][0].replace('_', ' ').title()}' ({top_features[1][1]*100:.1f}%)."

    return {
        "coluna": "Ranking de Importância (Machine Learning)", 
        "significativo": True, 
        "texto": texto
    }