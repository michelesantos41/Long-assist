-- Execute no banco dados/processados/logiguard.sqlite
-- 1. Taxa de SLA por transportadora: vencidos cumpridos / vencidos
SELECT Transportadora, COUNT(*) AS Pacotes,
       SUM(Flag_Prazo_Vencido) AS Prazo_Vencido,
       ROUND(100.0 * SUM(Flag_SLA_Cumprido) /
             NULLIF(SUM(Flag_Prazo_Vencido), 0), 2) AS SLA_Pct
FROM fato_transportes
GROUP BY Transportadora
ORDER BY SLA_Pct DESC;

-- 2. Rotas com maior impacto estimado; exibir volume para contextualizar.
SELECT Rota, COUNT(*) AS Pacotes,
       SUM(Flag_Avariado) AS Avarias, SUM(Flag_Extraviado) AS Extravios,
       ROUND(SUM(Impacto_Estimado_BRL), 2) AS Impacto_BRL
FROM fato_transportes
GROUP BY Rota
ORDER BY Impacto_BRL DESC;

-- 3. Pacotes em trânsito com prazo vencido (fila operacional).
SELECT ID_Pacote, Rota, Transportadora, Data_Prometida, Data_Referencia,
       CAST(julianday(Data_Referencia)-julianday(Data_Prometida) AS INTEGER) AS Dias_Desde_Prazo
FROM fato_transportes
WHERE Flag_Pendente_Atrasado = 1
ORDER BY Dias_Desde_Prazo DESC, ID_Pacote;

-- 4. Alertas simulados: triagem, não confirmação de fraude.
SELECT ID_Pacote, Rota, Transportadora, Data_Entrega
FROM fato_transportes
WHERE Flag_Alerta_GPS = 1;
