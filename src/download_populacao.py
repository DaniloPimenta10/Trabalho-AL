# [IA] Claude (Anthropic, Opus 5.5) - 05/12/2026 - Script desenvolvido com o auxílio de inteligência
# artificial, para dar mais agilidade à produção do trabalho: download único da população residente
# do Censo 2022 (IBGE) dos municípios do ES, congelada em data/ibge/ com hash SHA-256 em manifesto.
"""Download único da população do Censo 2022 (IBGE) para a Etapa 8 (c).

Fonte: API de agregados do IBGE (SIDRA), tabela 4709 "População residente" (Censo Demográfico
2022), variável 93, nível municipal (N6) restrito ao Espírito Santo (N3 = 32).

Como os dados de dengue, este arquivo é baixado UMA vez e salvo sem edição em
data/ibge/censo2022_populacao_es.json; data/ibge/MANIFEST_populacao.txt guarda data/hora, URL,
número de municípios e o SHA-256. O run_all.py não acessa a internet: só lê a cópia congelada.
"""
import datetime
import hashlib
import json
import pathlib

import requests

URL = ("https://servicodados.ibge.gov.br/api/v3/agregados/4709/periodos/2022/variaveis/93"
       "?localidades=N6[N3[32]]")


def sha256_arquivo(caminho: pathlib.Path) -> str:
    h = hashlib.sha256()
    with open(caminho, "rb") as f:
        for bloco in iter(lambda: f.read(4096), b""):
            h.update(bloco)
    return h.hexdigest()


def baixar_populacao() -> None:
    raiz = pathlib.Path(__file__).resolve().parent.parent
    dir_ibge = raiz / "data" / "ibge"
    destino = dir_ibge / "censo2022_populacao_es.json"
    manifesto = dir_ibge / "MANIFEST_populacao.txt"

    if destino.exists():
        raise SystemExit(f"{destino} já existe: os dados estão congelados e não serão baixados de novo.")

    dir_ibge.mkdir(parents=True, exist_ok=True)
    resposta = requests.get(URL, timeout=60)
    resposta.raise_for_status()
    destino.write_bytes(resposta.content)              # resposta salva sem nenhuma edição

    series = json.loads(resposta.content)[0]["resultados"][0]["series"]
    manifesto.write_text(
        f"Data e Hora do Download: {datetime.datetime.now()}\n"
        "fonte,url,num_municipios,sha256\n"
        f"IBGE Censo 2022 tabela 4709 variavel 93,{URL},{len(series)},{sha256_arquivo(destino)}\n",
        encoding="utf-8",
    )
    print(f"{len(series)} municípios salvos em {destino}")


if __name__ == "__main__":
    baixar_populacao()
# [/IA]
