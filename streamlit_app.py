import streamlit as st
import pandas as pd
from db import (init_db, get_viagens_df, get_viagem, salvar_viagem, excluir_viagem,
                get_orcamento_completo, atualizar_qtdade, formatar_moeda, col_valor,
                get_divergencias_valores, get_divergencias_importacao,
                PRODUTOS, TIPOS_DIARIA, ANOS, OPCOES_TIPO_VALOR)

st.set_page_config(page_title="CECAMPE NE II - Controle de Viagens", page_icon=":green_book:", layout="wide")
init_db()

# ══════════════════════════════════════════════════════════
# CSS - Identidade Visual CECAMPE / UFPB
# ══════════════════════════════════════════════════════════
st.markdown("""<style>
/* Paleta CECAMPE: Verde institucional + Azul UFPB + Neutros */
:root {
    --verde-escuro: #1B5E20;
    --verde-medio: #2E7D32;
    --verde-claro: #E8F5E9;
    --azul-ufpb: #0D47A1;
    --azul-claro: #E3F2FD;
    --dourado: #F9A825;
    --cinza-escuro: #1A1A2E;
    --cinza-medio: #546E7A;
    --bg-claro: #F5F7FA;
}

/* Header da sidebar */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #1B5E20 0%, #2E7D32 15%, #F5F7FA 15.1%);
}
[data-testid="stSidebar"] > div:first-child { padding-top: 0.5rem; }

/* Estilo do titulo na sidebar */
[data-testid="stSidebar"] h1 {
    color: white !important;
    font-size: 1.1rem !important;
    text-align: center;
    padding: 8px 0 12px 0;
    letter-spacing: 0.5px;
}

/* Metrics cards */
[data-testid="stMetric"] {
    background: white;
    border: 1px solid #E0E0E0;
    border-left: 4px solid #1B5E20;
    border-radius: 8px;
    padding: 12px 16px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.08);
}
[data-testid="stMetricLabel"] { font-size: 0.78rem !important; color: #546E7A !important; }
[data-testid="stMetricValue"] { font-size: 1.3rem !important; color: #1A1A2E !important; }

/* Titulos das paginas */
h1 {
    color: #1B5E20 !important;
    border-bottom: 3px solid #F9A825;
    padding-bottom: 8px !important;
    margin-bottom: 16px !important;
}
h2, h3 {
    color: #0D47A1 !important;
}

/* Subheaders (resumos) */
[data-testid="stSubheader"] { color: #2E7D32 !important; }

/* Dataframes */
[data-testid="stDataFrame"] {
    border: 1px solid #E0E0E0;
    border-radius: 8px;
    overflow: hidden;
}

/* Radio buttons (menu navegacao) */
[data-testid="stSidebar"] .stRadio > div {
    background: white;
    border-radius: 8px;
    padding: 4px;
    border: 1px solid #E0E0E0;
}
[data-testid="stSidebar"] .stRadio label {
    font-weight: 500 !important;
    font-size: 0.9rem !important;
}

/* Botoes */
.stButton > button[kind="primary"] {
    background-color: #1B5E20 !important;
    border-color: #1B5E20 !important;
}
.stButton > button[kind="primary"]:hover {
    background-color: #2E7D32 !important;
    border-color: #2E7D32 !important;
}
.stButton > button[kind="secondary"] {
    color: #1B5E20 !important;
    border-color: #1B5E20 !important;
}

/* Expanders */
.streamlit-expanderHeader {
    background: #F5F7FA !important;
    border-radius: 6px !important;
    font-weight: 500 !important;
}

/* Valores positivos e negativos */
.negativo { color: #C62828; font-weight: bold; }
.positivo { color: #1B5E20; font-weight: bold; }

/* Dividers */
hr { border-color: #E0E0E0 !important; }

/* Caption / filtros ativos */
.stCaption { color: #546E7A !important; }

/* Download button */
.stDownloadButton > button {
    background-color: #0D47A1 !important;
    color: white !important;
    border: none !important;
}
.stDownloadButton > button:hover {
    background-color: #1565C0 !important;
}

/* Form submit */
.stFormSubmitButton > button {
    background-color: #1B5E20 !important;
    color: white !important;
}

/* Tabs / radio horizontal */
.stRadio > div[role="radiogroup"] > label[data-checked="true"] {
    background: #E8F5E9 !important;
}

/* Alertas de saldo */
.stSuccess { border-left-color: #1B5E20 !important; }
.stInfo { border-left-color: #0D47A1 !important; }

/* Scrollbar sutil */
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-thumb { background: #B0BEC5; border-radius: 3px; }
</style>""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════
# SIDEBAR - Navegacao + Filtros
# ══════════════════════════════════════════════════════════
st.sidebar.markdown("""
<div style="text-align:center;padding:4px 0 0 0;">
    <h1 style="margin:0;font-size:1.1rem;color:white;letter-spacing:1px;">CECAMPE NE II</h1>
    <p style="margin:0;font-size:0.7rem;color:rgba(255,255,255,0.85);letter-spacing:0.5px;">
        UFPB - Controle de PC de Viagens
    </p>
</div>
""", unsafe_allow_html=True)

pagina = st.sidebar.radio("Menu", ["Painel", "Viagens", "Orcamento", "Rel. Analitico", "Rel. Sintetico"], label_visibility="collapsed")
st.sidebar.divider()
st.sidebar.subheader("Filtros")

filtro_tipo_valor = st.sidebar.radio("Exibir Valores", OPCOES_TIPO_VALOR, horizontal=True)
filtro_ano = st.sidebar.selectbox("Ano", ["Todos"] + ANOS)
filtro_produto = st.sidebar.selectbox("Produto", ["Todos"] + PRODUTOS)
filtro_nome = st.sidebar.text_input("Nome")
filtro_cidade = st.sidebar.text_input("Cidade")
filtro_evento = st.sidebar.text_input("Evento")
filtro_situacao = st.sidebar.text_input("Situacao PC")
with st.sidebar.expander("Mais filtros"):
    filtro_tipo_diaria = st.selectbox("Tipo Diaria", ["Todos"] + TIPOS_DIARIA)
    filtro_trecho = st.text_input("Trecho Passagem")
    filtro_vlr_min = st.number_input("Valor Min (R$)", min_value=0.0, value=0.0, step=100.0)
    filtro_vlr_max = st.number_input("Valor Max (R$)", min_value=0.0, value=0.0, step=100.0)

filtros = {}
if filtro_ano != "Todos": filtros['ano'] = filtro_ano
if filtro_produto != "Todos": filtros['produto'] = filtro_produto
if filtro_nome: filtros['nome'] = filtro_nome
if filtro_cidade: filtros['cidade'] = filtro_cidade
if filtro_evento: filtros['evento'] = filtro_evento
if filtro_situacao: filtros['situacao'] = filtro_situacao
if filtro_tipo_diaria != "Todos": filtros['tipo_diaria'] = filtro_tipo_diaria
if filtro_trecho: filtros['trecho'] = filtro_trecho
if filtro_vlr_min > 0: filtros['vlr_min'] = filtro_vlr_min
if filtro_vlr_max > 0: filtros['vlr_max'] = filtro_vlr_max

show_d, show_p = col_valor(filtro_tipo_valor)

def _build_resumo(group_df, group_col, group_label):
    agg_dict = {group_label: (group_col, 'first'), 'Viagens': ('id', 'count')}
    if show_d: agg_dict['Diarias'] = ('diaria_vlr_total', 'sum')
    if show_p: agg_dict['Passagens'] = ('passagem_vlr_total', 'sum')
    res = group_df.groupby(group_col).agg(**agg_dict).reset_index(drop=True)
    vcols = []
    if show_d: vcols.append('Diarias')
    if show_p: vcols.append('Passagens')
    if show_d and show_p: res['Total'] = res['Diarias'] + res['Passagens']
    elif show_d: res['Total'] = res['Diarias']
    else: res['Total'] = res['Passagens']
    vcols.append('Total')
    res = res.sort_values('Total', ascending=False)
    fmt = res.copy()
    for c in vcols: fmt[c] = fmt[c].apply(formatar_moeda)
    return fmt


# ══════════════════════════════════════════════════════════
# PAINEL
# ══════════════════════════════════════════════════════════
if pagina == "Painel":
    df = get_viagens_df(filtros if filtros else None)
    st.title("Painel Geral")
    if filtros:
        st.caption("Filtros: " + " | ".join(f"**{k}**: {v}" for k, v in filtros.items()))

    mc = st.columns(4)
    mc[0].metric("Total de Viagens", len(df))
    td = df['diaria_vlr_total'].sum() if (not df.empty and show_d) else 0
    tp = df['passagem_vlr_total'].sum() if (not df.empty and show_p) else 0
    if show_d: mc[1].metric("Total Diarias", formatar_moeda(td))
    if show_p: mc[2].metric("Total Passagens", formatar_moeda(tp))
    mc[3].metric("Total Geral", formatar_moeda(td + tp))

    st.divider()
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Resumo por Ano")
        if not df.empty: st.dataframe(_build_resumo(df, 'ano', 'Ano'), use_container_width=True, hide_index=True)
    with c2:
        st.subheader("Resumo por Produto")
        if not df.empty: st.dataframe(_build_resumo(df, 'diaria_produto', 'Produto'), use_container_width=True, hide_index=True)

    st.divider()
    c3, c4 = st.columns(2)
    with c3:
        st.subheader("Top 15 Pessoas")
        if not df.empty: st.dataframe(_build_resumo(df, 'nome_completo', 'Nome').head(15), use_container_width=True, hide_index=True)
    with c4:
        st.subheader("Top 15 Cidades")
        if not df.empty: st.dataframe(_build_resumo(df, 'cidade_evento', 'Cidade').head(15), use_container_width=True, hide_index=True)

    st.divider()
    st.subheader("Alertas de Saldo Negativo")
    orc = get_orcamento_completo()
    alertas = []
    for _, row in orc.iterrows():
        for ano in ANOS:
            if row[f'saldo_{ano}'] < 0:
                alertas.append({'Secao': row['secao'], 'Descricao': row['descricao'], 'Ano': ano,
                                'Autorizado': row[f'qtdade_{ano}'], 'Utilizado': row[f'utilizado_{ano}'], 'Saldo': row[f'saldo_{ano}']})
    if alertas:
        st.dataframe(pd.DataFrame(alertas), use_container_width=True, hide_index=True,
                     column_config={"Saldo": st.column_config.NumberColumn(format="%.1f"),
                                    "Autorizado": st.column_config.NumberColumn(format="%.1f"),
                                    "Utilizado": st.column_config.NumberColumn(format="%.1f")})
    else:
        st.success("Nenhum item com saldo negativo.")

    # ── Divergencias de Valores ──────────────────────────
    st.divider()
    st.subheader("Divergencias: Vlr Lancado x Vlr Unitario do Orcamento")
    st.caption("Viagens onde o valor lancado difere do calculo: valor unitario do orcamento x quantidade")

    div_df = get_divergencias_valores()
    if not div_df.empty:
        # Separar diarias e passagens
        div_diarias = div_df[div_df['Tipo'] == 'DIARIA'] if 'Tipo' in div_df.columns else pd.DataFrame()
        div_passagens = div_df[div_df['Tipo'] == 'PASSAGEM'] if 'Tipo' in div_df.columns else pd.DataFrame()

        mc_div = st.columns(3)
        mc_div[0].metric("Total de divergencias", len(div_df))
        mc_div[1].metric("Diarias divergentes", len(div_diarias))
        mc_div[2].metric("Passagens divergentes", len(div_passagens))

        if not div_diarias.empty:
            st.markdown("**Diarias** (Vlr Lancado difere de Vlr Unit Orcamento x Qtd)")
            st.dataframe(div_diarias, use_container_width=True, hide_index=True,
                         column_config={
                             "ID": st.column_config.NumberColumn("ID", width="small"),
                             "Ano": st.column_config.TextColumn("Ano", width="small"),
                             "Produto": st.column_config.TextColumn("Produto", width="small"),
                             "Qtd": st.column_config.NumberColumn("Qtd", format="%.1f", width="small"),
                             "Vlr Unit Orcamento": st.column_config.NumberColumn(format="R$ %.2f"),
                             "Vlr Esperado (Unit x Qtd)": st.column_config.NumberColumn(format="R$ %.2f"),
                             "Vlr Lancado": st.column_config.NumberColumn(format="R$ %.2f"),
                             "Diferenca": st.column_config.NumberColumn(format="R$ %.2f"),
                         })

        if not div_passagens.empty:
            st.markdown("**Passagens** (Col S - Vlr Pago difere de Col R - Vlr Ref)")
            soma_r = div_passagens['Col R (Vlr Ref)'].sum()
            soma_s = div_passagens['Col S (Vlr Pago)'].sum()
            soma_diff = div_passagens['Diferenca (S-R)'].sum()
            cd1, cd2, cd3 = st.columns(3)
            cd1.metric("Soma Col R (Ref)", formatar_moeda(soma_r))
            cd2.metric("Soma Col S (Pago)", formatar_moeda(soma_s))
            cd3.metric("Diferenca Total (S-R)", formatar_moeda(soma_diff))

            st.dataframe(div_passagens, use_container_width=True, hide_index=True, height=400,
                         column_config={
                             "ID": st.column_config.NumberColumn("ID", width="small"),
                             "Ano": st.column_config.TextColumn("Ano", width="small"),
                             "Produto": st.column_config.TextColumn("Produto", width="small"),
                             "Col R (Vlr Ref)": st.column_config.NumberColumn(format="R$ %.2f"),
                             "Col S (Vlr Pago)": st.column_config.NumberColumn(format="R$ %.2f"),
                             "Diferenca (S-R)": st.column_config.NumberColumn(format="R$ %.2f"),
                         })

        csv_div = div_df.to_csv(index=False, sep=';', decimal=',')
        st.download_button("Exportar Divergencias CSV", csv_div, file_name="divergencias_valores.csv", mime="text/csv")
    else:
        st.success("Nenhuma divergencia encontrada. Todos os valores lancados conferem com o orcamento.")

    # ── Divergencias Col M vs H x L ──────────────────────
    st.divider()
    st.subheader("Divergencias: Col M (valor lancado) x Col H x L (qtd x vlr ref)")
    st.caption("Viagens onde o valor total lancado (col M) difere do calculo quantidade (col H) x valor referencia (col L)")

    div_imp = get_divergencias_importacao()
    if not div_imp.empty:
        soma_diff_imp = div_imp['Diferenca (M - HxL)'].sum()
        mi = st.columns(3)
        mi[0].metric("Divergencias", len(div_imp))
        mi[1].metric("Soma col M divergentes", formatar_moeda(div_imp['Col M (Lancado)'].sum()))
        mi[2].metric("Soma das diferencas (M - HxL)", formatar_moeda(soma_diff_imp))

        st.dataframe(div_imp, use_container_width=True, hide_index=True, height=400,
                     column_config={
                         "ID": st.column_config.NumberColumn("ID", width="small"),
                         "Ano": st.column_config.TextColumn("Ano", width="small"),
                         "Produto": st.column_config.TextColumn("Produto", width="small"),
                         "Col H (Qtd)": st.column_config.NumberColumn(format="%.1f"),
                         "Col L (Vlr Ref)": st.column_config.NumberColumn(format="R$ %.2f"),
                         "H x L (Esperado)": st.column_config.NumberColumn(format="R$ %.2f"),
                         "Col M (Lancado)": st.column_config.NumberColumn(format="R$ %.2f"),
                         "Diferenca (M - HxL)": st.column_config.NumberColumn(format="R$ %.2f"),
                     })

        csv_imp = div_imp.to_csv(index=False, sep=';', decimal=',')
        st.download_button("Exportar Divergencias M vs HxL", csv_imp, file_name="divergencias_m_hxl.csv", mime="text/csv")
    else:
        st.success("Nenhuma divergencia. Todos os valores da col M conferem com H x L.")


# ══════════════════════════════════════════════════════════
# VIAGENS (com todas as colunas + acoes por linha)
# ══════════════════════════════════════════════════════════
elif pagina == "Viagens":
    if 'viagem_mode' not in st.session_state: st.session_state.viagem_mode = 'lista'
    if 'viagem_edit_id' not in st.session_state: st.session_state.viagem_edit_id = None

    def ir_lista(): st.session_state.viagem_mode = 'lista'; st.session_state.viagem_edit_id = None
    def ir_nova(): st.session_state.viagem_mode = 'nova'; st.session_state.viagem_edit_id = None
    def ir_editar(vid): st.session_state.viagem_mode = 'editar'; st.session_state.viagem_edit_id = vid

    def form_viagem(v=None):
        is_edit = v is not None
        st.subheader(f"Editar Viagem #{v['id']}" if is_edit else "Nova Viagem")
        with st.form("form_viagem", clear_on_submit=True):
            c1, c2, c3 = st.columns(3)
            with c1:
                cidade = st.text_input("Cidade do Evento", value=v['cidade_evento'] if is_edit else "")
                data_ev = st.text_input("Data do Evento", value=v['data_evento'] if is_edit else "")
                evento = st.text_input("Evento", value=v['evento'] if is_edit else "")
                sol_web = st.text_input("Solicitacao Web", value=v['solicitacao_web'] if is_edit else "")
                ano = st.selectbox("Ano", ANOS, index=ANOS.index(v['ano']) if is_edit and v['ano'] in ANOS else 0)
                solic = st.text_input("Solicitacao", value=v['solicitacao'] if is_edit else "")
            with c2:
                nome = st.text_input("Nome Completo", value=v['nome_completo'] if is_edit else "")
                d_qtd = st.number_input("Qtd Diarias", value=float(v['diaria_qtd']) if is_edit else 0.0, step=0.5)
                d_prod = st.selectbox("Produto Diaria", PRODUTOS, index=PRODUTOS.index(v['diaria_produto']) if is_edit and v['diaria_produto'] in PRODUTOS else 0)
                ti = TIPOS_DIARIA.index(v['diaria_tipo']) if is_edit and v['diaria_tipo'] in TIPOS_DIARIA else 0
                d_tipo = st.selectbox("Tipo Diaria", TIPOS_DIARIA, index=ti)
                d_ref = st.number_input("Vlr Ref Diaria", value=float(v['diaria_vlr_ref']) if is_edit else 0.0, step=0.01)
                sit = st.text_input("Situacao PC", value=v['situacao_pc'] if is_edit else "")
            with c3:
                trecho = st.text_input("Trecho Passagem", value=v['passagem_trecho'] if is_edit else "")
                p_prod = st.text_input("Produto Passagem", value=v['passagem_produto'] if is_edit else "")
                p_req = st.text_input("Requisicao Passagem", value=v['passagem_requisicao'] if is_edit else "")
                p_ref = st.number_input("Vlr Ref Passagem", value=float(v['passagem_vlr_ref']) if is_edit else 0.0, step=0.01)
                p_tot = st.number_input("Vlr Total Passagem", value=float(v['passagem_vlr_total']) if is_edit else 0.0, step=0.01)
                obs = st.text_area("Observacoes", value=v['observacoes'] if is_edit and v['observacoes'] else "")
            d_total = d_qtd * d_ref
            st.info(f"Valor Total Diaria (calculado): **{formatar_moeda(d_total)}**")
            bc1, bc2 = st.columns([1, 4])
            submitted = bc1.form_submit_button("Salvar", type="primary")
            cancelar = bc2.form_submit_button("Cancelar")
            if cancelar: ir_lista(); st.rerun()
            if submitted:
                salvar_viagem([cidade, data_ev, evento, sol_web, ano, solic, nome, d_qtd, d_prod, d_tipo, d_ref, d_total, sit, trecho, p_prod, p_req, p_ref, p_tot, obs],
                              v['id'] if is_edit else None)
                st.success("Salvo!"); ir_lista(); st.rerun()

    if st.session_state.viagem_mode == 'nova':
        form_viagem()
    elif st.session_state.viagem_mode == 'editar' and st.session_state.viagem_edit_id:
        vg = get_viagem(st.session_state.viagem_edit_id)
        if vg: form_viagem(vg)
        else: st.error("Nao encontrada."); ir_lista()
    else:
        df = get_viagens_df(filtros if filtros else None)
        ct, cb = st.columns([3, 1])
        ct.title(f"Viagens ({len(df)})")
        if cb.button("Nova Viagem", type="primary", use_container_width=True): ir_nova(); st.rerun()

        if not df.empty:
            # Totalizadores
            td = df['diaria_vlr_total'].sum() if show_d else 0
            tp = df['passagem_vlr_total'].sum() if show_p else 0
            mc = st.columns(4)
            mc[0].metric("Registros", len(df))
            if show_d: mc[1].metric("Diarias", formatar_moeda(td))
            if show_p: mc[2].metric("Passagens", formatar_moeda(tp))
            mc[3].metric("Total", formatar_moeda(td + tp))

            # Tabela completa com TODAS as colunas + coluna de selecao
            disp = df.copy()
            disp['Selecionar'] = False
            col_order = ['Selecionar', 'id', 'ano', 'cidade_evento', 'data_evento', 'evento',
                         'solicitacao_web', 'solicitacao', 'nome_completo',
                         'diaria_produto', 'diaria_tipo', 'diaria_qtd', 'diaria_vlr_ref', 'diaria_vlr_total',
                         'situacao_pc',
                         'passagem_trecho', 'passagem_produto', 'passagem_requisicao',
                         'passagem_vlr_ref', 'passagem_vlr_total', 'observacoes']
            col_order = [c for c in col_order if c in disp.columns]
            disp = disp[col_order]

            col_config = {
                "Selecionar": st.column_config.CheckboxColumn("Sel", default=False, width="small"),
                "id": st.column_config.NumberColumn("ID", width="small"),
                "ano": st.column_config.TextColumn("Ano", width="small"),
                "cidade_evento": st.column_config.TextColumn("Cidade"),
                "data_evento": st.column_config.TextColumn("Data Evento"),
                "evento": st.column_config.TextColumn("Evento"),
                "solicitacao_web": st.column_config.TextColumn("Sol. Web"),
                "solicitacao": st.column_config.TextColumn("Solicitacao"),
                "nome_completo": st.column_config.TextColumn("Nome"),
                "diaria_produto": st.column_config.TextColumn("Produto", width="small"),
                "diaria_tipo": st.column_config.TextColumn("Tipo Diaria"),
                "diaria_qtd": st.column_config.NumberColumn("Qtd Diarias", format="%.1f", width="small"),
                "diaria_vlr_ref": st.column_config.NumberColumn("Vlr Ref Diaria", format="R$ %.2f"),
                "diaria_vlr_total": st.column_config.NumberColumn("Vlr Total Diaria", format="R$ %.2f"),
                "situacao_pc": st.column_config.TextColumn("Situacao PC"),
                "passagem_trecho": st.column_config.TextColumn("Trecho"),
                "passagem_produto": st.column_config.TextColumn("Prod. Passagem"),
                "passagem_requisicao": st.column_config.TextColumn("Requisicao"),
                "passagem_vlr_ref": st.column_config.NumberColumn("Vlr Ref Passagem", format="R$ %.2f"),
                "passagem_vlr_total": st.column_config.NumberColumn("Vlr Total Passagem", format="R$ %.2f"),
                "observacoes": st.column_config.TextColumn("Observacoes"),
            }

            edited = st.data_editor(disp, use_container_width=True, hide_index=True,
                                     column_config=col_config, height=500,
                                     disabled=[c for c in col_order if c != 'Selecionar'],
                                     key="viagens_editor")

            # Acoes sobre linhas selecionadas
            selecionados = edited[edited['Selecionar'] == True]
            if len(selecionados) > 0:
                st.write(f"**{len(selecionados)} viagem(ns) selecionada(s)**")
                ac1, ac2, ac3 = st.columns([1, 1, 4])
                if len(selecionados) == 1:
                    sel_id = int(selecionados.iloc[0]['id'])
                    if ac1.button(f"Editar #{sel_id}", type="primary"):
                        ir_editar(sel_id); st.rerun()
                if ac2.button(f"Excluir selecionada(s)", type="secondary"):
                    for _, row in selecionados.iterrows():
                        excluir_viagem(int(row['id']))
                    st.success(f"{len(selecionados)} viagem(ns) excluida(s).")
                    st.rerun()
        else:
            st.info("Nenhuma viagem encontrada.")


# ══════════════════════════════════════════════════════════
# ORCAMENTO - Visao por Produto com controle completo
# ══════════════════════════════════════════════════════════
elif pagina == "Orcamento":
    st.title("Orcamento 7o Apostilamento")

    orc = get_orcamento_completo()
    produtos_u = orc['produto_codigo'].unique().tolist()

    fc1, fc2, fc3 = st.columns([2, 1, 1])
    f_produto_orc = fc1.selectbox("Filtrar Produto", ["Todos"] + produtos_u, key="op")
    f_ano_orc = fc2.selectbox("Ano Especifico", ["Todos"] + ANOS, key="oa")
    f_neg = fc3.checkbox("So saldo negativo", key="on")

    df_o = orc.copy()
    if f_produto_orc != "Todos":
        df_o = df_o[df_o['produto_codigo'] == f_produto_orc]
    if f_neg:
        if f_ano_orc != "Todos":
            df_o = df_o[df_o[f'saldo_{f_ano_orc}'] < 0]
        else:
            mask = False
            for a in ANOS: mask = mask | (df_o[f'saldo_{a}'] < 0)
            df_o = df_o[mask]

    anos_ex = [f_ano_orc] if f_ano_orc != "Todos" else ANOS

    if df_o.empty:
        st.info("Nenhum item encontrado.")
    else:
        for produto in df_o['produto_codigo'].unique():
            itens_prod = df_o[df_o['produto_codigo'] == produto]
            secao_nome = itens_prod.iloc[0]['secao']

            st.markdown("---")
            st.subheader(f"Produto: {produto} — {secao_nome}")

            # ── QUANTIDADES por ano + Total de todos os anos ──
            st.markdown("**Controle de Quantidades (unidades)**")
            rows_qtd = []
            for _, item in itens_prod.iterrows():
                row = {'Descricao': item['descricao'], 'Tipo': item['tipo_calculo'].upper()}
                tot_aut, tot_util, tot_saldo = 0, 0, 0
                for ano in anos_ex:
                    row[f'Aut {ano}'] = item[f'qtdade_{ano}']
                    row[f'Util {ano}'] = item[f'utilizado_{ano}']
                    row[f'Saldo {ano}'] = item[f'saldo_{ano}']
                    tot_aut += item[f'qtdade_{ano}']
                    tot_util += item[f'utilizado_{ano}']
                    tot_saldo += item[f'saldo_{ano}']
                if len(anos_ex) > 1:
                    row['Tot Aut'] = tot_aut
                    row['Tot Util'] = tot_util
                    row['Tot Saldo'] = tot_saldo
                rows_qtd.append(row)

            # Linha TOTAL do produto
            tr = {'Descricao': 'TOTAL DO PRODUTO', 'Tipo': ''}
            gt_aut, gt_util, gt_saldo = 0, 0, 0
            for ano in anos_ex:
                v_aut = itens_prod[f'qtdade_{ano}'].sum()
                v_util = itens_prod[f'utilizado_{ano}'].sum()
                v_saldo = itens_prod[f'saldo_{ano}'].sum()
                tr[f'Aut {ano}'] = v_aut; tr[f'Util {ano}'] = v_util; tr[f'Saldo {ano}'] = v_saldo
                gt_aut += v_aut; gt_util += v_util; gt_saldo += v_saldo
            if len(anos_ex) > 1:
                tr['Tot Aut'] = gt_aut; tr['Tot Util'] = gt_util; tr['Tot Saldo'] = gt_saldo
            rows_qtd.append(tr)

            df_qtd = pd.DataFrame(rows_qtd)
            cfg_qtd = {"Descricao": st.column_config.TextColumn("Descricao", width="large")}
            for ano in anos_ex:
                cfg_qtd[f'Aut {ano}'] = st.column_config.NumberColumn(f"Aut {ano}", format="%.1f")
                cfg_qtd[f'Util {ano}'] = st.column_config.NumberColumn(f"Util {ano}", format="%.1f")
                cfg_qtd[f'Saldo {ano}'] = st.column_config.NumberColumn(f"Saldo {ano}", format="%.1f")
            if len(anos_ex) > 1:
                cfg_qtd['Tot Aut'] = st.column_config.NumberColumn("TOTAL Aut", format="%.1f")
                cfg_qtd['Tot Util'] = st.column_config.NumberColumn("TOTAL Util", format="%.1f")
                cfg_qtd['Tot Saldo'] = st.column_config.NumberColumn("TOTAL Saldo", format="%.1f")

            st.dataframe(df_qtd, use_container_width=True, hide_index=True, column_config=cfg_qtd)

            # ── VALORES (R$) por ano + Total ─────────────────
            # Usa valores reais: col M (diaria_vlr_total) e col S (passagem_vlr_total)
            st.markdown("**Controle Financeiro (R$)** — valores reais (col M diarias + col S passagens)")
            rows_fin = []
            for _, item in itens_prod.iterrows():
                row = {
                    'Descricao': item['descricao'],
                    'Tipo': item['tipo_calculo'].upper(),
                    'Vlr Unitario': item['valor_unitario'],
                    'Total Autorizado': item['valor_total'],
                }
                for ano in anos_ex:
                    row[f'Desp {ano}'] = item[f'despesas_{ano}']
                row['Tot Despesas'] = item['despesas_total']
                row['Saldo Geral'] = item['saldo_geral']
                rows_fin.append(row)

            # Total financeiro do produto
            tf = {
                'Descricao': 'TOTAL DO PRODUTO', 'Tipo': '',
                'Vlr Unitario': 0,
                'Total Autorizado': itens_prod['valor_total'].sum(),
            }
            for ano in anos_ex:
                tf[f'Desp {ano}'] = itens_prod[f'despesas_{ano}'].sum()
            tf['Tot Despesas'] = itens_prod['despesas_total'].sum()
            tf['Saldo Geral'] = itens_prod['saldo_geral'].sum()
            rows_fin.append(tf)

            df_fin = pd.DataFrame(rows_fin)
            cfg_fin = {"Descricao": st.column_config.TextColumn("Descricao", width="large")}
            for col in ['Vlr Unitario', 'Total Autorizado', 'Tot Despesas', 'Saldo Geral']:
                cfg_fin[col] = st.column_config.NumberColumn(col, format="R$ %.2f")
            for ano in anos_ex:
                cfg_fin[f'Desp {ano}'] = st.column_config.NumberColumn(f"Desp {ano}", format="R$ %.2f")

            st.dataframe(df_fin, use_container_width=True, hide_index=True, column_config=cfg_fin)

            # ── Editar valores autorizados ────────────────────
            with st.expander(f"Editar autorizacoes — {produto}"):
                for _, item in itens_prod.iterrows():
                    st.markdown(f"**{item['descricao']}** (atual: unit={formatar_moeda(item['valor_unitario'])} | total={formatar_moeda(item['valor_total'])})")
                    with st.form(f"fo_{item['id']}"):
                        r1, r2 = st.columns(2)
                        with r1:
                            new_unit = r1.number_input("Valor Unitario (R$)", value=float(item['valor_unitario']), step=0.01, format="%.2f", key=f"vu_{item['id']}")
                            new_total = r2.number_input("Total Autorizado (R$)", value=float(item['valor_total']), step=0.01, format="%.2f", key=f"vt_{item['id']}")
                        st.markdown("**Quantidades autorizadas por ano:**")
                        fc = st.columns(4)
                        vals = {}
                        for j, a in enumerate(ANOS):
                            vals[a] = fc[j].number_input(f"Qtd {a}", value=float(item[f'qtdade_{a}']), step=0.5, key=f"o_{item['id']}_{a}")
                        if st.form_submit_button("Salvar alteracoes", type="primary"):
                            atualizar_qtdade(item['id'], vals, valor_unitario=new_unit, valor_total=new_total)
                            st.success(f"Atualizado: {item['descricao']}")
                            st.rerun()

        # ── TOTAIS GERAIS DO ORCAMENTO ───────────────────
        st.markdown("---")
        st.subheader("Resumo Geral do Orcamento")

        mc = st.columns(3)
        mc[0].metric("Total Autorizado", formatar_moeda(df_o['valor_total'].sum()))
        mc[1].metric("Despesas Realizadas", formatar_moeda(df_o['despesas_total'].sum()))
        mc[2].metric("Saldo Geral", formatar_moeda(df_o['saldo_geral'].sum()))

        resumo_prod = []
        for prod in df_o['produto_codigo'].unique():
            ip = df_o[df_o['produto_codigo'] == prod]
            r = {'Produto': prod}
            gt_aut, gt_util, gt_saldo = 0, 0, 0
            for ano in anos_ex:
                va = ip[f'qtdade_{ano}'].sum(); vu = ip[f'utilizado_{ano}'].sum(); vs = ip[f'saldo_{ano}'].sum()
                r[f'Aut {ano}'] = va; r[f'Util {ano}'] = vu; r[f'Saldo {ano}'] = vs
                gt_aut += va; gt_util += vu; gt_saldo += vs
            if len(anos_ex) > 1:
                r['Tot Aut'] = gt_aut; r['Tot Util'] = gt_util; r['Tot Saldo'] = gt_saldo
            r['Autoriz. R$'] = ip['valor_total'].sum()
            r['Despesas R$'] = ip['despesas_total'].sum()
            r['Saldo R$'] = ip['saldo_geral'].sum()
            resumo_prod.append(r)

        df_resumo = pd.DataFrame(resumo_prod)
        cfg_res = {}
        for ano in anos_ex:
            cfg_res[f'Aut {ano}'] = st.column_config.NumberColumn(format="%.1f")
            cfg_res[f'Util {ano}'] = st.column_config.NumberColumn(format="%.1f")
            cfg_res[f'Saldo {ano}'] = st.column_config.NumberColumn(format="%.1f")
        if len(anos_ex) > 1:
            cfg_res['Tot Aut'] = st.column_config.NumberColumn("TOTAL Aut", format="%.1f")
            cfg_res['Tot Util'] = st.column_config.NumberColumn("TOTAL Util", format="%.1f")
            cfg_res['Tot Saldo'] = st.column_config.NumberColumn("TOTAL Saldo", format="%.1f")
        cfg_res['Autoriz. R$'] = st.column_config.NumberColumn(format="R$ %.2f")
        cfg_res['Despesas R$'] = st.column_config.NumberColumn(format="R$ %.2f")
        cfg_res['Saldo R$'] = st.column_config.NumberColumn(format="R$ %.2f")

        st.dataframe(df_resumo, use_container_width=True, hide_index=True, column_config=cfg_res)


# ══════════════════════════════════════════════════════════
# RELATORIO ANALITICO
# ══════════════════════════════════════════════════════════
elif pagina == "Rel. Analitico":
    df = get_viagens_df(filtros if filtros else None)
    st.title("Relatorio Analitico")
    if filtros: st.caption("Filtros: " + " | ".join(f"**{k}**: {v}" for k, v in filtros.items()))

    if not df.empty:
        td = df['diaria_vlr_total'].sum() if show_d else 0
        tp = df['passagem_vlr_total'].sum() if show_p else 0
        mc = st.columns(4)
        mc[0].metric("Registros", len(df))
        if show_d: mc[1].metric("Diarias", formatar_moeda(td))
        if show_p: mc[2].metric("Passagens", formatar_moeda(tp))
        mc[3].metric("Total", formatar_moeda(td + tp))
        st.divider()

        cs = ['ano','cidade_evento','data_evento','evento','solicitacao_web','nome_completo','diaria_produto','diaria_tipo','diaria_qtd']
        cn = ['Ano','Cidade','Data','Evento','Sol.Web','Nome','Produto','Tipo Diaria','Qtd']
        cc = {"Qtd": st.column_config.NumberColumn(format="%.1f")}
        if show_d:
            cs += ['diaria_vlr_ref','diaria_vlr_total']; cn += ['Vlr Ref','Vlr Diaria']
            cc['Vlr Ref'] = st.column_config.NumberColumn(format="R$ %.2f")
            cc['Vlr Diaria'] = st.column_config.NumberColumn(format="R$ %.2f")
        if show_p:
            cs += ['passagem_trecho','passagem_vlr_total']; cn += ['Trecho','Vlr Passagem']
            cc['Vlr Passagem'] = st.column_config.NumberColumn(format="R$ %.2f")
        cs.append('situacao_pc'); cn.append('Situacao')
        disp = df[cs].copy(); disp.columns = cn
        st.dataframe(disp, use_container_width=True, hide_index=True, height=600, column_config=cc)

        st.divider()
        st.download_button("Exportar CSV", disp.to_csv(index=False, sep=';', decimal=','),
                           file_name=f"analitico{'_'+filtro_ano if filtro_ano!='Todos' else ''}.csv", mime="text/csv")
    else:
        st.info("Nenhuma viagem encontrada.")


# ══════════════════════════════════════════════════════════
# RELATORIO SINTETICO
# ══════════════════════════════════════════════════════════
elif pagina == "Rel. Sintetico":
    df = get_viagens_df(filtros if filtros else None)
    st.title("Relatorio Sintetico")
    if filtros: st.caption("Filtros: " + " | ".join(f"**{k}**: {v}" for k, v in filtros.items()))

    td = df['diaria_vlr_total'].sum() if (not df.empty and show_d) else 0
    tp = df['passagem_vlr_total'].sum() if (not df.empty and show_p) else 0
    mc = st.columns(3)
    if show_d: mc[0].metric("Total Diarias", formatar_moeda(td))
    if show_p: mc[1].metric("Total Passagens", formatar_moeda(tp))
    mc[2].metric("Total Geral", formatar_moeda(td + tp))
    st.divider()

    if not df.empty:
        c1, c2 = st.columns(2)
        with c1:
            st.subheader("Por Produto")
            st.dataframe(_build_resumo(df, 'diaria_produto', 'Produto'), use_container_width=True, hide_index=True)
        with c2:
            st.subheader("Por Tipo de Diaria")
            tt = df[df['diaria_tipo'] != ''].copy()
            if not tt.empty:
                agg = {'Tipo': ('diaria_tipo', 'first'), 'Viagens': ('id', 'count')}
                cfg = {}
                if show_d: agg['Vlr Diarias'] = ('diaria_vlr_total', 'sum'); cfg['Vlr Diarias'] = st.column_config.NumberColumn(format="R$ %.2f")
                if show_p: agg['Vlr Passagens'] = ('passagem_vlr_total', 'sum'); cfg['Vlr Passagens'] = st.column_config.NumberColumn(format="R$ %.2f")
                st.dataframe(tt.groupby('diaria_tipo').agg(**agg).reset_index(drop=True), use_container_width=True, hide_index=True, column_config=cfg)

        st.divider()
        c3, c4 = st.columns(2)
        with c3:
            st.subheader("Por Pessoa")
            st.dataframe(_build_resumo(df, 'nome_completo', 'Nome'), use_container_width=True, hide_index=True, height=400)
        with c4:
            st.subheader("Por Cidade")
            st.dataframe(_build_resumo(df, 'cidade_evento', 'Cidade'), use_container_width=True, hide_index=True, height=400)

        st.divider()
        st.subheader("Execucao Orcamentaria")
        orc = get_orcamento_completo()
        dc = ['secao','descricao','produto_codigo']
        for a in ANOS: dc += [f'qtdade_{a}', f'utilizado_{a}', f'saldo_{a}']
        od = orc[dc].copy()
        rn = {'secao':'Secao','descricao':'Descricao','produto_codigo':'Produto'}
        for a in ANOS: rn[f'qtdade_{a}']=f'Aut {a}'; rn[f'utilizado_{a}']=f'Util {a}'; rn[f'saldo_{a}']=f'Saldo {a}'
        od = od.rename(columns=rn)
        oc = {}
        for a in ANOS:
            for p in ['Aut','Util','Saldo']: oc[f'{p} {a}'] = st.column_config.NumberColumn(format="%.1f")
        st.dataframe(od, use_container_width=True, hide_index=True, height=500, column_config=oc)
    else:
        st.info("Nenhuma viagem encontrada.")
