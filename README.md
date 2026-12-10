# Teste A/B do Crédito Garantido: marcado ou desmarcado por padrão?

Caso real em que trabalhei como analista de dados numa empresa de venda de passagens aéreas: um teste A/B no checkout para decidir se um produto adicional deveria vir **marcado por padrão**. Escolhi as métricas, construí a base em SQL e o dashboard no Power BI que mediu o resultado. **A empresa decidiu manter o produto desmarcado.**

> **Sobre os dados e os gráficos**
>
> - **Os valores absolutos são fictícios.** Os números reais da empresa são sigilosos. Por isso, sessões, pedidos e receitas em reais foram substituídos por valores inventados.
> - **As taxas e variações são reais.** Conversão, adoção do produto, ticket médio, receita por sessão, cancelamento e todas as variações entre os grupos são iguais às do teste real. A base fictícia mantém essas taxas por dia e por dispositivo.
> - **Os gráficos não são prints do dashboard da empresa.** Eles foram recriados em Python só para este portfólio.

## O que é o Crédito Garantido

O **Crédito Garantido** é um produto adicional vendido junto com a passagem. Com ele, o passageiro pode cancelar a viagem até 24, 48 ou 72 horas antes do voo, conforme a opção escolhida, e recebe o valor da passagem como crédito para uma próxima compra.

### Por que a receita do produto é variável

A receita do Crédito Garantido nesta análise é **calculada de forma conceitual**. Ela é, basicamente, o valor vendido do produto, porque esse valor é exatamente a receita que a empresa terá **se o cliente não cancelar a viagem**. Ou seja, não necessariamente tudo isso vai se tornar receita. (Os créditos que os clientes já tinham usado até o fim do período foram descontados.)

O valor só se confirma depois da data do voo. Se o cliente usar o produto e cancelar a viagem, a empresa devolve o valor da passagem em crédito e ainda arca com o cancelamento do bilhete na companhia aérea e com os estornos. Nesse caso, a receita do produto deixa de existir, e a venda pode virar prejuízo.

Por isso, vender mais Crédito Garantido aumenta a receita no papel, mas também aumenta a exposição a cancelamentos futuros.

## A mudança testada

| | Como funciona |
|---|---|
| **Controle** | Como sempre foi: o produto aparece **desmarcado** e o cliente decide se quer adicionar. |
| **Variante** | Ao adicionar a passagem ao carrinho, o produto já vem **marcado** e com o valor incluído. O cliente pode desmarcar. |

> **Hipótese:** com o produto marcado por padrão, mais clientes levariam o Crédito Garantido, e a receita aumentaria.
>
> **Principal risco:** o cliente ver um valor maior, achar que a passagem ficou mais cara sem perceber o adicional incluído e desistir da compra.

## Resultado em um quadro

![Funil Controle x Variante](imagens/01_funil_controle_variante.png)

## Impacto para a empresa

| | Controle (desmarcado) | Variante (marcado) | Variação |
|---|---:|---:|---:|
| **Adoção do Crédito Garantido** | 6,73% | 15,43% | **2,3 vezes** |
| **Conversão** | 12,27% | 11,53% | **−6,0%** |
| **Receita da passagem por sessão** | R$ 14,10 | R$ 13,47 | **−4,5%** |
| **Receita do Crédito Garantido por sessão** | R$ 0,68 | R$ 1,53 | **+123%** |
| **Receita total por sessão** | R$ 14,78 | R$ 14,99 | **+1,4% (sem diferença estatística)** |
| Cancelamento de pedidos com o produto | 4,72% | 5,69% | +0,97 p.p. |

- **O teste evitou uma decisão ruim.** Olhando só o produto, a variante pareceria um sucesso: a adoção ficou 2,3 vezes maior e a receita do Crédito Garantido mais que dobrou. As métricas de proteção mostraram o outro lado: a conversão caiu 6,0%, e a empresa passou a vender menos passagens.
- **O ganho com o produto só substituiu a perda na passagem.** Somando passagem e Crédito Garantido, a diferença de receita por sessão entre os grupos foi pequena e sem significância estatística. A variante não trazia um ganho de receita claro; na prática, trocava uma fonte por outra, com menos clientes comprando.
- **O risco poderia virar prejuízo mais à frente.** Como a receita do produto é variável, mais vendas de Crédito Garantido significam mais exposição a cancelamentos. No teste, o cancelamento dos pedidos com o produto subiu de 4,72% para 5,69%, e o valor de créditos usados pelos clientes cresceu 31%. Se os cancelamentos continuassem subindo, a receita do Crédito Garantido diminuiria, e a variante passaria a perder também no total.
- **Decisão: manter o produto desmarcado.** A empresa preservou a conversão e evitou um risco futuro sem abrir mão de receita.

*Todos os números desta seção são taxas e variações reais. Nenhum valor absoluto da empresa é exposto.*

## Meu papel

1. **Escolhi as métricas** para medir o teste: além da adoção do produto, as métricas de proteção que mediriam o risco, como conversão, receita por sessão e cancelamento.
2. **Construí a base em SQL (Athena/Trino)** com sessões, pedidos, receitas e créditos de cada grupo.
3. **Construí o dashboard no Power BI**, com medidas DAX para cada indicador por grupo e as quebras por canal, dispositivo, antecedência e semana.

## Como a análise foi feita na empresa

| Etapa | Ferramenta | O que foi feito |
|---|---|---|
| Base de dados | **SQL (Athena/Trino)** | Uma linha por sessão do teste, com o grupo sorteado, se virou pedido, se o pedido levou o produto, os valores de passagem e do Crédito Garantido, o status do pedido e os créditos gerados e usados. |
| Modelagem | **Power Query e DAX** | Medidas de conversão, adoção, ticket médio, RPU, receita, cancelamento e créditos, com versões de Controle e Variante. |
| Acompanhamento | **Power BI** | Dashboard com a comparação entre os grupos, a evolução diária e as quebras por canal, dispositivo, antecedência da compra e tipo de viagem. |

**O Python deste repositório não fez parte da análise original.** Ele foi usado só para recriar o resultado fora da empresa: ler a base fictícia, rodar os testes e redesenhar os gráficos. Os arquivos de [SQL](sql/resultado_por_grupo.sql) e [DAX](powerbi/medidas.dax) seguem o mesmo raciocínio usado na empresa, adaptados à base fictícia.

## Métricas

| Tipo | Métrica | Fórmula | Por que |
|---|---|---|---|
| **Decisão** | Receita total por sessão | (Receita da passagem + receita do Crédito Garantido) ÷ sessões | Junta tudo: quantos compram, quanto gastam e quanto o produto rende. É a métrica que responde se a mudança vale a pena. |
| Produto | Adoção do Crédito Garantido | Pedidos com o produto ÷ pedidos | Mede o efeito direto da mudança. |
| **Proteção** | Conversão | Pedidos ÷ sessões | Mede o principal risco: clientes desistindo da compra. |
| Proteção | Ticket médio e RPU | GMV ÷ pedidos; GMV ÷ sessões | Mostram se o valor de cada compra mudou e quanto cada sessão gera de vendas. |
| Proteção | Cancelamento e créditos usados | Pedidos com o produto cancelados ÷ pedidos com o produto; créditos usados | Mostram o custo do produto: cada cancelamento vira crédito para o cliente usar depois. |

**Por que olhar por sessão, e não por pedido:** no teste A/B, o sorteio acontece por sessão. Comparar por pedido esconderia justamente as vendas perdidas, porque quem desistiu da compra nem chega a virar pedido.

**Receita da passagem e do Crédito Garantido separadas:** na base, a receita da passagem não inclui o produto. Por isso a receita total soma as duas partes. A parte do Crédito Garantido é a receita conceitual explicada no início: o valor vendido do produto, que só se confirma se o cliente não cancelar.

## Desenho do teste

| Item | Como foi |
|---|---|
| Período | 11/06 a 11/08/2026, 62 dias (cerca de 9 semanas). |
| Divisão | Sorteio por sessão, 50,00% em cada grupo. A divisão equilibrada confirma que o sorteio funcionou. |
| Abrangência | App (Android e iOS) e Site. |
| Quebras analisadas | Canal, dispositivo, antecedência da compra, tipo de viagem e semana. |

## Resultados

| Indicador | Controle | Variante | Variação |
|---|---:|---:|---:|
| Sessões *(valor fictício)* | 274.414 | 274.404 | 0,00% |
| Pedidos *(valor fictício)* | 33.658 | 31.636 | −6,01% |
| Receita da passagem *(valor fictício)* | R$ 3.869.262,03 | R$ 3.695.351,57 | −4,49% |
| Receita do Crédito Garantido *(valor fictício)* | R$ 187.458,86 | R$ 418.860,43 | +123,44% |
| Receita total *(valor fictício)* | R$ 4.056.720,89 | R$ 4.114.212,00 | +1,42% |
| Conversão | 12,27% | 11,53% | −0,74 p.p. (−6,0%) |
| Adoção do Crédito Garantido | 6,73% | 15,43% | +8,70 p.p. |
| Ticket médio | R$ 1.022,24 | R$ 1.029,90 | +0,75% |
| RPU (GMV por sessão) | R$ 125,38 | R$ 118,74 | −5,30% |
| Receita da passagem por sessão | R$ 14,10 | R$ 13,47 | −4,49% |
| Receita do Crédito Garantido por sessão | R$ 0,68 | R$ 1,53 | +123,45% |
| **Receita total por sessão** | **R$ 14,78** | **R$ 14,99** | **+1,42%** |
| Cancelamento dos pedidos com o produto | 4,72% | 5,69% | +0,97 p.p. |
| Créditos usados pelos clientes | | | +31,32% |

*Nas linhas marcadas, o valor é fictício e a variação é real. As demais linhas são reais.*

### Semana a semana

![Conversão e adoção por semana](imagens/02_conversao_adocao_semanal.png)

A diferença não foi de um período isolado. A variante teve conversão menor e adoção maior em todas as semanas do teste.

### Para onde foi a receita

![Receita por sessão](imagens/03_receita_por_sessao.png)

A variante ganha no Crédito Garantido um pouco mais do que perde na passagem, mas a diferença no total é pequena e não é estatisticamente significativa.

### Por dispositivo

![Por dispositivo](imagens/04_dispositivos.png)

O padrão se repete no App Android, no App iOS e no Site: a conversão cai, e a receita total por sessão fica perto do controle.

### A diferença é real?

Os testes estatísticos estão em [`resultados/testes.txt`](resultados/testes.txt):

- **Conversão:** teste de duas proporções, p-valor < 0,001. A queda não é acaso.
- **Adoção do Crédito Garantido:** teste de duas proporções, p-valor < 0,001.
- **Receita da passagem por sessão:** comparação dia a dia, queda de cerca de 4%, com intervalo de confiança inteiro abaixo de zero.
- **Receita total por sessão:** comparação dia a dia, intervalo de confiança de 95% entre cerca de −1% e +4%. Como o intervalo inclui o zero, **não há diferença estatística** entre os grupos.

No repositório, os testes rodam sobre a base fictícia e chegam às mesmas conclusões do teste real.

## Decisão

Manter o Crédito Garantido **desmarcado**. A variante aumentava a venda do produto, mas não trazia um ganho claro de receita para a empresa: o ganho no produto praticamente só compensava a perda de passagens vendidas. Ao mesmo tempo, ela trazia menos clientes comprando, mais cancelamentos e mais créditos a serem usados, um risco de prejuízo futuro. Sem ganho de receita, não valia correr esse risco.

## O que aprendi

- **Métrica de produto sozinha engana.** A adoção 2,3 vezes maior parecia um ótimo resultado. Foram as métricas de proteção, definidas antes do teste, que mostraram o custo da mudança.
- **Medir por sessão, e não por pedido.** Só assim aparecem as vendas que deixaram de acontecer.
- **Separar as fontes de receita.** Somar passagem e produto mostrou que a variante quase não criava receita nova, só trocava uma pela outra.
- **Olhar além do resultado imediato.** Cancelamentos e créditos usados mostram um custo que aparece só depois da venda.

## Como reproduzir (Windows / PowerShell)

Pré-requisito: [Python 3.10+](https://www.python.org/downloads/) instalado (marque "Add Python to PATH" no instalador).

```powershell
# 1. Baixe o projeto e entre na pasta
git clone https://github.com/thiago-bertolino/teste-ab-credito-garantido.git
cd teste-ab-credito-garantido

# 2. Crie e ative um ambiente virtual
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 3. Instale as bibliotecas
pip install -r requirements.txt

# 4. Rode a análise
python src\analise.py
```

Se o passo 2 der erro de permissão, rode uma vez `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` e tente de novo.

Os gráficos são salvos em `imagens/` e as tabelas em `resultados/`.

**SQL:** o resultado por grupo em SQL está em [`sql/resultado_por_grupo.sql`](sql/resultado_por_grupo.sql). Ele roda no Trino/Athena e no DuckDB lendo o CSV direto.

**Power BI:** para montar um dashboard próprio, importe `data/sessoes_ficticias.csv` no Power BI Desktop e use as medidas de [`powerbi/medidas.dax`](powerbi/medidas.dax).

## Estrutura

```
teste-ab-credito-garantido/
├── data/
│   └── sessoes_ficticias.csv    # base fictícia: uma linha por dia, grupo e dispositivo
├── fontes/                      # fontes Inter e Carlito (licença OFL), usadas nos gráficos
├── imagens/                     # gráficos recriados
├── powerbi/
│   └── medidas.dax              # medidas DAX no padrão do dashboard original
├── resultados/
│   ├── resumo_teste.csv
│   └── testes.txt
├── sql/
│   └── resultado_por_grupo.sql  # resultado por grupo em SQL (Trino/Athena/DuckDB)
├── src/
│   └── analise.py               # calcula os indicadores, os testes e os gráficos
└── requirements.txt
```

## Ferramentas

**Análise original:** SQL (Athena/Trino), Power Query, DAX e Power BI.
**Recriação para o portfólio:** Python (pandas, numpy, matplotlib).

## Autor

Thiago Bertolino, analista de dados · [github.com/thiago-bertolino](https://github.com/thiago-bertolino)
