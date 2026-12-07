r"""
limpar_planaveg_temp.py - libera espaço em D: e F: sem perder nada que não esteja no backup (dez/2026)

Etapas (cada uma só SIMULA, a menos que receba --executar; rode na ordem):

  1. substituidos   Apaga as pastas F:\BKP_PLANAVEG_substituidos_<data> (zips antigos que o
                    atualizar_backup.py tirou do backup). Antes confere que cada zip dessas
                    pastas existe, com o mesmo caminho, no backup atual (ou seja, que foi
                    substituído por uma versão mais nova e não é o único exemplar).
  2. incluir        Leva para o backup o que só existe em D:\PLANAVEG_TEMP:
                      Computo_Planaveg_2026\Estimativa_VS_Classes_1a5     -> zip
                      Computo_Planaveg_2026\Reporte_Final_VS_projetos     -> zip
                      Estimativas_FPND_CAR                                -> Computo_Planaveg_2026\Estimativas_FPND_CAR\zip
                      arquivos soltos da raiz (scripts, logs, CSVs)       -> _Registros_PLANAVEG_TEMP_202612.zip
                    Cada zip é gravado como .novo, conferido (CRC de todos os membros) e só
                    então renomeado. Depois: python organizar_backup.py --so-manifesto
  2b. incluir-pendentes  Leva para o backup os arquivos que a última conferência (etapa 3) marcou como
                    PENDENTE, num zip próprio (_Registros_PLANAVEG_TEMP_202612_pendentes.zip),
                    com o caminho relativo a D:\PLANAVEG_TEMP. Depois, rode a etapa 3 de novo.
  3. conferir-d     Lê TODOS os arquivos de D:\PLANAVEG_TEMP e confere, por tamanho e CRC32,
                    que cada um está no backup (dentro de um zip ou como arquivo solto).
                    Arquivos de versões anteriores listados em DESCARTAVEIS são aceitos sem
                    backup. Grava _conferencia_D_PLANAVEG_TEMP.csv na raiz do backup.
  4. apagar-d       Apaga D:\PLANAVEG_TEMP, só se a conferência da etapa 3 (refeita aqui) não
                    tiver nenhum arquivo pendente.

Uso (Python 3 comum, sem o env geo; feche QGIS/ArcGIS antes):
  python limpar_planaveg_temp.py substituidos            # simulação
  python limpar_planaveg_temp.py substituidos --executar
  python limpar_planaveg_temp.py incluir --executar
  python organizar_backup.py --so-manifesto
  python limpar_planaveg_temp.py conferir-d              # lê ~115 GB (demora)
  python limpar_planaveg_temp.py apagar-d --executar
Opções: --backup (padrão F:\BKP_PLANAVEG ou PLANAVEG_BACKUP), --temp (padrão D:\PLANAVEG_TEMP)
"""
import argparse
import csv
import fnmatch
import os
import shutil
import sys
import time
import zipfile
import zlib
from collections import defaultdict
from pathlib import Path

BACKUP = Path(os.environ.get("PLANAVEG_BACKUP", r"F:\BKP_PLANAVEG"))
TEMP = Path(r"D:\PLANAVEG_TEMP")
F_RAIZ = Path("F:\\")
REGISTROS_TEMP = "_Registros_PLANAVEG_TEMP_202612.zip"

# pastas de D:\PLANAVEG_TEMP que ainda não estão no backup -> zip no backup
INCLUIR = [
    ("Computo_Planaveg_2026/Estimativa_VS_Classes_1a5",
     "Computo_Planaveg_2026/Estimativa_VS_Classes_1a5/Estimativa_VS_Classes_1a5.zip"),
    ("Computo_Planaveg_2026/Reporte_Final_VS_projetos",
     "Computo_Planaveg_2026/Reporte_Final_VS_projetos/Planaveg_2026_Reporte_Final_VS_projetos.zip"),
    ("Estimativas_FPND_CAR",
     "Computo_Planaveg_2026/Estimativas_FPND_CAR/Estimativas_FPND_CAR.zip"),
]
# o que não precisa ir para o backup (versões anteriores ou arquivos de trabalho descartáveis)
DESCARTAVEIS = [
    "Planaveg_2026_Categorias_Visualizacao_v1.1_anterior.gpkg",
    "Planaveg_2026_Categorias_Visualizacao_v1.2_anterior.gpkg",
    "Planaveg_2026_Categorias_Visualizacao_v2.0_nomes_TI_corrompidos.gpkg",
    "Planaveg_2026_Categorias_Visualizacao_v2.0_sem_nomes_TI.gpkg",
    "_anterior_v1.0/*", "_anterior_v1.1/*", "_anterior_v1.2.1/*",
    "Total_FORA*.gpkg",
    "*/__pycache__/*", "*.pyc", "*/_checkpoint_*.pkl",
    "*.gpkg-wal", "*.gpkg-shm", "*/desktop.ini", "desktop.ini",
]
IGNORAR_ZIP = ["*/__pycache__/*", "*.pyc", "*.gpkg-wal", "*.gpkg-shm", "desktop.ini"]
BLOCO = 8 * 2**20


def rel(p, base):
    return p.relative_to(base).as_posix()


def casa(r, padroes):
    rl = r.lower()
    return any(fnmatch.fnmatch(rl, x.lower()) for x in padroes)


def crc32(p):
    c = 0
    with open(p, "rb") as f:
        while True:
            b = f.read(BLOCO)
            if not b:
                return c & 0xFFFFFFFF
            c = zlib.crc32(b, c)


def gb(n):
    return f"{n / 1e9:,.2f} GB"


# ---------------------------------------------------------------------------
# 1. pastas de substituídos
# ---------------------------------------------------------------------------
def etapa_substituidos(a):
    pastas = sorted(p for p in a.f_raiz.glob("BKP_PLANAVEG_substituidos_*") if p.is_dir())
    if not pastas:
        print("Nenhuma pasta BKP_PLANAVEG_substituidos_* encontrada.")
        return 0
    problemas = 0
    for pasta in pastas:
        tot = 0
        for p in pasta.rglob("*"):
            if not p.is_file():
                continue
            tot += p.stat().st_size
            r = rel(p, pasta)
            if p.suffix.lower() == ".zip" and not (a.backup / r).exists():
                print(f"  PENDENTE {pasta.name}\\{r}: não existe no backup atual")
                problemas += 1
            elif p.suffix.lower() == ".gpkg":
                print(f"  aviso {pasta.name}\\{r}: arquivo solto (versão antiga da visualização; a atual está "
                      f"no zip Computo_Planaveg_2026\\Visualizacao\\Computo_Planaveg_2026_visualizacao_Brasil.zip)")
        print(f"{pasta}: {gb(tot)}")
    if problemas:
        print(f"\n{problemas} arquivo(s) sem correspondente no backup: nada será apagado. Revise antes.")
        return 1
    if not a.executar:
        print("\nSimulação: todas as pastas são versões substituídas. Rode com --executar para apagar.")
        return 0
    for pasta in pastas:
        print(f"Apagando {pasta} ...", flush=True)
        shutil.rmtree(pasta)
    print("Concluído.")
    return 0


# ---------------------------------------------------------------------------
# 2. incluir no backup o que só está em D:
# ---------------------------------------------------------------------------
def arquivos_para_zip(origem, base_rel):
    out = []
    for p in sorted(origem.rglob("*")):
        if p.is_file() and not casa(rel(p, origem.parent), IGNORAR_ZIP) and not casa(p.name, IGNORAR_ZIP):
            out.append((p, f"{base_rel}/{rel(p, origem)}" if base_rel else rel(p, origem)))
    return out


def soltos_da_raiz(temp):
    out = []
    for p in sorted(temp.iterdir()):
        if p.is_file() and not casa(p.name, DESCARTAVEIS) and p.suffix.lower() != ".gpkg":
            out.append((p, p.name))
    return out


def gravar_zip_conferido(itens, destino, executar):
    tot = sum(p.stat().st_size for p, _ in itens)
    print(f"  {destino}: {len(itens)} arquivo(s), {gb(tot)}")
    if not executar:
        return True
    destino.parent.mkdir(parents=True, exist_ok=True)
    novo = destino.with_name(destino.name + ".novo")
    t0 = time.time()
    with zipfile.ZipFile(novo, "w", zipfile.ZIP_DEFLATED, compresslevel=6, allowZip64=True) as z:
        for p, arc in itens:
            z.write(p, arc)
    # conferência: lista completa e CRC de cada membro
    esperado = {arc: (p.stat().st_size, crc32(p)) for p, arc in itens}
    with zipfile.ZipFile(novo) as z:
        info = {i.filename: (i.file_size, i.CRC) for i in z.infolist()}
        ruim = z.testzip()
    if ruim or info != esperado:
        print(f"  ERRO na conferência de {novo} (membro com problema: {ruim}); o .novo foi mantido para análise")
        return False
    if destino.exists():
        destino.unlink()
    novo.rename(destino)
    print(f"    gravado e conferido em {time.time() - t0:.0f} s ({gb(destino.stat().st_size)} compactado)")
    return True


def etapa_incluir(a):
    livre = shutil.disk_usage(a.backup).free
    print(f"Espaço livre no disco do backup: {gb(livre)}")
    ok = True
    for pasta_rel, zip_rel in INCLUIR:
        origem = a.temp / pasta_rel
        if not origem.exists():
            print(f"  (não existe: {origem})")
            continue
        ok &= gravar_zip_conferido(arquivos_para_zip(origem, ""), a.backup / zip_rel, a.executar)
    soltos = soltos_da_raiz(a.temp)
    ok &= gravar_zip_conferido(soltos, a.backup / REGISTROS_TEMP, a.executar)
    if not a.executar:
        print("\nSimulação. Rode com --executar; depois: python organizar_backup.py --so-manifesto")
    else:
        print("\nAgora regrave o manifesto:  python organizar_backup.py --so-manifesto")
    return 0 if ok else 1


def etapa_incluir_pendentes(a):
    csv_conf = a.backup / "_conferencia_D_PLANAVEG_TEMP.csv"
    if not csv_conf.exists():
        print("Rode antes a etapa conferir-d.")
        return 1
    with open(csv_conf, encoding="utf-8-sig") as f:
        pend = [l["arquivo"] for l in csv.DictReader(f, delimiter=";") if l["status"].startswith("PENDENTE")]
    itens = [(a.temp / r, r) for r in pend if (a.temp / r).is_file()]
    if not itens:
        print("Nenhum arquivo pendente na última conferência.")
        return 0
    for _, r in itens:
        print(f"  {r}")
    destino = a.backup / REGISTROS_TEMP.replace(".zip", "_pendentes.zip")
    if destino.exists():                 # rodar de novo: junta com o que já estava no zip
        with zipfile.ZipFile(destino) as z:
            ja = set(z.namelist())
        itens += [(None, n) for n in ja if n not in {r for _, r in itens}]
        if any(p is None for p, _ in itens):
            print("  (o zip de pendentes já existe: apague-o ou rode a conferência antes; nada foi gravado)")
            return 1
    ok = gravar_zip_conferido(itens, destino, a.executar)
    print("\nAgora: python organizar_backup.py --so-manifesto  e  python limpar_planaveg_temp.py conferir-d"
          if a.executar else "\nSimulação. Rode com --executar.")
    return 0 if ok else 1


# ---------------------------------------------------------------------------
# 3/4. conferência de D: contra o backup
# ---------------------------------------------------------------------------
def indice_backup(backup):
    """(nome, tamanho) -> lista de (crc, onde) com todos os membros de zip e arquivos soltos do backup."""
    idx = defaultdict(list)
    t0 = time.time()
    for p in backup.rglob("*"):
        if not p.is_file():
            continue
        if p.suffix.lower() == ".zip":
            try:
                with zipfile.ZipFile(p) as z:
                    for i in z.infolist():
                        if not i.is_dir():
                            idx[(Path(i.filename).name.lower(), i.file_size)].append((i.CRC, f"{rel(p, backup)}::{i.filename}"))
            except zipfile.BadZipFile:
                print(f"  aviso: zip ilegível no backup: {p}")
        else:
            idx[(p.name.lower(), p.stat().st_size)].append((None, rel(p, backup)))
    print(f"Índice do backup: {sum(len(v) for v in idx.values()):,} arquivos ({time.time() - t0:.0f} s)")
    return idx


def conferir(a):
    idx = indice_backup(a.backup)
    linhas, pend = [], 0
    lido, t0 = 0, time.time()
    arquivos = [p for p in a.temp.rglob("*") if p.is_file()]
    total = sum(p.stat().st_size for p in arquivos)
    print(f"Conferindo {len(arquivos):,} arquivos de {a.temp} ({gb(total)}) por tamanho e CRC32...", flush=True)
    for k, p in enumerate(sorted(arquivos), 1):
        r = rel(p, a.temp)
        tam = p.stat().st_size
        if casa(r, DESCARTAVEIS):
            linhas.append((r, tam, "descartavel", ""))
            continue
        cands = idx.get((p.name.lower(), tam), [])
        status, onde = "PENDENTE", ""
        if cands:
            c = crc32(p)
            lido += tam
            for crc, o in cands:
                if crc is None:              # arquivo solto no backup: compara CRC também
                    crc = crc32(a.backup / o)
                if crc == c:
                    status, onde = "no_backup", o
                    break
            else:
                status = "PENDENTE (mesmo nome e tamanho, conteúdo diferente)"
        if status.startswith("PENDENTE"):
            pend += 1
        linhas.append((r, tam, status, onde))
        if k % 200 == 0:
            print(f"  {k:,}/{len(arquivos):,} arquivos, {gb(lido)} lidos, {time.time() - t0:.0f} s", flush=True)
    saida = a.backup / "_conferencia_D_PLANAVEG_TEMP.csv"
    with open(saida, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["arquivo", "tamanho_GB", "status", "onde_no_backup"])
        for r, tam, s, o in linhas:
            w.writerow([r, f"{tam / 1e9:.4f}".replace(".", ","), s, o])
    resumo = defaultdict(lambda: [0, 0])
    for r, tam, s, o in linhas:
        resumo[s.split(" ")[0]][0] += 1
        resumo[s.split(" ")[0]][1] += tam
    for s, (n, t) in sorted(resumo.items()):
        print(f"  {s:12s} {n:6,} arquivos  {gb(t)}")
    for r, tam, s, o in linhas:
        if s.startswith("PENDENTE"):
            print(f"  PENDENTE: {r} ({gb(tam)})")
    print(f"Relatório: {saida}")
    return pend


def etapa_conferir(a):
    pend = conferir(a)
    print("\nTudo conferido: D:\\PLANAVEG_TEMP pode ser apagado (etapa apagar-d)." if pend == 0 else
          f"\n{pend} arquivo(s) PENDENTE(S): leve-os para o backup (etapa incluir) antes de apagar.")
    return 0 if pend == 0 else 1


def etapa_apagar_d(a):
    pend = conferir(a)
    if pend:
        print(f"\n{pend} arquivo(s) pendente(s): nada foi apagado.")
        return 1
    if not a.executar:
        print(f"\nSimulação: {a.temp} pode ser apagado. Rode com --executar.")
        return 0
    print(f"Apagando {a.temp} ...", flush=True)
    shutil.rmtree(a.temp)
    print(f"Concluído. Livre em {a.temp.anchor}: {gb(shutil.disk_usage(a.temp.anchor).free)}")
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("etapa", choices=["substituidos", "incluir", "incluir-pendentes", "conferir-d", "apagar-d"])
    ap.add_argument("--executar", action="store_true")
    ap.add_argument("--backup", type=Path, default=BACKUP)
    ap.add_argument("--temp", type=Path, default=TEMP)
    ap.add_argument("--f-raiz", type=Path, default=F_RAIZ)
    a = ap.parse_args()
    if not (a.backup / "_manifesto_backup.csv").exists():
        sys.exit(f"Backup não encontrado em {a.backup}")
    f = {"substituidos": etapa_substituidos, "incluir": etapa_incluir, "incluir-pendentes": etapa_incluir_pendentes,
         "conferir-d": etapa_conferir, "apagar-d": etapa_apagar_d}[a.etapa]
    sys.exit(f(a))


if __name__ == "__main__":
    main()
