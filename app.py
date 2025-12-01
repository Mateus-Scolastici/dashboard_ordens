import streamlit as st
import pandas as pd
import plotly.express as px
from database import criar_tabela, inserir_ordem, listar_ordens, atualizar_ordem, deletar_ordem

# Cria a tabela se ainda não existir
criar_tabela()

st.set_page_config(page_title="Gestão de Ordens", layout="wide")
st.title("🏭 Sistema de Ordens de Produção")

# --- Cria as abas ---
aba1, aba2 = st.tabs(["📋 Cadastro e Gestão", "📊 Dashboard de Análise"])

# =========================================================
# 📋 ABA 1 - CRUD
# =========================================================
with aba1:
    st.subheader("Cadastrar nova ordem")
    with st.form("form_ordem"):
        data = st.date_input("Data")
        setor = st.text_input("Setor")
        responsavel = st.text_input("Responsável")
        status = st.selectbox("Status", ["Em andamento", "Concluída", "Pendente"])
        tempo_execucao = st.number_input("Tempo de execução (h)", min_value=0.0, step=0.5)

        submitted = st.form_submit_button("Salvar ordem")
        if submitted:
            if setor and responsavel:
                inserir_ordem(data.isoformat(), setor, responsavel, status, tempo_execucao)
                st.success("✅ Ordem cadastrada com sucesso!")
            else:
                st.error("❌ Preencha todos os campos obrigatórios.")

    st.divider()
    st.subheader("📄 Gestão de Ordens")

    ordens = listar_ordens()
    if not ordens:
        st.info("Nenhuma ordem cadastrada ainda.")
    else:
        df = pd.DataFrame(ordens, columns=["ID", "Data", "Setor", "Responsável", "Status", "Tempo Execução (h)"])

        # Tabela editável
        edit_df = st.data_editor(
            df,
            num_rows="dynamic",
            use_container_width=True,
            hide_index=True,
            key="edit_tabela"
        )

        # Detecta alterações
        if st.button("💾 Salvar alterações"):
            for _, row in edit_df.iterrows():
                atualizar_ordem(row["ID"], str(row["Data"]), row["Setor"], row["Responsável"], row["Status"], row["Tempo Execução (h)"])
            st.success("✅ Alterações salvas com sucesso!")

        # Exclusão
        id_excluir = st.number_input("ID da ordem a excluir", step=1, min_value=1)
        if st.button("🗑️ Excluir ordem"):
            deletar_ordem(id_excluir)
            st.warning(f"🧹 Ordem {id_excluir} excluída.")
            st.rerun()

# =========================================================
# 📊 ABA 2 - DASHBOARD
# =========================================================
with aba2:
    st.subheader("Análise das Ordens de Produção")

    ordens = listar_ordens()
    if not ordens:
        st.info("Ainda não há dados suficientes para gerar o dashboard.")
    else:
        df = pd.DataFrame(ordens, columns=["ID", "Data", "Setor", "Responsável", "Status", "Tempo Execução (h)"])
        df["Data"] = pd.to_datetime(df["Data"], errors="coerce")

        st.sidebar.header("🔍 Filtros do Dashboard")
        setores = st.sidebar.multiselect("Filtrar por Setor", df["Setor"].unique())
        status = st.sidebar.multiselect("Filtrar por Status", df["Status"].unique())
        data_min = df["Data"].min().date()
        data_max = df["Data"].max().date()
        data_range = st.sidebar.date_input("Período", [data_min, data_max])

        df_filtrado = df.copy()
        if setores:
            df_filtrado = df_filtrado[df_filtrado["Setor"].isin(setores)]
        if status:
            df_filtrado = df_filtrado[df_filtrado["Status"].isin(status)]
        if len(data_range) == 2:
            inicio, fim = data_range
            df_filtrado = df_filtrado[(df_filtrado["Data"].dt.date >= inicio) & (df_filtrado["Data"].dt.date <= fim)]

        col1, col2, col3 = st.columns(3)
        col1.metric("Total de Ordens", len(df_filtrado))
        col2.metric("Tempo Médio (h)", round(df_filtrado["Tempo Execução (h)"].mean(), 2) if not df_filtrado.empty else 0)
        concluidas = (df_filtrado["Status"] == "Concluída").sum()
        col3.metric("Ordens Concluídas", concluidas)

        st.divider()

        if df_filtrado.empty:
            st.warning("Nenhum dado corresponde aos filtros selecionados.")
        else:
            fig_status = px.pie(df_filtrado, names="Status", title="Distribuição das Ordens por Status")
            st.plotly_chart(fig_status, use_container_width=True)

            tempo_por_setor = df_filtrado.groupby("Setor")["Tempo Execução (h)"].mean().reset_index()
            fig_setor = px.bar(tempo_por_setor, x="Setor", y="Tempo Execução (h)", color="Setor", text_auto=".2f")
            st.plotly_chart(fig_setor, use_container_width=True)

            ordens_por_data = df_filtrado.groupby("Data").size().reset_index(name="Quantidade")
            fig_data = px.line(ordens_por_data, x="Data", y="Quantidade", markers=True, title="Ordens por Data")
            st.plotly_chart(fig_data, use_container_width=True)
