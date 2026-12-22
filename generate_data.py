"""Gera uma base FICTÍCIA de pacotes expedidos, sem dados pessoais reais."""
from __future__ import annotations

import argparse
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

HUBS = {"SP": "Hub SP-01", "MG": "Hub MG-03", "RJ": "Hub RJ-02",
        "PR": "Hub PR-01", "SC": "Hub SC-04"}
# Distâncias aproximadas exclusivamente para fins de simulação, não roteirização.
DISTANCIAS = {
    ("MG", "SP"): 590, ("MG", "RJ"): 435, ("MG", "PR"): 1000, ("MG", "SC"): 1300,
    ("RJ", "SP"): 430, ("PR", "RJ"): 850, ("RJ", "SC"): 1150,
    ("PR", "SP"): 410, ("SC", "SP"): 700, ("PR", "SC"): 300,
}
TRANSPORTADORAS = ("TRP-A", "TRP-B", "TRP-C")
MODALIDADES = ("Expresso", "Standard")
STATUS = ("Entregue", "Avariado", "Extraviado", "Devolvido", "Em trânsito")


def gerar_dados(n: int = 1000, seed: int = 42,
                inicio: date = date(2026, 1, 1),
                referencia: date = date(2026, 6, 30)) -> pd.DataFrame:
    if n < 1:
        raise ValueError("A quantidade de pacotes deve ser positiva.")
    if referencia < inicio:
        raise ValueError("A data de referência não pode anteceder o início.")
    rng = np.random.default_rng(seed)
    linhas = []
    dias = (referencia - inicio).days

    for i in range(1, n + 1):
        origem, destino = rng.choice(list(HUBS), size=2, replace=False)
        distancia = DISTANCIAS.get((origem, destino), DISTANCIAS.get((destino, origem)))
        if distancia is None:
            raise RuntimeError("Rota não configurada.")
        transportadora = str(rng.choice(TRANSPORTADORAS, p=[.45, .35, .20]))
        motorista = f"{transportadora}-MOT-{int(rng.integers(1, 13)):02d}"
        modalidade = str(rng.choice(MODALIDADES, p=[.25, .75]))
        envio = inicio + timedelta(days=int(rng.integers(0, dias + 1)))
        prazo_dias = max(1, int(np.ceil(distancia / 500))) + (modalidade == "Standard")
        prazo = envio + timedelta(days=prazo_dias)
        # Diferenças são hipóteses de simulação, não resultados de empresas.
        risco = {"TRP-A": .08, "TRP-B": .15, "TRP-C": .23}[transportadora]
        atraso = int(rng.integers(1, 5)) if rng.random() < risco else -int(rng.integers(0, 2))
        fechamento = max(envio, prazo + timedelta(days=atraso))
        desfecho = str(rng.choice(STATUS[:4], p=[.96, .015, .008, .017]))
        finalizado = fechamento <= referencia
        status = desfecho if finalizado else "Em trânsito"
        entrega = fechamento if status == "Entregue" else None
        causa = str(rng.choice(["Queda", "Molhado", "Embalagem rasgada", "Esmagamento"])) if status == "Avariado" else None
        peso = round(float(rng.uniform(.15, 18)), 2)
        valor = round(float(rng.uniform(20, 1500)), 2)
        frete = round((7 + distancia * .014 + peso * 1.25) * (1.3 if modalidade == "Expresso" else 1) * float(rng.uniform(.9, 1.1)), 2)
        # Perda estimada simulada; não representa sinistro liquidado.
        perda = valor if status == "Extraviado" else round(valor * float(rng.uniform(.15, .75)), 2) if status == "Avariado" else 0.0
        custo_reenvio = frete if status in ("Avariado", "Extraviado") else 0.0
        desvio = bool(status == "Entregue" and rng.random() < .025)
        linhas.append({
            "ID_Pacote": f"PKG-{inicio.year}-{i:06d}",
            "Data_Envio": envio.isoformat(),
            "Data_Prometida": prazo.isoformat(),
            "Data_Entrega": entrega.isoformat() if entrega else None,
            "Data_Encerramento": fechamento.isoformat() if finalizado else None,
            "Data_Referencia": referencia.isoformat(),
            "Hub_Origem": HUBS[origem],
            "Hub_Destino": HUBS[destino],
            "Rota": f"{origem} → {destino}",
            "Transportadora": transportadora,
            "ID_Motorista": motorista,
            "Modalidade": modalidade,
            "Distancia_Rota_KM": distancia,
            "Peso_KG": peso,
            "Status_Final": status,
            "Causa_Avaria": causa,
            "Valor_Carga_BRL": valor,
            "Custo_Frete_BRL": frete,
            "Perda_Mercadoria_Estimada_BRL": perda,
            "Custo_Reenvio_Estimado_BRL": custo_reenvio,
            "Alerta_Desvio_GPS": "Sim" if desvio else "Não",
        })
    return pd.DataFrame(linhas)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registros", type=int, default=5000)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--inicio", type=date.fromisoformat, default=date(2026, 1, 1))
    parser.add_argument("--referencia", type=date.fromisoformat, default=date(2026, 6, 30))
    parser.add_argument("--saida", type=Path, default=Path("dados/logistics_data_raw.csv"))
    args = parser.parse_args()
    df = gerar_dados(args.registros, args.seed, args.inicio, args.referencia)
    args.saida.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(args.saida, index=False, encoding="utf-8")
    print(f"{len(df):,} pacotes fictícios gerados em {args.saida}")


if __name__ == "__main__":
    main()
