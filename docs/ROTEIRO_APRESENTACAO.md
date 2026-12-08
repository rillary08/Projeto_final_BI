# Roteiro de apresentação — Projeto Final de BI II

**Duração prevista:** 12 minutos (faixa aceitável: 10–15 minutos)  
**Tema:** Movimentações do Novo CAGED no Distrito Federal, competências de 2025  
**Participantes:** preencher os nomes e distribuir os blocos antes da apresentação.

| Tempo | Bloco | Fala |
|---|---|---|
| 0:00–1:00 | Abertura e problema de negócio | **[Integrante: __________________]** |
| 1:00–3:00 | Dados, ETL e arquitetura | **[Integrante: __________________]** |
| 3:00–5:00 | Modelo semântico e métricas | **[Integrante: __________________]** |
| 5:00–8:00 | Demonstração ao vivo do dashboard | **[Integrante: __________________]** |
| 8:00–10:30 | Três conclusões | **[Integrante: __________________]** |
| 10:30–12:00 | Recomendações, limitações e encerramento | **[Integrante: __________________]** |

## 0:00–1:00 — Abertura e problema de negócio

**[Integrante: __________________]**

“Nosso projeto acompanha admissões e desligamentos formais registrados no Novo CAGED no Distrito Federal durante 2025. A pergunta que orientou o dashboard foi: como o saldo se comportou ao longo do ano e quais diferenças por mês, setor e perfil etário merecem investigação da gestão? Vamos apresentar registros de movimentação, não pessoas únicas nem o estoque total de empregos.”

Apresentar o escopo: competências de janeiro a dezembro de 2025, UF 53 e 920.544 linhas no CSV analisado.

## 1:00–3:00 — Dados, ETL e arquitetura

**[Integrante: __________________]**

Explicar o fluxo em uma frase: arquivos `CAGEDMOV*.txt` → filtro do DF em `src/filtrar_caged_df.py` → CSV tratado em `data/` → Power Query e modelo semântico em `dashboard/` → páginas do relatório PBIP.

Detalhes para demonstrar:

- O ETL em Python lê por blocos, padroniza cabeçalhos e seleciona `uf = 53`.
- A consulta M tipa campos e cria a data mensal e as classes etárias; o modelo adiciona dimensões de calendário, faixa etária, setor, escolaridade e tipo de movimentação.
- `src/analisar_dados.py` refaz as contagens por blocos, para que os valores apresentados possam ser conferidos no CSV.
- A extração bruta não está no workspace. O CSV tratado existe localmente, mas `data/raw/` não contém os arquivos necessários para reconstruir essa etapa.

## 3:00–5:00 — Modelo semântico e métricas

**[Integrante: __________________]**

Apontar a tabela fato `fato_movimentacoes` e as dimensões. Definir as medidas sem abreviações ambíguas:

- Total de movimentações: contagem de linhas.
- Admissões: linhas com `saldomovimentacao = 1`.
- Desligamentos: linhas com `saldomovimentacao = -1`.
- Saldo: admissões menos desligamentos.
- Salário médio: média de `salario_valido`, que no modelo inclui somente valores positivos até R$ 50.000 na unidade mensal (código 5).

Fala-chave: “A regra salarial impede misturar, por exemplo, um valor por hora com um valor por mês.”

## 5:00–8:00 — Demonstração ao vivo do dashboard

**[Integrante: __________________]**

Abra `dashboard/projeto_final.pbip` antes da apresentação e deixe a página executiva ativa. Na demonstração:

1. Mostre a linha de KPIs: 920.544 movimentações, 486.302 admissões, 434.242 desligamentos, saldo +52.060 e salário mensal válido médio de R$ 2.343,83.
2. Use o filtro de competência para comparar outubro e dezembro de 2025. Leia separadamente o volume e o saldo.
3. Mostre as faixas etárias legíveis, incluindo “Não informado”, e a distribuição por unidade salarial.
4. Desça ao detalhamento por setor e explique que a seleção dos visuais permite investigar registros, sem revelar causalidade.

**Plano alternativo:** se o Power BI Desktop não abrir ou atualizar o modelo no computador da apresentação, use capturas de tela preparadas com os mesmos filtros e mantenha a execução ao vivo limitada às seleções que carregarem corretamente.

## 8:00–10:30 — Três conclusões baseadas na base

**[Integrante: __________________]**

1. **Saldo anual positivo:** 486.302 admissões menos 434.242 desligamentos resultam em +52.060 no ano.
2. **Variação mensal:** outubro concentra o maior saldo, +15.467 (53.430 admissões e 37.963 desligamentos), aproximadamente 29,71% do saldo anual. Dezembro é o único mês negativo, com −7.381 (31.064 admissões e 38.445 desligamentos).
3. **Diferenças entre perfis e setores:** a faixa de 30 a 39 anos reúne 249.790 movimentações (27,14%); “Outras atividades de serviços” tem saldo +18.962, enquanto Construção tem −3.967.

Reforçar que essas diferenças descrevem o ano analisado. O conjunto de 2025 não permite afirmar que o padrão de outubro ou dezembro se repetirá.

## 10:30–12:00 — Recomendações, limitações e encerramento

**[Integrante: __________________]**

Apresentar as ações:

1. Acompanhar mensalmente saldo e fluxos, com revisão antecipada do fechamento do ano e análise detalhada do pico de outubro.
2. Fazer diagnóstico com empregadores da Construção e examinar tipo de movimentação, ocupação e porte antes de propor uma intervenção; usar o saldo positivo em Serviços como comparação descritiva, não como prova de causa.

Fechar com as limitações centrais: apenas 2025, registros de movimentação sem identificador individual, quatro idades ausentes e ausência dos arquivos brutos neste workspace. “O dashboard organiza os sinais e indica onde aprofundar; uma série histórica maior e dados complementares são necessários para confirmar recorrência e orientar ações específicas.”

### Divisão de falas do grupo

| Integrante | Bloco(s) | Nome |
|---|---|---|
| 1 | Abertura / __________________ | ______________________________ |
| 2 | Arquitetura / __________________ | ______________________________ |
| 3 | Dashboard / __________________ | ______________________________ |
| 4 | Resultados e recomendações / __________________ | ______________________________ |

*Se o grupo tiver menos ou mais de quatro integrantes, ajuste as linhas e mantenha os blocos cobertos.*
