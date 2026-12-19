# Desempenho do Remaster em 1600 × 900

Três cenas por fase com o monitor lateral ativo, sem sincronização vertical. Tempos entre quadros em milissegundos. A onda é considerada ativa quando ocupa mais de 128 pixels. Foram excluídos o início de cada carregamento, a captura PNG e dois quadros de cada lado dela, além de registros incompletos.

P95 indica o tempo dentro do qual 95% dos quadros foram processados. A 60 FPS, cada quadro dispõe de 16,67 ms. As amostras não medem o monitor físico nem cobrem a fase inteira.

| Fase | P95 sem onda | Mediana com onda | P95 com onda | Acima de 16,67 ms sem onda | Acima de 16,67 ms com onda |
|---|---:|---:|---:|---:|---:|
| 1 | 11,40 | 10,08 | 12,86 | 0/591 | 0/319 |
| 2 | 13,17 | 12,14 | 13,96 | 4/580 | 0/330 |
| 3 | 12,76 | 11,92 | 13,83 | 1/548 | 0/363 |
| 4 | 10,81 | 10,02 | 12,77 | 0/591 | 1/320 |
| 5 | 10,02 | 9,08 | 11,48 | 0/542 | 0/368 |
| 6 | 13,78 | 11,63 | 14,77 | 1/559 | 2/350 |
| 7 | 14,76 | 13,36 | 15,42 | 2/568 | 3/343 |
| 8 | 11,67 | 10,30 | 12,48 | 0/585 | 0/326 |
