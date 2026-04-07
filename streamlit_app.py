import streamlit as st
import sqlite3
import pandas as pd

# Configuração da página para o "PC da Xuxa" (leve e funcional)
st.set_page_config(page_title="Buscador de Portarias - FURG", layout="wide")

st.title("🔍 Sistema de Busca de Portarias")
st.markdown("Pesquise por termos, nomes de servidores ou números de portaria.")

def pesquisar(termo):
    if not termo.strip():
        return pd.DataFrame()

    conn = sqlite3.connect("portarias_furg.db")
    
    # --- LÓGICA DE BUSCA PARCIAL ---
    # Pegamos o que você digitou e adicionamos o '*' em cada palavra.
    # Exemplo: "Carlos Rodolfo" vira "Carlos* Rodolfo*"
    # Isso permite achar "Carlos" mesmo digitando apenas "Car"
    palavras = termo.split()
    termo_processado = " ".join([f"{p}*" for p in palavras])

    # SQL com FTS5 e Snippet (mostra o trecho onde a palavra foi achada)
    query = """
        SELECT 
            titulo, 
            ano, 
            url, 
            snippet(portarias, 1, '<b>', '</b>', '...', 20) as trecho
        FROM portarias 
        WHERE conteudo MATCH ? 
        ORDER BY rank
        LIMIT 100
    """
    
    try:
        df = pd.read_sql_query(query, conn, params=(termo_processado,))
    except Exception as e:
        st.error(f"Erro na sintaxe da busca: {e}")
        df = pd.DataFrame()
    finally:
        conn.close()
        
    return df

# Interface de Usuário
termo_busca = st.text_input("Digite o termo de busca:", placeholder="Ex: Carlos Rodolfo ou Auxílio*")

if termo_busca:
    with st.spinner('Buscando nas portarias...'):
        resultados = pesquisar(termo_busca)
    
    if not resultados.empty:
        st.success(f"Encontramos {len(resultados)} resultados para '{termo_busca}'")
        
        # Exibe os resultados em "cards" expansíveis
        for index, row in resultados.iterrows():
            with st.expander(f"📄 {row['titulo']} - {row['ano']}"):
                st.markdown(f"**Encontrado no trecho:** \n > ...{row['trecho']}...")
                st.link_button("Visualizar Portaria Completa", row['url'])
    else:
        st.info("Nenhum registro encontrado. Tente usar menos palavras ou termos mais genéricos.")

# Rodapé informativo
st.divider()
st.caption("Dica: A busca encontra palavras parciais. Se buscar 'Brand', ele encontrará 'Brandão'.")