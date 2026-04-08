"""Modulo de banco de dados compartilhado entre Flask e Streamlit."""
import sqlite3
import os
import pandas as pd

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cecampe.db')

PRODUTOS = ['D.O.', '1.1', '1.2', '3.1', '3.2', 'AT 5.1', 'MONIT 2', 'MONIT P2']

TIPOS_DIARIA = [
    'Di\u00e1rias (interior do Estado)',
    'Di\u00e1rias (interior do Estado) - velho',
    'Di\u00e1rias (Capitais dos Estados) - velho',
    'Di\u00e1rias (Capitais dos Estados) - novo',
    'Di\u00e1rias (Bras\u00edlia e S\u00e3o Paulo) - velho',
    'Di\u00e1rias (Bras\u00edlia e S\u00e3o Paulo) - novo',
]

ANOS = ['2024', '2025', '2026', '2027']


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = get_conn()
    conn.executescript('''
    CREATE TABLE IF NOT EXISTS viagens (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        cidade_evento TEXT, data_evento TEXT, evento TEXT,
        solicitacao_web TEXT, ano TEXT, solicitacao TEXT,
        nome_completo TEXT, diaria_qtd REAL DEFAULT 0,
        diaria_produto TEXT, diaria_tipo TEXT,
        diaria_vlr_ref REAL DEFAULT 0, diaria_vlr_total REAL DEFAULT 0,
        situacao_pc TEXT, passagem_trecho TEXT, passagem_produto TEXT,
        passagem_requisicao TEXT, passagem_vlr_ref REAL DEFAULT 0,
        passagem_vlr_total REAL DEFAULT 0, observacoes TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    CREATE TABLE IF NOT EXISTS orcamento_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        secao TEXT NOT NULL, produto_codigo TEXT NOT NULL,
        elemento_despesa TEXT, descricao TEXT NOT NULL,
        detalhamento TEXT, unidade TEXT,
        qtde_total REAL DEFAULT 0, pessoas REAL DEFAULT 0,
        valor_unitario REAL DEFAULT 0, valor_total REAL DEFAULT 0,
        qtdade_2024 REAL DEFAULT 0, qtdade_2025 REAL DEFAULT 0,
        qtdade_2026 REAL DEFAULT 0, qtdade_2027 REAL DEFAULT 0,
        tipo_calculo TEXT DEFAULT 'diaria',
        campo_soma TEXT DEFAULT 'diaria_vlr_total',
        filtro_tipo_diaria TEXT, ordem INTEGER DEFAULT 0
    );
    ''')
    conn.commit()
    conn.close()


# ── Viagens ──────────────────────────────────────────────

def get_viagens_df(filtros=None):
    """Retorna DataFrame de viagens com filtros opcionais."""
    clauses, params = _build_where(filtros)
    where = " WHERE " + " AND ".join(clauses) if clauses else ""
    conn = get_conn()
    df = pd.read_sql_query(f"SELECT * FROM viagens{where} ORDER BY id DESC", conn, params=params)
    conn.close()
    return df


def get_viagem(id):
    conn = get_conn()
    row = conn.execute("SELECT * FROM viagens WHERE id=?", [id]).fetchone()
    conn.close()
    return dict(row) if row else None


def salvar_viagem(dados, id=None):
    conn = get_conn()
    if id is None:
        conn.execute('''INSERT INTO viagens
            (cidade_evento, data_evento, evento, solicitacao_web, ano, solicitacao,
             nome_completo, diaria_qtd, diaria_produto, diaria_tipo, diaria_vlr_ref,
             diaria_vlr_total, situacao_pc, passagem_trecho, passagem_produto,
             passagem_requisicao, passagem_vlr_ref, passagem_vlr_total, observacoes)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''', dados)
    else:
        conn.execute('''UPDATE viagens SET
            cidade_evento=?, data_evento=?, evento=?, solicitacao_web=?, ano=?,
            solicitacao=?, nome_completo=?, diaria_qtd=?, diaria_produto=?,
            diaria_tipo=?, diaria_vlr_ref=?, diaria_vlr_total=?, situacao_pc=?,
            passagem_trecho=?, passagem_produto=?, passagem_requisicao=?,
            passagem_vlr_ref=?, passagem_vlr_total=?, observacoes=?,
            updated_at=CURRENT_TIMESTAMP WHERE id=?''', dados + [id])
    conn.commit()
    conn.close()


def excluir_viagem(id):
    conn = get_conn()
    conn.execute("DELETE FROM viagens WHERE id=?", [id])
    conn.commit()
    conn.close()


def get_valores_unicos(coluna):
    conn = get_conn()
    rows = conn.execute(
        f"SELECT DISTINCT {coluna} FROM viagens WHERE {coluna} != '' ORDER BY {coluna}"
    ).fetchall()
    conn.close()
    return [r[0] for r in rows]


# ── Orcamento ────────────────────────────────────────────

def get_orcamento_df():
    conn = get_conn()
    df = pd.read_sql_query("SELECT * FROM orcamento_items ORDER BY ordem", conn)
    conn.close()
    return df


def calcular_utilizado(conn, produto, tipo_calc, filtro_tipo, ano):
    if tipo_calc == 'passagem':
        row = conn.execute(
            "SELECT COUNT(*) FROM viagens WHERE diaria_produto=? AND ano=? AND passagem_vlr_total>0",
            [produto, ano]).fetchone()
    else:
        if filtro_tipo:
            row = conn.execute(
                "SELECT COALESCE(SUM(diaria_qtd),0) FROM viagens WHERE diaria_produto=? AND diaria_tipo=? AND ano=?",
                [produto, filtro_tipo, ano]).fetchone()
        else:
            row = conn.execute(
                "SELECT COALESCE(SUM(diaria_qtd),0) FROM viagens WHERE diaria_produto=? AND ano=?",
                [produto, ano]).fetchone()
    return row[0] if row else 0


def calcular_utilizado_valor(conn, produto, tipo_calc, filtro_tipo, ano):
    if tipo_calc == 'passagem':
        # Usa coluna S (passagem_vlr_total) = valor efetivamente pago
        row = conn.execute(
            "SELECT COALESCE(SUM(passagem_vlr_total),0) FROM viagens WHERE diaria_produto=? AND ano=?",
            [produto, ano]).fetchone()
    else:
        if filtro_tipo:
            row = conn.execute(
                "SELECT COALESCE(SUM(diaria_vlr_total),0) FROM viagens WHERE diaria_produto=? AND diaria_tipo=? AND ano=?",
                [produto, filtro_tipo, ano]).fetchone()
        else:
            row = conn.execute(
                "SELECT COALESCE(SUM(diaria_vlr_total),0) FROM viagens WHERE diaria_produto=? AND ano=?",
                [produto, ano]).fetchone()
    return row[0] if row else 0


def get_orcamento_completo():
    """Retorna orcamento com colunas de utilizado/saldo calculadas."""
    conn = get_conn()
    items = conn.execute("SELECT * FROM orcamento_items ORDER BY ordem").fetchall()
    dados = []
    for item in items:
        d = dict(item)
        despesas = 0
        for ano in ANOS:
            util = calcular_utilizado(conn, d['produto_codigo'], d['tipo_calculo'], d['filtro_tipo_diaria'], ano)
            d[f'utilizado_{ano}'] = util
            d[f'saldo_{ano}'] = d[f'qtdade_{ano}'] - util
            # Valor real das despesas por ano (col M para diarias, col S para passagens)
            desp_ano = calcular_utilizado_valor(conn, d['produto_codigo'], d['tipo_calculo'], d['filtro_tipo_diaria'], ano)
            d[f'despesas_{ano}'] = desp_ano
            despesas += desp_ano
        d['despesas_total'] = despesas
        d['saldo_geral'] = d['valor_total'] - despesas
        dados.append(d)
    conn.close()
    return pd.DataFrame(dados)


def get_divergencias_importacao():
    """Identifica registros no banco cujo diaria_vlr_total (col M)
    difere do calculo diaria_qtd (col H) x diaria_vlr_ref (col L).
    Isso aponta erros de importacao ou lancamento."""
    conn = get_conn()
    viagens = conn.execute(
        "SELECT id, ano, nome_completo, diaria_produto, diaria_tipo, "
        "diaria_qtd, diaria_vlr_ref, diaria_vlr_total, "
        "passagem_trecho, passagem_vlr_ref, passagem_vlr_total "
        "FROM viagens ORDER BY id"
    ).fetchall()
    conn.close()

    divergencias = []
    for v in viagens:
        v = dict(v)
        qtd = v['diaria_qtd'] or 0
        ref = v['diaria_vlr_ref'] or 0
        m = v['diaria_vlr_total'] or 0
        esperado = round(qtd * ref, 2)
        diff = round(m - esperado, 2)
        if abs(diff) > 0.01:
            divergencias.append({
                'ID': v['id'],
                'Ano': v['ano'],
                'Nome': v['nome_completo'],
                'Produto': v['diaria_produto'],
                'Tipo Diaria': v['diaria_tipo'],
                'Col H (Qtd)': qtd,
                'Col L (Vlr Ref)': ref,
                'H x L (Esperado)': esperado,
                'Col M (Lancado)': m,
                'Diferenca (M - HxL)': diff,
            })
    return pd.DataFrame(divergencias) if divergencias else pd.DataFrame()


def get_divergencias_valores():
    """Identifica viagens cujo vlr lancado diverge do vlr unitario do orcamento.
    Compara: valor_unitario_orcamento x qtd_diaria vs diaria_vlr_total lancado,
    e valor_unitario_passagem do orcamento vs passagem_vlr_total lancado.
    Retorna DataFrame com as divergencias encontradas."""
    conn = get_conn()
    items = conn.execute("SELECT * FROM orcamento_items ORDER BY ordem").fetchall()

    # Montar mapa: (produto, tipo_diaria) -> valor_unitario do orcamento
    mapa_unit = {}
    mapa_pass = {}
    for item in items:
        d = dict(item)
        if d['tipo_calculo'] == 'passagem':
            mapa_pass[d['produto_codigo']] = d['valor_unitario']
        else:
            filtro = d['filtro_tipo_diaria'] if d['filtro_tipo_diaria'] else '__ALL__'
            mapa_unit[(d['produto_codigo'], filtro)] = d['valor_unitario']

    viagens = conn.execute("SELECT * FROM viagens ORDER BY id").fetchall()
    divergencias = []

    for v in viagens:
        v = dict(v)
        prod = v['diaria_produto']
        tipo = v['diaria_tipo']

        # Checar diaria
        if v['diaria_qtd'] and v['diaria_qtd'] > 0:
            unit_orc = mapa_unit.get((prod, tipo)) or mapa_unit.get((prod, '__ALL__'))
            if unit_orc and unit_orc > 0:
                esperado = round(v['diaria_qtd'] * unit_orc, 2)
                lancado = round(v['diaria_vlr_total'], 2)
                diff = round(lancado - esperado, 2)
                if abs(diff) > 0.01:
                    divergencias.append({
                        'ID': v['id'],
                        'Ano': v['ano'],
                        'Nome': v['nome_completo'],
                        'Produto': prod,
                        'Tipo': 'DIARIA',
                        'Descricao': tipo,
                        'Qtd': v['diaria_qtd'],
                        'Vlr Unit Orcamento': unit_orc,
                        'Vlr Esperado (Unit x Qtd)': esperado,
                        'Vlr Lancado': lancado,
                        'Diferenca': diff,
                    })

        # Checar passagem: compara col R (vlr_ref = valor correto) vs col S (vlr_total = valor pago)
        if v['passagem_vlr_total'] and v['passagem_vlr_total'] > 0 and v['passagem_vlr_ref'] and v['passagem_vlr_ref'] > 0:
            vlr_ref = v['passagem_vlr_ref']  # Coluna R
            vlr_pago = v['passagem_vlr_total']  # Coluna S
            diff_pass = round(vlr_pago - vlr_ref, 2)
            if abs(diff_pass) > 0.01:
                divergencias.append({
                    'ID': v['id'],
                    'Ano': v['ano'],
                    'Nome': v['nome_completo'],
                    'Produto': prod,
                    'Tipo': 'PASSAGEM',
                    'Descricao': v['passagem_trecho'],
                    'Qtd': 1,
                    'Col R (Vlr Ref)': vlr_ref,
                    'Col S (Vlr Pago)': vlr_pago,
                    'Diferenca (S-R)': diff_pass,
                })

    conn.close()
    return pd.DataFrame(divergencias) if divergencias else pd.DataFrame()


def atualizar_qtdade(id, qtdades, valor_unitario=None, valor_total=None):
    conn = get_conn()
    sql = 'UPDATE orcamento_items SET qtdade_2024=?, qtdade_2025=?, qtdade_2026=?, qtdade_2027=?'
    params = [qtdades['2024'], qtdades['2025'], qtdades['2026'], qtdades['2027']]
    if valor_unitario is not None:
        sql += ', valor_unitario=?'
        params.append(valor_unitario)
    if valor_total is not None:
        sql += ', valor_total=?'
        params.append(valor_total)
    sql += ' WHERE id=?'
    params.append(id)
    conn.execute(sql, params)
    conn.commit()
    conn.close()


# ── Helpers ──────────────────────────────────────────────

def _build_where(filtros):
    if not filtros:
        return [], []
    clauses, params = [], []
    mapa = {
        'ano': ("ano = ?", None),
        'produto': ("diaria_produto = ?", None),
        'nome': ("nome_completo LIKE ?", '%{}%'),
        'situacao': ("situacao_pc LIKE ?", '%{}%'),
        'cidade': ("cidade_evento LIKE ?", '%{}%'),
        'evento': ("evento LIKE ?", '%{}%'),
        'tipo_diaria': ("diaria_tipo = ?", None),
        'trecho': ("passagem_trecho LIKE ?", '%{}%'),
        'sol_web': ("solicitacao_web LIKE ?", '%{}%'),
    }
    for key, (clause, fmt) in mapa.items():
        val = filtros.get(key, '')
        if val:
            clauses.append(clause)
            params.append(fmt.format(val) if fmt else val)
    if filtros.get('vlr_min'):
        clauses.append("(diaria_vlr_total + passagem_vlr_total) >= ?")
        params.append(float(filtros['vlr_min']))
    if filtros.get('vlr_max'):
        clauses.append("(diaria_vlr_total + passagem_vlr_total) <= ?")
        params.append(float(filtros['vlr_max']))
    return clauses, params


OPCOES_TIPO_VALOR = ['Diarias + Passagens', 'So Diarias', 'So Passagens']


def col_valor(tipo_valor):
    """Retorna tupla (col_diaria, col_passagem, label) conforme filtro de tipo de valor."""
    if tipo_valor == 'So Diarias':
        return True, False
    elif tipo_valor == 'So Passagens':
        return False, True
    return True, True  # Diarias + Passagens


def formatar_moeda(valor):
    try:
        valor = float(valor)
    except (TypeError, ValueError):
        return 'R$ 0,00'
    neg = valor < 0
    valor = abs(valor)
    inteiro = int(valor)
    centavos = round((valor - inteiro) * 100)
    parte = f'{inteiro:,}'.replace(',', '.')
    r = f'R$ {parte},{centavos:02d}'
    return f'-{r}' if neg else r
