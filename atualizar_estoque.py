#!/usr/bin/env python3
"""
Fox Pneus — Pipeline de atualização de estoque completo
========================================================
Roda extração + carga de TODOS os reports de estoque sem repetição:

  Report 916024  Lista de Estoques    → car/suv, por filial com nome
  Report 960879  Estoque para cotacoes → truck (filtrado), por UF (RO/AM/AC)

Uso:
    python atualizar_estoque.py                 # atualiza tudo
    python atualizar_estoque.py --so-carregar   # só carga (CSVs já existem)
    python atualizar_estoque.py --so-extrair    # só extrai (não carrega)
"""

import sys, time
from pathlib import Path
from datetime import date

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))


def _banner(titulo: str):
    print(f"\n{'='*60}")
    print(f"  {titulo}")
    print(f"{'='*60}")


def extrair_tudo():
    """Passo 1: extrai ambos os reports do GoodData."""
    from extrair_estoque import GoodData, _carregar_credenciais, _extrair_com_gd, extrair_truck_por_uf, OUT_DIR

    _banner("PASSO 1 — Extração GoodData")
    email, senha = _carregar_credenciais()
    gd = GoodData()
    print("  Autenticando no GoodData...", end=" ", flush=True)
    gd.login(email, senha)
    print("ok\n")

    # --- Report 916024: car/suv por filial ---
    print("  [1/2] Report 916024 — Lista de Estoques (car/suv, todas filiais)")
    path_carsv = _extrair_com_gd(gd, 916024, filial=None, todas_filiais=True)
    print()

    # --- Report 960879: truck por UF ---
    print("  [2/2] Report 960879 — Estoque para cotacoes (truck, por UF)")
    paths_truck = extrair_truck_por_uf(960879)
    print()

    return [path_carsv] + paths_truck


def carregar_tudo(csv_dir=None):
    """Passo 2: carrega os CSVs no banco SQLite."""
    from carregar_estoque import carregar_tudo as _carregar, CSV_DIR_DEFAULT

    _banner("PASSO 2 — Carga no banco SQLite")
    _carregar(csv_dir=csv_dir or CSV_DIR_DEFAULT)


def main():
    so_carregar = "--so-carregar" in sys.argv
    so_extrair  = "--so-extrair"  in sys.argv

    t0 = time.time()
    print(f"\n  Fox Pneus — Atualização de Estoque Completa")
    print(f"  Data: {date.today().strftime('%d/%m/%Y')}")

    if not so_carregar:
        extrair_tudo()

    if not so_extrair:
        carregar_tudo()

    duracao = time.time() - t0
    print(f"\n  Concluido em {duracao:.1f}s\n")


if __name__ == "__main__":
    main()
