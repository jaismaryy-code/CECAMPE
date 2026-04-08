"""
Importa dados do arquivo Excel 'CECAMPE 2 - Controle de PC de viagens.xlsx'
para o banco de dados SQLite da aplicacao.
"""
import os
import sys
import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.database import get_db, init_db

EXCEL_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                          'CECAMPE 2 - Controle de PC de viagens.xlsx')


def produto_to_str(val):
    """Converte valor de produto para string, tratando datas do Excel."""
    if val is None:
        return ''
    if isinstance(val, datetime.datetime):
        # Excel converteu codigos como "3.1" em datas (pt-BR: dia.mes)
        # dia 3, mes 1 = "3.1" (Subproduto 3.1)
        d = val.day
        m = val.month
        return f"{d}.{m}"
    return str(val).strip()


def safe_float(val, default=0.0):
    if val is None:
        return default
    try:
        return float(val)
    except (ValueError, TypeError):
        return default


def safe_str(val, default=''):
    if val is None:
        return default
    if isinstance(val, datetime.datetime):
        return val.strftime('%d/%m/%Y')
    return str(val).strip()


def importar_viagens(wb):
    """Importa dados da aba VIAGENS."""
    ws = wb['VIAGENS - CECAMPE 2']
    # Also load with formulas to get ANO from solicitacao_web
    conn = get_db()
    c = conn.cursor()
    c.execute("DELETE FROM viagens")

    count = 0
    for r in range(3, ws.max_row + 1):
        nome = ws.cell(r, 7).value  # G - Nome
        if not nome:
            continue

        cidade = safe_str(ws.cell(r, 1).value)
        data_evento = safe_str(ws.cell(r, 2).value)
        evento = safe_str(ws.cell(r, 3).value)
        sol_web = safe_str(ws.cell(r, 4).value)
        ano = safe_str(ws.cell(r, 5).value)
        solicitacao = safe_str(ws.cell(r, 6).value)
        nome_completo = safe_str(nome)

        diaria_qtd = safe_float(ws.cell(r, 8).value)
        diaria_produto = produto_to_str(ws.cell(r, 10).value)  # J
        diaria_tipo = safe_str(ws.cell(r, 11).value)  # K
        diaria_vlr_ref = safe_float(ws.cell(r, 12).value)  # L
        diaria_vlr_total = safe_float(ws.cell(r, 13).value)  # M

        situacao = safe_str(ws.cell(r, 14).value)  # N

        passagem_trecho = safe_str(ws.cell(r, 15).value)  # O
        passagem_produto = produto_to_str(ws.cell(r, 16).value)  # P
        passagem_req = safe_str(ws.cell(r, 17).value)  # Q
        passagem_vlr_ref = safe_float(ws.cell(r, 18).value)  # R
        passagem_vlr_total = safe_float(ws.cell(r, 19).value)  # S

        # Extrair/corrigir ano a partir da solicitacao_web
        if sol_web:
            parts = sol_web.split('/')
            if len(parts) >= 2:
                ano_extraido = parts[-1].strip()
                if ano_extraido in ('2024', '2025', '2026', '2027'):
                    ano = ano_extraido
                elif not ano:
                    ano = ano_extraido
        # Corrigir anos truncados (ex: "026" -> "2026")
        if ano and len(ano) == 3 and ano.startswith('0'):
            ano = '2' + ano
        elif ano and len(ano) == 2:
            ano = '20' + ano

        c.execute('''INSERT INTO viagens
            (cidade_evento, data_evento, evento, solicitacao_web, ano, solicitacao,
             nome_completo, diaria_qtd, diaria_produto, diaria_tipo, diaria_vlr_ref,
             diaria_vlr_total, situacao_pc, passagem_trecho, passagem_produto,
             passagem_requisicao, passagem_vlr_ref, passagem_vlr_total)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''',
                  (cidade, data_evento, evento, sol_web, ano, solicitacao,
                   nome_completo, diaria_qtd, diaria_produto, diaria_tipo,
                   diaria_vlr_ref, diaria_vlr_total, situacao, passagem_trecho,
                   passagem_produto, passagem_req, passagem_vlr_ref, passagem_vlr_total))
        count += 1

    conn.commit()
    conn.close()
    print(f"  {count} viagens importadas.")


def importar_orcamento(wb):
    """Importa dados da aba ORCAMENTO 7 APOSTILAMENTO."""
    ws = wb['OR\u00c7AMENTO 7\u00ba APOSTILAMENTO']
    conn = get_db()
    c = conn.cursor()
    c.execute("DELETE FROM orcamento_items")

    # Estrutura do orcamento mapeada manualmente baseada na analise
    # Cada item: (secao, produto_codigo, row_number)
    # As formulas usam SUMIFS com produto_codigo e tipo_diaria

    items = [
        # Despesas Operacionais
        (5, 'Despesas Operacionais', 'D.O.', 'diaria', 'diaria_vlr_total', None),
        (6, 'Despesas Operacionais', 'D.O.', 'diaria', 'diaria_vlr_total', None),
        (7, 'Despesas Operacionais', 'D.O.', 'diaria', 'diaria_vlr_total', None),
        (8, 'Despesas Operacionais', 'D.O.', 'diaria', 'diaria_vlr_total', None),
        (9, 'Despesas Operacionais', 'D.O.', 'diaria', 'diaria_vlr_total', None),
        (10, 'Despesas Operacionais', 'D.O.', 'passagem', 'passagem_vlr_total', None),

        # Subproduto 1.1
        (15, 'Subproduto 1.1', '1.1', 'passagem', 'passagem_vlr_total', None),
        (16, 'Subproduto 1.1', '1.1', 'diaria', 'diaria_vlr_total', None),
        (17, 'Subproduto 1.1', '1.1', 'diaria', 'diaria_vlr_total', None),
        (18, 'Subproduto 1.1', '1.1', 'diaria', 'diaria_vlr_total', None),
        (19, 'Subproduto 1.1', '1.1', 'diaria', 'diaria_vlr_total', None),

        # Subproduto 1.2
        (22, 'Subproduto 1.2', '1.2', 'passagem', 'passagem_vlr_total', None),
        (23, 'Subproduto 1.2', '1.2', 'diaria', 'diaria_vlr_total', None),
        (24, 'Subproduto 1.2', '1.2', 'diaria', 'diaria_vlr_total', None),

        # Subproduto 3.1
        (31, 'Subproduto 3.1', '3.1', 'passagem', 'passagem_vlr_total', None),
        (32, 'Subproduto 3.1', '3.1', 'diaria', 'diaria_vlr_total', None),
        (33, 'Subproduto 3.1', '3.1', 'diaria', 'diaria_vlr_total', None),

        # Subproduto 3.2
        (36, 'Subproduto 3.2', '3.2', 'passagem', 'passagem_vlr_total', None),
        (37, 'Subproduto 3.2', '3.2', 'diaria', 'diaria_vlr_total', None),
        (38, 'Subproduto 3.2', '3.2', 'diaria', 'diaria_vlr_total', None),

        # Produto 5 - AT 5.1
        (43, 'Produto 5 (AT 5.1)', 'AT 5.1', 'passagem', 'passagem_vlr_total', None),
        (44, 'Produto 5 (AT 5.1)', 'AT 5.1', 'diaria', 'diaria_vlr_total', None),
        (45, 'Produto 5 (AT 5.1)', 'AT 5.1', 'diaria', 'diaria_vlr_total', None),
        (46, 'Produto 5 (AT 5.1)', 'AT 5.1', 'diaria', 'diaria_vlr_total', None),

        # Monitoramento P2
        (50, 'Monitoramento P2', 'MONIT P2', 'passagem', 'passagem_vlr_total', None),
        (51, 'Monitoramento P2', 'MONIT P2', 'diaria', 'diaria_vlr_total', None),
    ]

    ordem = 0
    for row_num, secao, prod_codigo, tipo_calc, campo_soma, _ in items:
        elemento = safe_str(ws.cell(row_num, 1).value)
        descricao = safe_str(ws.cell(row_num, 3).value)
        detalhamento = safe_str(ws.cell(row_num, 5).value)
        unidade = safe_str(ws.cell(row_num, 6).value)
        qtde = safe_float(ws.cell(row_num, 7).value)
        pessoas = safe_float(ws.cell(row_num, 8).value)
        vlr_unit = safe_float(ws.cell(row_num, 9).value)
        vlr_total = safe_float(ws.cell(row_num, 10).value)

        qtdade_2024 = safe_float(ws.cell(row_num, 14).value)  # N
        qtdade_2025 = safe_float(ws.cell(row_num, 18).value)  # R
        qtdade_2026 = safe_float(ws.cell(row_num, 22).value)  # V
        qtdade_2027 = safe_float(ws.cell(row_num, 26).value)  # Z

        # Determinar filtro_tipo_diaria a partir da descricao
        filtro_tipo = None
        if tipo_calc == 'diaria':
            filtro_tipo = descricao  # A descricao do item eh o tipo de diaria

        c.execute('''INSERT INTO orcamento_items
            (secao, produto_codigo, elemento_despesa, descricao, detalhamento,
             unidade, qtde_total, pessoas, valor_unitario, valor_total,
             qtdade_2024, qtdade_2025, qtdade_2026, qtdade_2027,
             tipo_calculo, campo_soma, filtro_tipo_diaria, ordem)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''',
                  (secao, prod_codigo, elemento, descricao, detalhamento,
                   unidade, qtde, pessoas, vlr_unit, vlr_total,
                   qtdade_2024, qtdade_2025, qtdade_2026, qtdade_2027,
                   tipo_calc, campo_soma, filtro_tipo, ordem))
        ordem += 1

    conn.commit()
    conn.close()
    print(f"  {ordem} itens de orcamento importados.")


def main():
    try:
        import openpyxl
    except ImportError:
        print("Instalando openpyxl...")
        os.system(f'{sys.executable} -m pip install openpyxl')
        import openpyxl

    if not os.path.exists(EXCEL_FILE):
        print(f"Arquivo nao encontrado: {EXCEL_FILE}")
        return

    print("Inicializando banco de dados...")
    init_db()

    print(f"Abrindo {os.path.basename(EXCEL_FILE)}...")
    wb = openpyxl.load_workbook(EXCEL_FILE, data_only=True)

    print("Importando viagens...")
    importar_viagens(wb)

    print("Importando orcamento...")
    importar_orcamento(wb)

    print("\nImportacao concluida com sucesso!")
    print(f"Banco de dados salvo em: {os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cecampe.db')}")


if __name__ == '__main__':
    main()
