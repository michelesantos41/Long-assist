# LogiGuard | Analytics & Assist

Projeto de portfólio de análise de transportes e proposta de inteligência operacional. Une um dashboard histórico de indicadores logísticos e uma demonstração interativa de chatbot.

**Todos os dados são sintéticos.** Não se trata de um sistema oficial da Shopee nem de uma integração em produção, e os resultados não são benchmarks operacionais reais.

## Iniciar a demonstração

- Abra [docs/index.html](docs/index.html) em um navegador. Não precisa instalar nada, conectar-se ao WhatsApp ou executar um servidor.
- Na tela, simule a chegada de uma carreta, consulte docas possíveis, atribua uma doca livre, avance 15 minutos, consulte o processamento e solicite apoio simulado.
- O chatbot usa regras locais para consultar o estado da sessão. Não usa IA generativa nem acessa sistemas externos.
- Na aba **Projeto**, consulte a arquitetura proposta e o roteiro de apresentação.
- O aplicativo está preparado para publicação estática no GitHub Pages, pela branch main e pasta /docs.

## Estrutura do repositório

| Arquivo ou pasta | Finalidade |
|---|---|
| docs/index.html | Protótipo interativo independente de servidor |
| dados/monitoramento_demo/ | CSVs do estado inicial simulado de docas, drivers e produtividade |
| dados/logistics_data_raw.csv | 5.000 registros de transporte sintéticos |
| dados/processados/ | Base tratada, indicadores, ocorrências e banco SQLite |
| analytics.py, generate_data.py | Geração, validação e análise de dados |
| sql/analises.sql | Consultas de análise |
| looker_studio.md | Instruções de conexão e configuração dos indicadores históricos |
| tests/ | Testes de consistência e reprodutibilidade |

## Cenários da demonstração

| Pergunta ao assistente | Informação retornada |
|---|---|
| Minha carreta chegou. Quais docas estão liberadas? | Docas livres e previsão de disponibilidade |
| Qual é o tempo de descarga? | Estimativa segundo o cenário simulado |
| Quantos pacotes foram processados? | Volume realizado, meta, pendências e ETA |
| Quais drivers estão disponíveis para apoio? | Disponibilidade fictícia por modalidade |
| Preciso de apoio de motorista. Simule uma solicitação. | Pedido simulado, pendente de validação da liderança |

## Integração futura

YMS, WMS e TMS/escala → base de eventos → n8n → chatbot e dashboard. Antes de qualquer implantação em produção, seriam necessários dados autorizados, autenticação, perfis de acesso, validação da liderança, atualização de disponibilidade, controles de jornada, auditoria e avaliação da acurácia das previsões.

O CSV histórico utiliza corte em 30/06/2026. O turno de monitoramento do chatbot é um cenário fictício separado, não inferido da base histórica.

---

# LogiGuard Analytics
## Análise de transporte, nível de serviço e custos

Projeto de portfólio para demonstrar competências de **Analista de Transportes com ênfase em Dados**. O objetivo é transformar dados de expedição e entregas em indicadores operacionais, financeiros e em uma fila de ocorrências para investigação.

> Este projeto usa exclusivamente dados sintéticos. As taxas, valores, transportadoras, motoristas e distâncias são hipóteses de simulação, não benchmarks, rotas calculadas, resultados reais nem evidência de fraude. Nenhum CPF, nome de cliente ou outro identificador pessoal real é necessário.

## Perguntas de negócio

- Qual é o OTD (pontualidade entre os pacotes efetivamente entregues)?
- Qual parcela dos pacotes com prazo vencido foi entregue no prazo?
- Em quais rotas, hubs e transportadoras estão concentradas as perdas e os atrasos, considerando o volume?
- Qual o custo médio de frete por pacote e por pacote entregue?
- Quais pacotes continuam em trânsito depois do prazo prometido?

## Fluxo de dados

```mermaid
flowchart LR
  A[Gerador de dados fictícios] --> B[CSV bruto]
  B --> C[Validação e cálculo de flags]
  C --> D[Fato de pacotes]
  D --> E[Indicadores e ocorrências CSV]
  D --> F[(SQLite)]
  D --> G[Looker Studio]
```

## Como executar

Python 3.10 ou superior. Na pasta do projeto:

```bash
python -m venv .venv
```

Ative o ambiente (Windows: `.venv\Scripts\activate`; macOS/Linux: `source .venv/bin/activate`), depois:

```bash
python -m pip install -r requirements.txt
python generate_data.py --registros 5000 --seed 42 --referencia 2026-06-30
python analytics.py
python -m unittest discover -s tests -v
```

A data inicial padrão é 2026-01-01. Use `--inicio AAAA-MM-DD` para alterá-la. Adicione `--help` a qualquer script para ver as opções. O gerador original era centrado em ocorrências; a versão atual simula também o prazo, o desfecho e os custos por pacote, mantendo o identificador, hubs, motoristas, status, avarias e alertas.

## Arquivos e responsabilidades

| Arquivo | Finalidade |
|---|---|
| generate_data.py | Gera pacotes fictícios com RNG local e parâmetros de volume e data |
| analytics.py | Valida integridade, deriva indicadores e exporta CSV e SQLite |
| sql/analises.sql | Quatro consultas práticas de SQL |
| tests/test_analytics.py | Testes de integridade, reprodutibilidade, métricas e exportação |
| looker_studio.md | Guia para construir um dashboard e campos calculados |
| dados/logistics_data_raw.csv | Base bruta de demonstração |
| dados/processados/fato_transportes.csv | Base tratada, uma linha por pacote |
| dados/processados/kpi_geral.csv | Indicadores consolidados |
| dados/processados/kpi_transportadora.csv | Indicadores por transportadora |
| dados/processados/kpi_rota.csv | Indicadores por rota |
| dados/processados/kpi_hub.csv | Indicadores por hub de origem |
| dados/processados/kpi_mes.csv | Indicadores por mês de expedição |
| dados/processados/ocorrencias.csv | Pacotes que exigem triagem |
| dados/processados/logiguard.sqlite | Todas as tabelas, prontas para SQL |

## Dicionário resumido

| Campos | Conceito |
|---|---|
| ID_Pacote | Chave única por pacote; não representa uma viagem ou um veículo |
| Data_Envio, Data_Prometida | Expedição e prazo acordado |
| Data_Referencia | Data de corte, interpretada como fim do dia |
| Data_Entrega | Preenchida exclusivamente quando entregue |
| Data_Encerramento | Data do desfecho final; vazia para em trânsito |
| Transportadora, Modalidade, ID_Motorista | Identificadores e categorias inteiramente fictícios |
| Rota, Hub_Origem, Hub_Destino | Trecho origem-destino e unidades logísticas |
| Distancia_Rota_KM, Peso_KG | Medidas aproximadas simuladas; distância se repete entre pacotes da mesma rota |
| Valor_Carga_BRL | Valor estimado da mercadoria |
| Custo_Frete_BRL | Frete atribuído ao pacote |
| Perda_Mercadoria_Estimada_BRL | Estimativa de perda de mercadoria em avaria ou extravio |
| Custo_Reenvio_Estimado_BRL | Estimativa adicional de reenvio em avaria ou extravio |
| Impacto_Estimado_BRL | Soma das duas estimativas; não é prejuízo contabilizado |
| Status_Final, Causa_Avaria | Desfecho e motivo; status em trânsito é provisório na data de corte |
| Alerta_Desvio_GPS | Flag aleatória simulada para treinar triagem; não existe latitude, longitude ou algoritmo GPS real |
| Lead_Time_Dias | Data da entrega menos data de expedição em dias corridos; vazio quando não entregue |
| Flag_* | Indicadores numéricos 0 ou 1 para agregação correta |

## Definições dos indicadores

| Indicador | Fórmula e interpretação |
|---|---|
| OTD | Entregues até o prazo / entregues. Não inclui pacotes pendentes ou com outro desfecho. |
| SLA dos vencidos | Pacotes com prazo até a referência e entregues no prazo / todos os pacotes cujo prazo chegou ou passou. Inclui não entregues vencidos no denominador. |
| Avaria, extravio, devolução | Respectivo status / todos os pacotes expedidos da seleção. A base é uma fotografia na data de corte. |
| Pendentes atrasados | Pacotes em trânsito com prazo menor ou igual à data de referência (fim do dia). |
| Lead time médio | Média dos dias corridos de trânsito apenas das entregas concluídas. |
| Frete médio por pacote | Soma de frete / pacotes expedidos. |
| Frete médio do entregue | Soma de frete apenas dos pacotes entregues / quantidade entregue. |
| Impacto estimado | Perda de mercadoria estimada + custo estimado de reenvio. |
| Alertas GPS | Alertas / pacotes entregues, para triagem e não acusação. |

Sem denominador, a métrica percentual permanece vazia. Os indicadores são agregados por contagens e somas, nunca por média simples de percentuais de grupos. O prazo utiliza dias corridos, sem feriados ou calendário operacional real.

## Demonstração reproduzível

A amostra incluída usa 5.000 pacotes, seed 42, expedição entre 01/01/2026 e 30/06/2026 e corte no fim de 30/06/2026.

| KPI | Resultado simulado |
|---|---:|
| Pacotes expedidos | 5.000 |
| Pacotes entregues | 4.752 |
| Entregas no prazo | 4.146 |
| OTD | 87,25% |
| SLA dos vencidos | 83,82% (4.138 de 4.937) |
| Avariados / extraviados | 71 / 38 |
| Pendentes atrasados | 9 |
| Lead time médio | 2,41 dias |
| Frete total | R$ 152.940,14 |
| Frete médio por pacote | R$ 30,59 |
| Impacto estimado de ocorrências | R$ 55.034,78 |

Exemplo de análise: na simulação, a TRP-C tem o menor SLA dos vencidos (75,74%, em 1.022 pacotes expedidos), enquanto a TRP-A tem 89,21% (2.199 pacotes). Antes de propor ações, segmentaria por rota, modalidade e mês e examinaria os registros da fila de ocorrências. Diferenças são sinais analíticos, não prova de causa ou culpa.

## Evolução planejada

1. Construir o dashboard do Looker Studio (guia em looker_studio.md).
2. Usar calendário e dimensões se o projeto evoluir para um modelo estrela.
3. Integrar dados reais somente quando autorizados, com validação, controle de acesso, dados minimizados e regras de negócio documentadas.
4. Adicionar viagens, capacidade, quilometragem efetiva e custo por viagem em outra tabela; evitar somar distâncias por pacote como se fossem veículos.
5. Adicionar eventos de tracking e geolocalização autorizada, para medir divergências de GPS reais.

**Limitações:** não há conexão com TMS, GPS, API, base corporativa, dados reais ou relatório publicado no Looker Studio; não mede OTIF, ocupação, consumo de combustível nem custo por quilômetro de viagem, pois exigem outras granularidades e campos.
