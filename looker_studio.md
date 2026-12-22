# Dashboard de transporte no Looker Studio

## 1. Conectar os dados

### Opção recomendada: Google Planilhas

1. No Google Planilhas, crie uma planilha vazia.
2. Importe `dados/processados/fato_transportes.csv` em uma aba chamada **fato_transportes**.
3. Confira se a primeira linha contém os cabeçalhos e se as datas e valores numéricos foram interpretados corretamente. O CSV usa vírgula como separador de colunas, ponto decimal e datas AAAA-MM-DD. Se necessário, ajuste a localidade da planilha para importar com ponto decimal.
4. Acesse https://lookerstudio.google.com/, crie um relatório, adicione uma fonte **Google Planilhas**, selecione a planilha e a aba fato_transportes. Use a primeira linha como cabeçalho.
5. Quando você regenerar uma base completa, substitua o conteúdo da aba (não acrescente registros duplicados).

### Alternativa: CSV

Na criação da fonte, procure o conector Upload de arquivo CSV e envie a base fato_transportes.csv para um novo conjunto. Não envie repetidamente a base completa a um mesmo conjunto: o carregamento acrescenta os dados e pode duplicar registros.

## 2. Configurar a fonte

- ID_Pacote, Rota, Transportadora, Hub_Origem, Hub_Destino, Status_Final e Modalidade: Texto.
- Data_Envio, Data_Prometida, Data_Entrega e Data_Referencia: Data. Utilize Data_Envio como dimensão de período para acompanhar coortes expedidas.
- Flag_*: Número (valores 0 e 1).
- Valor_Carga_BRL, Custo_Frete_BRL, Impacto_Estimado_BRL e demais custos: Número/Moeda BRL.
- Lead_Time_Dias: Número. Não substitua os dias nulos dos não entregues por zero.

## 3. Criar campos calculados

Na edição da fonte de dados, adicione os campos abaixo separadamente, informando o nome e colando apenas sua fórmula. Use formato **Percentual** nos campos de taxa e moeda BRL nos campos monetários. As fórmulas de percentual retornam uma fração de 0 a 1; não multiplique por 100. NULLIF evita dividir por zero.

| Nome | Fórmula |
|---|---|
| Pacotes | COUNT_DISTINCT(ID_Pacote) |
| Entregues | SUM(Flag_Entregue) |
| Entregas no prazo | SUM(Flag_Entrega_No_Prazo) |
| OTD | SUM(Flag_Entrega_No_Prazo) / NULLIF(SUM(Flag_Entregue), 0) |
| SLA dos vencidos | SUM(Flag_SLA_Cumprido) / NULLIF(SUM(Flag_Prazo_Vencido), 0) |
| Avarias | SUM(Flag_Avariado) |
| Extravios | SUM(Flag_Extraviado) |
| Taxa de avaria | SUM(Flag_Avariado) / NULLIF(COUNT_DISTINCT(ID_Pacote), 0) |
| Taxa de extravio | SUM(Flag_Extraviado) / NULLIF(COUNT_DISTINCT(ID_Pacote), 0) |
| Taxa de devolução | SUM(Flag_Devolvido) / NULLIF(COUNT_DISTINCT(ID_Pacote), 0) |
| Pendentes atrasados | SUM(Flag_Pendente_Atrasado) |
| Frete total | SUM(Custo_Frete_BRL) |
| Frete médio por pacote | SUM(Custo_Frete_BRL) / NULLIF(COUNT_DISTINCT(ID_Pacote), 0) |
| Lead time médio | AVG(Lead_Time_Dias) |
| Impacto estimado | SUM(Impacto_Estimado_BRL) |
| Alertas GPS | SUM(Flag_Alerta_GPS) |

Todos os campos de contagem pressupõem que ID_Pacote seja único na tabela. Não combine os CSVs de resumo com a tabela de fatos sem controlar a granularidade: isso pode duplicar valores. As taxas devem ser recalculadas pelo numerador e denominador ao filtrar.

## 4. Organizar o dashboard

### Página 1 — Visão executiva

- Filtros: período pela data de envio, transportadora, hub de origem, modalidade.
- Cartões: Pacotes, Entregues, OTD, SLA dos vencidos, Pendentes atrasados, Frete total e Impacto estimado.
- Série temporal: Data_Envio por mês × SLA dos vencidos.
- Barras: Transportadora × SLA dos vencidos, incluir volume de pacotes em uma tabela complementar.
- Barras: Rota × Impacto estimado.

### Página 2 — Desempenho operacional

- Tabela: Hub_Origem, Rota, Transportadora, Pacotes, OTD, SLA dos vencidos e Lead time médio.
- Barras empilhadas: Transportadora × Pacotes, com Status_Final como dimensão de detalhamento.
- Fila diária: tabela com ID_Pacote, Data_Prometida, Status_Final, Rota, Transportadora; filtro de inclusão Flag_Pendente_Atrasado = 1.
- Tabela de ocorrências: visualize atrasos, avarias, extravios, devoluções e alertas simulados. Para cada tipo, use um filtro correspondente.

### Página 3 — Custos e perdas

- Cartões: Frete total, Frete médio por pacote e Impacto estimado.
- Barras: Rota × Frete total; outro gráfico com frete médio por pacote.
- Tabela: Transportadora, Rota, Pacotes, frete médio, impacto estimado, taxa de avaria e taxa de extravio.
- Série temporal: Data_Envio por mês × Impacto estimado.

## 5. Conferir antes de publicar

Sem filtros, a amostra de 5.000 pacotes deve apresentar OTD de 87,25%, SLA dos vencidos de 83,82%, 9 pendências atrasadas, frete de R$ 152.940,14 e impacto estimado de R$ 55.034,78. Coloque no cabeçalho do relatório: **Dados sintéticos | Corte: 30/06/2026**.

Use as tabelas KPI para conferir os resultados por segmento. Não apresente as informações como resultados reais ou evidência de fraude. O relatório ainda precisa ser criado na sua conta; este pacote não publica automaticamente um dashboard.

## Documentação oficial

- Conectar Google Planilhas: https://docs.cloud.google.com/data-studio/tutorial-create-a-google-sheets-data-source
- Upload CSV: https://docs.cloud.google.com/data-studio/upload-csv-files
- Campos calculados: https://docs.cloud.google.com/data-studio/about-calculated-fields
- NULLIF: https://docs.cloud.google.com/data-studio/nullif
