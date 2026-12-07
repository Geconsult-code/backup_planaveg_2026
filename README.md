# backup_planaveg_2026

Instruções e scripts para **restaurar o backup de dados do Planaveg 2026** e apontar os
scripts de processamento para a pasta restaurada, em qualquer computador ou caminho.

O backup guarda os dados de entrada, os intermediários e os produtos finais dos quatro
repositórios de processamento:

| # | Repositório | O que produz |
|---|---|---|
| 1 | [analise_conformidade_sicar-incra](https://github.com/Geconsult-code/analise_conformidade_sicar-incra) | Imóveis do CAR selecionados (Habilitados, Analisados, Não Analisados) e APP/RL/AUR |
| 2 | [cruzamento_vegetacao-secundaria](https://github.com/Geconsult-code/cruzamento_vegetacao-secundaria) | Cruzamentos da vegetação secundária (VS) com CAR, TI, UC, manguezais, projetos e embargos |
| 3 | [computo_hierarquia-planaveg](https://github.com/Geconsult-code/computo_hierarquia-planaveg) | Cômputo 2026 pela hierarquia de sobreposições (`Reporte_Final`) |
| 4 | [visualizacao_categoria-fundiaria](https://github.com/Geconsult-code/visualizacao_categoria-fundiaria) | Cômputo fragmentado com atributos de filtro (`Visualizacao`) |

## Conteúdo deste repositório

| Arquivo | Função |
|---|---|
| `restaurar_backup.py` | Restaura o backup na estrutura de pastas que os scripts esperam, numa pasta à escolha |
| `organizar_backup.py` | Mantém o backup: consolida registros e gera o `_manifesto_backup.csv` |
| `complementar_backup.py` | Acrescenta ao backup os insumos e a pasta de trabalho da conformidade SICAR x INCRA |
| `atualizar_backup.py` | Leva para o backup as mudanças feitas numa cópia restaurada (só regrava os zips que mudaram) |
| `limpar_planaveg_temp.py` | Libera espaço: apaga as pastas de zips substituídos e a pasta de trabalho, só depois de conferir por CRC que tudo está no backup (dez/2026) |
| `manifesto/_manifesto_backup.csv` | Cópia do manifesto (o original fica na raiz do backup) |

Os scripts usam só a biblioteca padrão do Python (3.10 ou mais recente); não precisam do
ambiente `geo`.

## Organização do backup

Backup de referência: `F:\BKP_PLANAVEG` (cerca de 113 GB compactados, em outubro/2026).
Quase tudo está em `.zip`; cada zip guarda os arquivos de uma pasta de trabalho.

| Pasta do backup | Conteúdo | Pasta de trabalho (após restaurar) |
|---|---|---|
| `Dados_originais_Planaveg_2026` | Insumos: IBGE, CNUC, FUNAI, INCRA, Recooperar, ICMBio, ORR, Pró-Manguezal, PANGIA, MonitoRAD, FUNBIO, CAR regularização, SIGEF público em APA | raiz |
| `Vegetacao_Secundaria` | VS 2022 (Brasil) e VS 2024 (Amazônia, Cerrado), bruta e qualificada | `Vegetacao_Secundaria_INPE` |
| `Cadastro_Ambiental_Rural` | SICAR bruto nacional em GeoPackage (maio e junho/2026; referência) | `_SICAR_bruto` |
| `Cadastro_Ambiental_Rural\BASE_CAR_ESTADOS_05_2026` | SICAR bruto de maio/2026 por estado: `<ESTADO>.zip` com os 9 zips por plano | `Analise_Conformidade_CAR-INCRA\SICAR_BASE_CAR_ESTADOS_05_2026\<ESTADO>` |
| `Cadastro_INCRA` | SIGEF e SNCI nacionais de 10/06/2026 (Brasil, Privado, Público) e o INCRA privado por UF | `Analise_Conformidade_CAR-INCRA\INCRA` (`\SIGEF`, `\SNCI`) |
| `Analise_Conformidade_CAR-INCRA` | Pasta de trabalho da conformidade: `dados_saida_<UF>.zip` (sem `<UF>_shapefile`), relatório de áreas, registros e projetos QGIS | `Analise_Conformidade_CAR-INCRA\Resultados_Analise_Conformidade` |
| `Cadastro_Ambiental_Rural_UF` | Imóveis selecionados por UF e categoria, com APP/RL/AUR | `CAR_Maio2026_Imoveis_Selecionados` |
| `Analise_Territorial_CAR-INCRA_dissolvido` | CAR e INCRA dissolvidos por UF | `Analise_Territorial_CAR-INCRA_dissolvido` |
| `Cruzamento_Espacial` | Cruzamentos VS x CAR, TI, UC, manguezal, projetos e embargos; projetos com atributos de VS; VS recortada por UF | `Cruzamento_Espacial_Vegetacao_Secundaria`, `Projetos_com_VegSec`, `CAR_Maio2026_Imoveis_Selecionados\_veg_*` |
| `Computo_Planaveg_2026\Insumos` | Passo 1 do cômputo | `Computo_Planaveg_2026\Insumos` |
| `Computo_Planaveg_2026\Hierarquia\TierN_*` | Classes 1 a 11 do cômputo; `TierN_*_por_uf.zip` = arquivos por UF das classes do CAR | `Computo_Planaveg_2026\TierN_*` |
| `Computo_Planaveg_2026\Reporte_Final` | Reporte final (Total e uma camada por classe, duas versões da VS) | `Computo_Planaveg_2026\Reporte_Final` |
| `Computo_Planaveg_2026\Visualizacao` | Produto de visualização (Brasil, por UF e logs) | `Computo_Planaveg_2026\Visualizacao` |
| `Computo_Planaveg_2026\Reporte_Final_VS_projetos` | Reporte com as classes 1 a 5 contadas só pela VS qualificada dentro dos projetos (30/11/2026; classes 6 a 11 iguais ao `Reporte_Final`) | `Computo_Planaveg_2026\Reporte_Final_VS_projetos` |
| `Computo_Planaveg_2026\Origem_Projetos` | Origem territorial dos projetos das classes 1 a 5 (07/12/2026): área e % em TI, UC, quilombolas, assentamentos, CAR e outros territórios, nos polígonos originais e na VS dentro dos projetos (vs2224q e vs22q) | `Computo_Planaveg_2026\Origem_Projetos` |
| `Computo_Planaveg_2026\Estimativa_VS_Classes_1a5` | VS dentro dos projetos por peça, arranjos de implementação, atributos dos projetos sem VS e os scripts dessas análises (17 a 30/11/2026) | `Computo_Planaveg_2026\Estimativa_VS_Classes_1a5` |
| `Computo_Planaveg_2026\Estimativas_FPND_CAR` | Cruzamentos do cômputo e da VS com as FPND Tipo B e com o CAR não usado (25/10 a 04/11/2026) | `Computo_Planaveg_2026\Estimativas_FPND_CAR` |
| `_Registros_PLANAVEG_TEMP_202612.zip` | Scripts auxiliares, logs e CSVs soltos da pasta de trabalho `D:\PLANAVEG_TEMP` | copiado sem extrair |
| `Computo_Planaveg_2025` | Reporte do cômputo 2025 (referência) | `Computo_Planaveg_2025` |
| `_Registros_Processamento.zip` | Logs e progresso das rodadas de processamento | copiado sem extrair |
| `_manifesto_backup.csv` | Inventário do backup (ver abaixo) | — |

### Manifesto

O `_manifesto_backup.csv` (separador `;`, abre direto no Excel) tem uma linha por pasta, por
arquivo do backup e por arquivo dentro de cada zip:

| Coluna | Conteúdo |
|---|---|
| `caminho_backup` | Arquivo no backup (`zip::arquivo interno` para conteúdo de zip) |
| `nivel` | `pasta`, `arquivo`, `conteudo_zip` ou `somente_dropbox` |
| `grupo`, `etapa` | Dado original, produto intermediário, produto final, relatório, registro |
| `repositorio`, `script_produtor`, `scripts_consumidores` | Quem gera e quem lê o dado |
| `caminho_no_codigo` | Caminho que o código usava na máquina original |
| `necessario_reprocessar` | `sim` se alguma etapa depende do item |
| `destino_relativo` | Onde o item é restaurado, relativo à pasta de dados |

## Como restaurar

1. Escolha a pasta de dados (ex.: `D:\PLANAVEG_DADOS`). Ela substitui a antiga
   `GEODATABASE\GEOPACKAGE`.
2. Simule, para ver o volume por pasta e o espaço necessário:

   ```powershell
   python restaurar_backup.py --backup F:\BKP_PLANAVEG --destino D:\PLANAVEG_DADOS
   ```

3. Restaure:

   ```powershell
   python restaurar_backup.py --backup F:\BKP_PLANAVEG --destino D:\PLANAVEG_DADOS --executar
   ```

Opções:

| Opção | Efeito |
|---|---|
| `--escopo minimo` (padrão) | Só o que alguma etapa precisa para reprocessar (`necessario_reprocessar = sim`) |
| `--escopo completo` | Tudo, inclusive produtos finais, referências, relatórios e registros |
| `--repo computo visualizacao ...` | Só o que esses repositórios produzem ou leem (`conformidade`, `cruzamento`, `computo`, `visualizacao`) |
| `--sobrescrever` | Substitui arquivos existentes (por padrão, pula os que já têm o mesmo tamanho) |
| `--filtro PADRAO ...` | Só os itens cujo destino casa com algum padrão (curingas `*` e `?`), ex.: `"Computo_Planaveg_2026\*" "IBGE_*"` para restaurar só as saídas do cômputo e os limites do IBGE (~32 GB) |
| `--manter-aninhados` | Não expande zips que estão dentro de outros zips (VS recortada por UF, downloads do INCRA) |

Exemplos:

```powershell
# só o necessário para refazer a visualização
python restaurar_backup.py --destino D:\PLANAVEG_DADOS --repo visualizacao --executar
# insumos e pasta de trabalho da conformidade SICAR x INCRA
python restaurar_backup.py --destino D:\PLANAVEG_DADOS --repo conformidade --executar
# tudo
python restaurar_backup.py --destino D:\PLANAVEG_DADOS --escopo completo --executar
```

A restauração pode ser interrompida e retomada: arquivos já restaurados são pulados. Cada
rodada grava `_restauracao_<data>.csv` na pasta de destino. O backup pode estar em outro
caminho (outro disco, outra letra): basta informar `--backup`.

## Apontar os scripts para a pasta restaurada

Defina as variáveis de ambiente uma vez (abra um terminal novo depois do `setx`):

```powershell
setx PLANAVEG_RAIZ "D:\PLANAVEG_DADOS"
setx PLANAVEG_GEO  "D:\PLANAVEG_DADOS"
```

Não defina `PLANAVEG_SAIDA` de forma permanente: o `computo_hierarquia-planaveg` usa esse nome
para a pasta `Computo_Planaveg_2026`, e o `incorporar_vegsec_projetos.py` para
`Projetos_com_VegSec`. Use-a só na sessão do terminal, se precisar.

Com isso, nenhum script precisa ser editado: os quatro repositórios leem a mesma estrutura
de pastas da restauração.

| Repositório | Como lê a pasta de dados |
|---|---|
| `computo_hierarquia-planaveg` | `PLANAVEG_RAIZ` (`config_computo.py`) |
| `visualizacao_categoria-fundiaria` | `PLANAVEG_GEO` (`viz_comum.py`) |
| `cruzamento_vegetacao-secundaria` | `PLANAVEG_RAIZ` (constante `RAIZ` no topo de cada script) |
| `analise_conformidade_sicar-incra` | `PLANAVEG_RAIZ`, via `conformidade/caminhos.py`: usa `<dados>\Analise_Conformidade_CAR-INCRA` se essa pasta existir; senão, as pastas originais no Dropbox |

Sem `PLANAVEG_RAIZ`, os scripts usam `GEODATABASE\GEOPACKAGE` no Dropbox, e a conformidade usa
as pastas originais do SICAR, do INCRA e `GEODATABASE\Analise_Conformidade_CAR-INCRA`. A cópia reduzida do
Dropbox não tem os intermediários (cruzamentos, imóveis selecionados por UF etc.); para
reprocessar é preciso restaurar o backup.

Os scripts do `cruzamento_vegetacao-secundaria` sem qualificação (`1_processar_dados_VS.py`,
`2_cruzamento_espacial_VS.py`, `3_*`, `4_*`, `cruzar_projetos_vegsec.py`, `agregar_areas_uc.py`)
foram substituídos pelas versões qualificadas e não precisam ser rodados.

Os scripts 4 a 6 retomam do ponto em que pararam usando os `_progresso_*.json`. Esses
arquivos ficam em `Registros_Resultados_Conformidade.zip` e **não** são restaurados, para
que uma nova rodada não pule etapas.

## Limitações

- **`dissolver_car_total.py`** (agora no `analise_conformidade_sicar-incra`) é a última versão
  versionada (ago/2026) e lê a estrutura de pastas daquela época. Os CARs dissolvidos de maio/2026
  do backup saíram de uma adaptação que não foi versionada; o CONFIG traz a estrutura atual
  comentada, a validar com um estado antes do lote.
- **GeoPackages nacionais `CAR_Nao_Analisado_*_Maio2026`** (cerca de 39 GB, não lidos pelos scripts)
  só entram no backup com `complementar_backup.py --incluir-nacionais`.
- **Arquivos acima de 2 GB.** Vários GeoPackages restaurados passam de 2 GB; o ArcGIS pode não
  abri-los (o QGIS abre).
- **Zips aninhados.** A VS recortada por UF está em zips dentro de outro zip; a restauração os
  expande (a não ser com `--manter-aninhados`) e os extrai de novo a cada rodada.

## Manutenção do backup

### Complementar com a conformidade SICAR x INCRA

`complementar_backup.py` copia para o backup o SICAR por estado, o INCRA e a pasta de trabalho da
conformidade, um zip por estado ou UF, conferindo cada um. Parte desses arquivos está no Dropbox
como "somente online": ao lê-los, o Dropbox os baixa para o disco C:. A simulação mostra quanto
será baixado e o espaço livre; o script para antes de um item que não caiba no C:.

```powershell
python complementar_backup.py                  # simulação
python complementar_backup.py --executar       # grava (rodar de novo só grava o que falta)
python organizar_backup.py --so-manifesto      # depois, regere o manifesto
```

### Atualizar o backup depois de reprocessar numa cópia restaurada

Quando uma etapa é refeita numa cópia restaurada (`restaurar_backup.py`), `atualizar_backup.py`
compara cada arquivo dos zips do backup com o da cópia (tamanho e CRC32) e regrava só os zips que
mudaram: arquivos diferentes são substituídos e arquivos novos entram no zip da mesma pasta. Cada
zip novo é conferido antes de trocar de lugar com o antigo, que vai para
`F:\BKP_PLANAVEG_substituidos_<data>` (fora do backup; apague depois de conferir). Arquivos novos
sem zip correspondente são só listados.

```powershell
python atualizar_backup.py --origem D:\PLANAVEG_TEMP              # simulação
python atualizar_backup.py --origem D:\PLANAVEG_TEMP --executar   # grava (rodar de novo é seguro)
python organizar_backup.py --so-manifesto                          # depois, regere o manifesto
```

Usado em 16/10/2026 para levar ao backup a inclusão do ICMBio na classe 4 (cômputo v0.9.0) e a
visualização regerada (v1.1.0), e em 21/10/2026 para o MonitoRAD na classe 2 (cômputo v1.0.0, visualização
v1.2.0). Os itens sem zip anterior (`Hierarquia\Tier2_MonitoRAD\Tier2_MonitoRAD.zip`,
`Reporte_Final\Planaveg_2026_Projetos_MonitoRAD.zip`, o original do MonitoRAD e `Validacao_MonitoRAD\`) foram
criados à parte, no mesmo padrão dos existentes. Em 24/10/2026, para o cômputo v1.2.0 (sem PANGIA, com FUNBIO) e a visualização v2.0.0: o zip da classe 4
(`Hierarquia\Tier4_Outros_Projetos\Tier4_Outros_Projetos.zip`) foi refeito do zero, porque o arquivo da classe mudou de nome
(`P2_Outros_Projetos_2026.gpkg`) e o antigo não deve ser restaurado; o original da FUNBIO e `Validacao_FUNBIO\` foram
acrescentados à parte; os demais zips, pelo `atualizar_backup.py`.
Em 04/11/2026, para o ajuste das partes FORA (bioma/UF mais próximos; cômputo v1.2.1, visualização v2.0.1): 14 zips
pelo `atualizar_backup.py` (Reporte_Final, visualização Brasil e logs, classe 2); acrescentados à parte os originais
`SFB_Floresta_TipoB_CNFP2025.gpkg`, `INCRA_Imoveis_Publicos_Nao_Destinados.gpkg` e `Projetos_Restauracao_ASL20261030.gpkg`
e as planilhas de análise da pasta `Computo_Planaveg_2026` (FPND, CAR não usado, áreas por bioma e UF, comparativos).
Em 05/11/2026, para o cômputo v1.3.0 (ASL na classe 4) e a visualização v2.1.0: 21 zips pelo `atualizar_backup.py`
(classes 4, 5, 7, 9 e 11, Insumos com `IN_ASL_2026.gpkg`, Reporte_Final, visualização Brasil, UFs e logs); `Validacao_ASL\`
acrescentada à parte. Nessa rodada o `_rodar_viz_monitorad.py` do zip da visualização Brasil foi gravado com o conteúdo do
GeoPackage: o manifesto dava a todos os membros desse zip o destino do GeoPackage (o `caminho_no_codigo` do zip é um arquivo
só). Corrigido em `organizar_backup.py` (`destino_rel`: membro com outro nome vai para a mesma pasta, com o próprio nome) e o
zip foi refeito com o script certo.
Não deixe a pasta `--antigos` dentro do Dropbox (ela é só para conferência, fora do backup).

### Manifesto

Depois de acrescentar ou trocar arquivos no backup, regere o manifesto e copie-o para
`manifesto/`:

```powershell
python organizar_backup.py --so-manifesto      # só relê o índice dos zips
python organizar_backup.py --verificar-crc     # idem + confere a integridade de todos os zips (lento)
```

Sem opções, `organizar_backup.py` simula a consolidação de registros soltos em
`_Registros_Processamento.zip`; `--executar` a aplica. As regras de classificação (repositório,
scripts, caminho no código) ficam em `classificar()`, no próprio script; atualize-as quando os
repositórios de processamento mudarem.


## Manutenção de dezembro/2026: liberar espaço em D: e F:

A pasta de trabalho `D:\PLANAVEG_TEMP` é uma cópia restaurada do backup usada nas rodadas de
outubro e novembro, e as pastas `F:\BKP_PLANAVEG_substituidos_<data>` guardam os zips antigos
que o `atualizar_backup.py` tirou do backup. O `limpar_planaveg_temp.py` apaga as duas, na
ordem abaixo, sem perder o que só existe em `D:` (tudo simula até receber `--executar`).
O `rodar_limpeza_dez2026.ps1` roda essa sequência inteira, pedindo confirmação antes de cada etapa
(`powershell -ExecutionPolicy Bypass -File .\rodar_limpeza_dez2026.ps1`; `-Inicio N` retoma da etapa N).
Os comandos equivalentes, um a um:

```powershell
cd C:\Users\User\OneDrive\Documentos\GitHub\backup_planaveg_2026
python limpar_planaveg_temp.py substituidos              # confere e mostra o que sai (~112 GB)
python limpar_planaveg_temp.py substituidos --executar
python limpar_planaveg_temp.py incluir --executar        # zipa no backup o que só está em D:
python organizar_backup.py --so-manifesto                # regrava o manifesto
copy F:\BKP_PLANAVEG\_manifesto_backup.csv manifesto\
python limpar_planaveg_temp.py conferir-d                # CRC de todos os arquivos de D: (~115 GB)
python limpar_planaveg_temp.py apagar-d --executar       # só apaga se não houver pendências
```

Ficam fora do backup, por serem versões anteriores: as visualizações v1.1, v1.2 e as duas v2.0
soltas na raiz de `D:\PLANAVEG_TEMP`, as pastas `_anterior_v1.0`, `_anterior_v1.1` e
`_anterior_v1.2.1` (classe 4 antes de PANGIA/FUNBIO/ASL), os `Total_FORA*.gpkg` e os
checkpoints `.pkl`. A conferência grava `F:\BKP_PLANAVEG\_conferencia_D_PLANAVEG_TEMP.csv` com o
lugar de cada arquivo de `D:` no backup.
