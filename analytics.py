"""Validação, indicadores de transporte e exportação para Looker Studio/SQLite."""
from __future__ import annotations

import argparse
from pathlib import Path
import sqlite3

import numpy as np
import pandas as pd

from generate_data import STATUS

DATA_COLS = ["Data_Envio", "Data_Prometida", "Data_Entrega",
             "Data_Encerramento", "Data_Referencia"]
NUM_COLS = ["Distancia_Rota_KM", "Peso_KG", "Valor_Carga_BRL", "Custo_Frete_BRL",
            "Perda_Mercadoria_Estimada_BRL", "Custo_Reenvio_Estimado_BRL"]
GROUP_COLS = ["ID_Pacote", "Hub_Origem", "Hub_Destino", "Rota", "Transportadora",
              "ID_Motorista", "Modalidade", "Status_Final", "Alerta_Desvio_GPS"]


def preparar_base(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    faltantes = set(DATA_COLS + NUM_COLS + GROUP_COLS + ["Causa_Avaria"]) - set(df.columns)
    if faltantes:
        raise ValueError(f"Colunas ausentes: {sorted(faltantes)}")
    if df.empty or df[GROUP_COLS].isna().any().any() or df.ID_Pacote.duplicated().any():
        raise ValueError("Base vazia, chaves/atributos nulos ou ID_Pacote duplicado.")
    if df[GROUP_COLS].astype(str).apply(lambda s: s.str.strip().eq("")).any().any():
        raise ValueError("Atributos obrigatórios vazios.")
    for col in DATA_COLS:
        df[col] = pd.to_datetime(df[col], errors="raise", format="%Y-%m-%d")
    for col in NUM_COLS:
        df[col] = pd.to_numeric(df[col], errors="raise")
    if not np.isfinite(df[NUM_COLS].to_numpy(dtype=float)).all() or (df[NUM_COLS] < 0).any().any():
        raise ValueError("Valores numéricos inválidos ou negativos.")
    if df[["Data_Envio", "Data_Prometida", "Data_Referencia"]].isna().any().any():
        raise ValueError("Datas obrigatórias ausentes.")
    if df.Data_Referencia.nunique() != 1:
        raise ValueError("Use uma única data de referência por extração.")
    if not df.Status_Final.isin(STATUS).all() or not df.Alerta_Desvio_GPS.isin(["Sim", "Não"]).all():
        raise ValueError("Status ou alerta GPS desconhecido.")
    entregue = df.Status_Final.eq("Entregue")
    encerrado = df.Status_Final.ne("Em trânsito")
    if (entregue != df.Data_Entrega.notna()).any() or (encerrado != df.Data_Encerramento.notna()).any():
        raise ValueError("Datas de entrega/encerramento incoerentes com o status.")
    for col in ["Data_Entrega", "Data_Encerramento"]:
        if ((df[col] < df.Data_Envio) | (df[col] > df.Data_Referencia)).any():
            raise ValueError(f"{col} fora do intervalo permitido.")
    if (df.loc[entregue, "Data_Entrega"] != df.loc[entregue, "Data_Encerramento"]).any():
        raise ValueError("Entrega e encerramento devem coincidir quando entregue.")
    if ((df.Data_Prometida < df.Data_Envio) | (df.Data_Envio > df.Data_Referencia)).any():
        raise ValueError("Envio, prazo ou data de referência inválidos.")
    if (df.Hub_Origem == df.Hub_Destino).any():
        raise ValueError("A rota precisa ter origem e destino distintos.")
    if ((df.Status_Final.eq("Avariado")) & df.Causa_Avaria.isna()).any():
        raise ValueError("Informe a causa das avarias.")
    perda_ocorrencia = df.Status_Final.isin(["Avariado", "Extraviado"])
    if (df.Perda_Mercadoria_Estimada_BRL > df.Valor_Carga_BRL).any() or (
        df.loc[~perda_ocorrencia, ["Perda_Mercadoria_Estimada_BRL", "Custo_Reenvio_Estimado_BRL"]] != 0
    ).any().any():
        raise ValueError("Estimativas de perda incompatíveis com o status ou valor da carga.")
    if (df.Alerta_Desvio_GPS.eq("Sim") & ~entregue).any():
        raise ValueError("Alerta GPS de entrega só pode existir em pacote entregue.")

    df["Mes_Envio"] = df.Data_Envio.dt.strftime("%Y-%m")
    df["Flag_Entregue"] = entregue.astype(int)
    df["Flag_Entrega_No_Prazo"] = (entregue & df.Data_Entrega.le(df.Data_Prometida)).astype(int)
    # SLA de vencidos: usa apenas pacotes cujo prazo já chegou à data de corte.
    vencido = df.Data_Prometida.le(df.Data_Referencia)
    df["Flag_Prazo_Vencido"] = vencido.astype(int)
    df["Flag_SLA_Cumprido"] = (vencido & df.Flag_Entrega_No_Prazo.eq(1)).astype(int)
    df["Flag_Entrega_Atrasada"] = (entregue & df.Data_Entrega.gt(df.Data_Prometida)).astype(int)
    df["Flag_Pendente"] = (~encerrado).astype(int)
    df["Flag_Pendente_Atrasado"] = (~encerrado & vencido).astype(int)
    for nome in ("Avariado", "Extraviado", "Devolvido"):
        df[f"Flag_{nome}"] = df.Status_Final.eq(nome).astype(int)
    df["Flag_Alerta_GPS"] = df.Alerta_Desvio_GPS.eq("Sim").astype(int)
    df["Lead_Time_Dias"] = (df.Data_Entrega - df.Data_Envio).dt.days.astype("Int64")
    df["Impacto_Estimado_BRL"] = (df.Perda_Mercadoria_Estimada_BRL + df.Custo_Reenvio_Estimado_BRL).round(2)
    return df


def resumir(df: pd.DataFrame, dimensoes: list[str] | None = None) -> pd.DataFrame:
    campos = ["Flag_Entregue", "Flag_Entrega_No_Prazo", "Flag_Prazo_Vencido", "Flag_SLA_Cumprido",
              "Flag_Entrega_Atrasada", "Flag_Pendente", "Flag_Pendente_Atrasado", "Flag_Avariado",
              "Flag_Extraviado", "Flag_Devolvido", "Flag_Alerta_GPS"]
    somas = {c.removeprefix("Flag_"): (c, "sum") for c in campos}
    agg = {"Pacotes": ("ID_Pacote", "count"), **somas,
           "Frete_BRL": ("Custo_Frete_BRL", "sum"),
           "Frete_Entregues_BRL": ("Frete_Entregues_BRL", "sum"),
           "Perda_Mercadoria_BRL": ("Perda_Mercadoria_Estimada_BRL", "sum"),
           "Custo_Reenvio_BRL": ("Custo_Reenvio_Estimado_BRL", "sum"),
           "Impacto_Estimado_BRL": ("Impacto_Estimado_BRL", "sum"),
           "Lead_Time_Medio_Dias": ("Lead_Time_Dias", "mean")}
    df = df.assign(Frete_Entregues_BRL=df.Custo_Frete_BRL * df.Flag_Entregue)
    grupo = dimensoes or ["Escopo"]
    if not dimensoes:
        df = df.assign(Escopo="Total")
    resultado = df.groupby(grupo, dropna=False).agg(**agg).reset_index()

    def dividir(num, den, fator=1):
        return (resultado[num] / resultado[den].replace(0, np.nan) * fator).round(2)

    resultado["OTD_Pct"] = dividir("Entrega_No_Prazo", "Entregue", 100)
    resultado["SLA_Vencidos_Pct"] = dividir("SLA_Cumprido", "Prazo_Vencido", 100)
    resultado["Avaria_Pct"] = dividir("Avariado", "Pacotes", 100)
    resultado["Extravio_Pct"] = dividir("Extraviado", "Pacotes", 100)
    resultado["Devolucao_Pct"] = dividir("Devolvido", "Pacotes", 100)
    resultado["Alerta_GPS_Pct_Entregues"] = dividir("Alerta_GPS", "Entregue", 100)
    resultado["Frete_Medio_Pacote_BRL"] = dividir("Frete_BRL", "Pacotes")
    resultado["Frete_Medio_Entregue_BRL"] = dividir("Frete_Entregues_BRL", "Entregue")
    return resultado.round(2)


def executar(entrada: Path, saida: Path) -> dict[str, pd.DataFrame]:
    df = preparar_base(pd.read_csv(entrada, dtype={"ID_Pacote": "string"}))
    tabelas = {
        "fato_transportes": df,
        "kpi_geral": resumir(df),
        "kpi_transportadora": resumir(df, ["Transportadora"]),
        "kpi_rota": resumir(df, ["Rota", "Hub_Origem", "Hub_Destino"]),
        "kpi_hub": resumir(df, ["Hub_Origem"]),
        "kpi_mes": resumir(df, ["Mes_Envio"]),
        "ocorrencias": df.loc[df.Status_Final.isin(["Avariado", "Extraviado", "Devolvido"]) |
                             df.Flag_Pendente_Atrasado.eq(1) | df.Flag_Entrega_Atrasada.eq(1) |
                             df.Flag_Alerta_GPS.eq(1)],
    }
    saida.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(saida / "logiguard.sqlite") as conn:
        for nome, tabela in tabelas.items():
            tabela.to_csv(saida / f"{nome}.csv", index=False, encoding="utf-8", date_format="%Y-%m-%d")
            tabela.to_sql(nome, conn, if_exists="replace", index=False)
    return tabelas


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--entrada", type=Path, default=Path("dados/logistics_data_raw.csv"))
    parser.add_argument("--saida", type=Path, default=Path("dados/processados"))
    args = parser.parse_args()
    tabelas = executar(args.entrada, args.saida)
    colunas = ["Pacotes", "Entregue", "OTD_Pct", "SLA_Vencidos_Pct", "Avariado", "Extraviado",
               "Pendente_Atrasado", "Frete_BRL", "Impacto_Estimado_BRL"]
    print(tabelas["kpi_geral"][colunas].to_string(index=False))
    print(f"Arquivos CSV e SQLite disponíveis em {args.saida}")


if __name__ == "__main__":
    main()
