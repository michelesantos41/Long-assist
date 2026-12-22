# Dados operacionais da demonstração

Estas tabelas são fotografias sintéticas do estado inicial do LogiGuard Assist, às 14:30 do relógio simulado. Não representam o histórico de 5.000 pacotes nem uma operação real.

- docas.csv: seis docas, duas livres, três ocupadas e uma em manutenção; previsão ilustrativa de descarga de 45 minutos.
- drivers.csv: seis identificadores fictícios; três disponíveis.
- produtividade_turno.csv: 18.450 pacotes processados de 25.000, ritmo hipotético constante de 3.000 pacotes/hora.

A interface usa os valores iniciais equivalentes incorporados ao JavaScript para funcionar diretamente no navegador e sem internet. Os CSVs são documentos de referência para futura integração e não são carregados automaticamente. As interações atualizam o estado em memória; recarregar ou reiniciar restaura o cenário inicial. A previsão de conclusão é calculada pela quantidade restante dividida pelo ritmo simulado.

Não contém nomes reais, coordenadas, credenciais, dados de clientes ou contatos.
