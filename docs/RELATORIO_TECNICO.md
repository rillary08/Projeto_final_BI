# Relatório técnico — Movimentações do Novo CAGED no Distrito Federal

**Projeto Final de BI II · Etapas 4 e 5**  
**Escopo analisado:** competências de janeiro a dezembro de 2025 · Distrito Federal  
**Fonte efetivamente analisada:** `data/caged_df_2025.csv`, versão local com 920.544 linhas

## 1. Introdução

O projeto transforma registros mensais de movimentação do Novo CAGED em uma visão executiva para acompanhar admissões, desligamentos e saldo de empregos formais no Distrito Federal. A questão de negócio é identificar como o saldo se distribuiu ao longo de 2025 e onde há diferenças relevantes por mês, setor e perfil etário, de modo a orientar análises e ações de gestão de pessoas.

O relatório não estima o estoque total de empregos nem acompanha pessoas individualmente. Cada linha da base representa uma movimentação administrativa. Portanto, “movimentações” é uma contagem de registros; admissões e desligamentos são definidos pelo sinal da variável `saldomovimentacao`. Os resultados descrevem o recorte do arquivo disponível e não devem ser tratados como evidência causal ou como tendência de longo prazo.

## 2. Metodologia e arquitetura

### 2.1 Organização e pipeline de ETL

O fluxo foi organizado nas pastas `data/`, `src/`, `dashboard/` e `docs/`. O script `src/filtrar_caged_df.py` recebe arquivos `CAGEDMOV*.txt` previamente extraídos em `data/raw/`. Ele percorre os arquivos em blocos de até 500 mil linhas, normaliza os nomes dos campos e filtra `uf = 53`, código do Distrito Federal. O resultado é um CSV delimitado por ponto e vírgula, mantendo os campos como texto para tipagem posterior no Power Query.

No modelo semântico, a consulta `caged_bruto` lê o CSV; a tabela `fato_movimentacoes` tipa os campos, cria `data_movimentacoes` a partir de `competenciamov`, classifica idade e deriva `salario_valido` e `descricao_unidade_salarial`. A classificação salarial do modelo considera `salario` somente quando a unidade é mensal (`unidadesalariocodigo = 5`) e o valor é maior que zero e menor ou igual a R$ 50.000. Essa regra evita calcular uma média única misturando valores por hora, dia, semana, tarefa ou outras unidades.

O script `src/analisar_dados.py` reproduz as estatísticas deste documento lendo o CSV em blocos de 200 mil linhas. `src/build_dashboard.py` atualiza os visuais PBIR e o tema. O relatório está em `dashboard/projeto_final.Report/`; o modelo semântico, em `dashboard/projeto_final.SemanticModel/`.

### 2.2 Modelo de dados e medidas

O modelo adota uma tabela fato de movimentações relacionada às dimensões `dCalendario`, `dim_faixa_etaria`, `dim_setor`, `dim_escolaridade` e `dim_tipo_movimentacao`. O calendário cobre 2025. A dimensão etária contém oito classes ordenadas: `< 18`, `18 a 24`, `25 a 29`, `30 a 39`, `40 a 49`, `50 a 59`, `60+` e `Não informado`. A seção econômica é traduzida em rótulos de setor; os códigos de movimentação também recebem descrições.

As medidas DAX utilizadas têm as seguintes definições operacionais:

| Medida | Definição no modelo |
|---|---|
| Total de Movimentações | `COUNTROWS(fato_movimentacoes)` |
| Total de Admissões | Contagem de linhas com `saldomovimentacao = 1` |
| Total de Desligamentos | Contagem de linhas com `saldomovimentacao = -1` |
| Saldo de Empregos | Admissões menos desligamentos |
| Salário Médio | Média de `salario_valido` não nulo |

Os papéis `Apenas_Admissoes` e `Apenas_Desligamentos` aplicam filtros de linha pelo sinal do saldo quando atribuídos no Power BI. A análise numérica deste relatório é do conjunto completo, sem esses papéis aplicados.

### 2.3 Critérios de leitura

As competências são códigos `AAAAMM`; os valores apresentados foram agregados por mês. O perfil etário e setorial conta registros de movimentação, não trabalhadores únicos. A média salarial é nominal, mensal e restrita aos registros que atendem à regra acima. Valores de unidades salariais diferentes não são diretamente comparáveis.

\newpage

## 3. Resultados e storytelling — Etapa 4

### Visão executiva

| Indicador | Resultado observado em 2025 |
|---|---:|
| Movimentações registradas | 920.544 |
| Admissões (saldo = 1) | 486.302 |
| Desligamentos (saldo = -1) | 434.242 |
| Saldo líquido | **+52.060** |
| Salário médio mensal válido | **R$ 2.343,83** |
| Registros incluídos na média salarial | 863.627 (93,82% das linhas) |

**Conclusão 1 — O saldo anual foi positivo.** As 486.302 admissões superaram os 434.242 desligamentos em 52.060 registros no recorte anual. Esse saldo corresponde à diferença entre os dois fluxos observados; não é uma contagem de pessoas empregadas nem uma estimativa do estoque de vínculos.

**Conclusão 2 — O resultado mensal foi concentrado e terminou com retração.** Outubro teve o maior volume (91.393 movimentações) e o maior saldo mensal: 53.430 admissões menos 37.963 desligamentos, totalizando **+15.467**. Esse valor equivale a 29,71% do saldo anual. Dezembro foi o único mês com saldo negativo: 31.064 admissões e 38.445 desligamentos, ou **−7.381**. Um único ano não basta para atribuir o padrão a sazonalidade; a diferença deve ser monitorada em outras competências anuais antes de se inferir recorrência.

**Conclusão 3 — O agregado positivo esconde diferenças por perfil e setor.** A faixa de 30 a 39 anos concentrou 249.790 registros (27,14%), seguida por 18 a 24 anos, com 242.201 (26,31%); juntas, representam 53,45% das movimentações. Entre os setores, “Outras atividades de serviços” (seção S) teve o maior saldo positivo, **+18.962**, enquanto Construção (seção F) registrou **−3.967**. Assim, tanto o volume etário quanto o saldo setorial variam dentro do total positivo do DF.

### Leituras complementares do dashboard

O comércio e reparação de veículos (seção G) liderou em volume, com 228.187 movimentações, mas seu saldo foi +3.165. Já a Construção registrou 99.879 movimentações e saldo −3.967, mostrando por que o volume sozinho não informa a direção do resultado. Houve quatro idades ausentes, classificadas como “Não informado”; as demais colunas usadas no resumo não apresentaram nulos no CSV analisado.

O código mensal de unidade salarial (código 5, “Mês”) aparece em 865.657 registros. Após a regra de validade salarial, 863.627 observações entram na média, equivalente a 93,82% da base. A média calculada é R$ 2.343,83. Essa métrica representa apenas salários mensais dentro dos limites definidos no modelo, e não a remuneração de todas as movimentações.

## 4. Recomendações de negócio — Etapa 4

1. **Implantar acompanhamento mensal com alerta de saldo negativo e revisão de fim de ano.** O dashboard deve destacar saldo e fluxos lado a lado. A equipe pode iniciar a revisão de dezembro antes do fechamento, comparando as admissões e os desligamentos observados com novas competências assim que forem disponibilizadas. Outubro também merece decomposição por setor e tipo de movimentação para entender de onde veio o saldo de +15.467. Os dados atuais identificam o pico; não demonstram sua causa.
2. **Conduzir diagnóstico focalizado em Construção e replicar a análise de setores.** Com saldo de −3.967, a seção F é um ponto de investigação concreto. Recomenda-se conversar com empregadores e cruzar novas extrações mensais com tipo de movimentação, porte e ocupações para localizar os componentes do saldo negativo. Em paralelo, analisar o que explica o saldo de +18.962 em Serviços (S), sem presumir que o resultado seja causado por uma prática específica. A ação é validar hipóteses com dados complementares antes de financiar um programa de retenção ou recrutamento.

\newpage

## 5. Limitações e trabalhos futuros — Etapas 4 e 5

- **Janela temporal curta:** o arquivo cobre somente janeiro a dezembro de 2025. É possível descrever os meses desse ano, mas não separar sazonalidade, tendência e eventos excepcionais. Próximo passo: incorporar competências de anos anteriores e posteriores e comparar meses equivalentes.
- **Ausência de identificador individual e de estoque:** a análise é de registros de movimentação. Não permite deduplicar trabalhadores, calcular rotatividade individual, acompanhar permanência ou converter o saldo em número de pessoas distintas.
- **Escopo geográfico restrito:** o script seleciona UF 53, e o Power Query remove região, UF e município da fato. O modelo atual serve ao DF; não sustenta comparação entre municípios ou generalização ao país.
- **Dados brutos não presentes no workspace:** `data/raw/` está vazio. O CSV tratado local existe, mas os arquivos originais `CAGEDMOV*.txt` necessários para reconstruir a extração não estão disponíveis neste ambiente. Além disso, o CSV local é ignorado pelo Git por tamanho, de modo que outro integrante precisará receber o insumo por canal apropriado.
- **Caminho de origem dependente do ambiente:** a consulta M aponta para `C:\Users\rilla\projeto_CAGED\data\caged_df_2025.csv`. A abertura em outro computador exige editar esse caminho ou parametrizar a origem.
- **Salário não representa todas as modalidades:** a média restringe-se à unidade mensal e a valores entre R$ 0 e R$ 50.000. Os registros por hora, dia, semana, quinzena, tarefa ou modalidade variável ficam fora da média; não se deve comparar suas quantias brutas sem normalização.
- **Poucos nulos não eliminam questões de qualidade:** quatro registros não têm idade. O modelo os preserva em “Não informado”; trabalhos futuros devem acompanhar essa taxa ao atualizar a base. Também é recomendável validar regras de preenchimento e códigos desconhecidos a cada carga.

Como próximos passos, recomenda-se parametrizar o caminho do CSV, documentar o dicionário de campos e as versões recebidas, conservar as extrações brutas quando autorizadas, acrescentar validações automáticas para competências, nulos, códigos e totais e criar comparação anual. Para aprofundar as decisões de negócio, seria útil obter variáveis de porte, ocupação e geografia em nível compatível com a finalidade e a governança dos dados.

## 6. Conclusão

O pipeline e o modelo permitem ler de forma integrada 920.544 registros do CAGED no Distrito Federal em 2025. O ano apresenta saldo de +52.060, mas a trajetória mensal culmina em −7.381 em dezembro; os setores e faixas etárias também mostram diferenças materiais. Esses números orientam onde investigar — sobretudo a variação de outubro/dezembro e o saldo negativo da Construção — sem afirmar causas que o dataset não contém.

Para uso executivo, o dashboard deve ser apresentado como ferramenta de acompanhamento e priorização de análises. A expansão da série histórica, a disponibilidade da extração bruta e a parametrização da origem são necessárias para tornar a comparação temporal mais robusta e a reprodução do ETL mais independente do computador atual.
