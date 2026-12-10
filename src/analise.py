"""
Teste A/B do Crédito Garantido: produto marcado x desmarcado no checkout.

Lê data/sessoes_ficticias.csv, calcula os indicadores de cada grupo, roda os
testes estatísticos e salva os gráficos em imagens/ e as tabelas em resultados/.

Na empresa, a análise foi feita em SQL (Athena/Trino), DAX e Power BI.
Este script existe só para RECRIAR o resultado fora da empresa: os valores
absolutos são fictícios (sigilo), e as taxas são as do teste real.
Os gráficos não são capturas do dashboard original.

Como rodar (PowerShell, na pasta do projeto):
    python src\\analise.py
"""

import logging
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # gera imagens sem abrir janela
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyBboxPatch
from matplotlib.ticker import FuncFormatter
import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
PASTA_IMG = RAIZ / "imagens"
PASTA_RES = RAIZ / "resultados"
PASTA_IMG.mkdir(exist_ok=True)
PASTA_RES.mkdir(exist_ok=True)

# ---------------------------------------------------------------------------
# Estilo
# ---------------------------------------------------------------------------
COR_CONTROLE = "#4F74B8"   # azul: produto desmarcado (como é hoje)
COR_VARIANTE = "#D9480F"   # laranja: produto marcado por padrão
COR_CG = "#E8A33D"         # parte da receita que vem do Crédito Garantido
TINTA = "#262626"
CINZA = "#7F7F7F"
GRADE = "#D9D9D9"
TINTA_SUAVE = "#5F6670"
LINHA = "#E4E1DC"
FUNDO_FAIXA = "#F5F3F0"
ALTA = ("#E7F3EA", "#1E6B34")
QUEDA = ("#FBEAEA", "#A3261B")

logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)
for arquivo in list((RAIZ / "fontes").glob("*.ttf")) + list((RAIZ / "fontes").glob("*.otf")):
    font_manager.fontManager.addfont(str(arquivo))

plt.rcParams.update({
    "font.family": ["Carlito", "Calibri", "DejaVu Sans"],
    "font.size": 11,
    "text.color": TINTA,
    "axes.labelcolor": TINTA,
    "xtick.color": TINTA,
    "ytick.color": TINTA,
    "axes.edgecolor": "#A6A6A6",
    "figure.facecolor": "white",
    "savefig.facecolor": "white",
    "savefig.dpi": 150,
    "text.parse_math": False,
})

AVISO = ("Valores absolutos fictícios por sigilo da empresa; taxas e variações são as do teste real. "
         "Gráfico recriado em Python, não é print do dashboard original.")


# ---------------------------------------------------------------------------
# Formatação no padrão brasileiro
# ---------------------------------------------------------------------------
def br(valor, casas=2):
    texto = f"{valor:,.{casas}f}"
    return texto.replace(",", "X").replace(".", ",").replace("X", ".")


def reais(valor, casas=2):
    return f"R$ {br(valor, casas)}"


def pct(valor, casas=2):
    return f"{br(valor * 100, casas)}%"


# ---------------------------------------------------------------------------
# Indicadores (mesma lógica das medidas DAX em powerbi/medidas.dax)
# ---------------------------------------------------------------------------
def indicadores(df):
    s = df.sum(numeric_only=True)
    div = lambda a, b: a / b if b else 0.0
    receita_total = s["receita_passagem"] + s["receita_cg"]
    return {
        "Sessões": s["sessoes"],
        "Pedidos": s["pedidos"],
        "Pedidos com CG": s["pedidos_com_cg"],
        "GMV": s["gmv"],
        "Receita da passagem": s["receita_passagem"],
        "Receita do CG": s["receita_cg"],
        "Receita total": receita_total,
        "Conversão": div(s["pedidos"], s["sessoes"]),
        "Adoção do CG": div(s["pedidos_com_cg"], s["pedidos"]),
        "Ticket médio": div(s["gmv"], s["pedidos"]),
        "Receita da passagem por sessão": div(s["receita_passagem"], s["sessoes"]),
        "Receita do CG por sessão": div(s["receita_cg"], s["sessoes"]),
        "Receita total por sessão": div(receita_total, s["sessoes"]),
        "% da receita que vem do CG": div(s["receita_cg"], receita_total),
        "Cancelamento geral": div(s["pedidos_cancelados"], s["pedidos"]),
        "Cancelamento do CG": div(s["pedidos_cg_cancelados"], s["pedidos_com_cg"]),
        "Créditos gerados": s["creditos_gerados"],
        "Créditos utilizados": s["creditos_utilizados"],
    }


PERCENTUAIS = {"Conversão", "Adoção do CG", "% da receita que vem do CG", "Cancelamento geral",
               "Cancelamento do CG"}
CONTAGENS = {"Sessões", "Pedidos", "Pedidos com CG"}


def formatar(nome, valor):
    if nome in CONTAGENS:
        return br(valor, 0)
    if nome in PERCENTUAIS:
        return pct(valor)
    return reais(valor)


def variacao(nome, a, b):
    """Variação da Variante (b) em relação ao Controle (a)."""
    if nome in PERCENTUAIS:
        valor = (b - a) * 100
        return f"{'+' if valor >= 0 else '−'}{br(abs(valor), 2)} p.p.", valor >= 0
    valor = (b - a) / a
    if abs(valor) < 0.00005:
        return "0,00%", True
    return f"{'+' if valor >= 0 else '−'}{pct(abs(valor))}", valor >= 0


# ---------------------------------------------------------------------------
# 1. Carregar
# ---------------------------------------------------------------------------
df = pd.read_csv(RAIZ / "data" / "sessoes_ficticias.csv", parse_dates=["data"])
ctrl = indicadores(df[df["grupo"] == "Controle"])
vari = indicadores(df[df["grupo"] == "Variante"])

print(f"Período: {df['data'].min():%d/%m/%Y} a {df['data'].max():%d/%m/%Y}")
print(f"Divisão das sessões: {pct(vari['Sessões'] / (vari['Sessões'] + ctrl['Sessões']))} na Variante")

# ---------------------------------------------------------------------------
# 2. Tabela resumo
# ---------------------------------------------------------------------------
linhas = []
for nome in ctrl:
    texto, _ = variacao(nome, ctrl[nome], vari[nome])
    linhas.append({"Indicador": nome, "Controle (desmarcado)": formatar(nome, ctrl[nome]),
                   "Variante (marcado)": formatar(nome, vari[nome]), "Variação": texto})
resumo = pd.DataFrame(linhas)
resumo.to_csv(PASTA_RES / "resumo_teste.csv", index=False, encoding="utf-8-sig")
print("\n" + resumo.to_string(index=False))

# ---------------------------------------------------------------------------
# 3. Testes estatísticos
# ---------------------------------------------------------------------------
def teste_proporcoes(x1, n1, x2, n2):
    p = (x1 + x2) / (n1 + n2)
    z = (x2 / n2 - x1 / n1) / math.sqrt(p * (1 - p) * (1 / n1 + 1 / n2))
    return z, math.erfc(abs(z) / math.sqrt(2))


z_conv, p_conv = teste_proporcoes(ctrl["Pedidos"], ctrl["Sessões"], vari["Pedidos"], vari["Sessões"])
z_adoc, p_adoc = teste_proporcoes(ctrl["Pedidos com CG"], ctrl["Pedidos"],
                                  vari["Pedidos com CG"], vari["Pedidos"])

# Receita por sessão: comparação dia a dia (cada dia tem os dois grupos rodando juntos)
diario = df.groupby(["data", "grupo"]).sum(numeric_only=True).unstack("grupo")
diario = diario[(diario[("sessoes", "Controle")] > 500) & (diario[("sessoes", "Variante")] > 500)]


def diferenca_diaria(coluna):
    if coluna == "receita_total":
        rc = (diario[("receita_passagem", "Controle")] + diario[("receita_cg", "Controle")])
        rv = (diario[("receita_passagem", "Variante")] + diario[("receita_cg", "Variante")])
    else:
        rc, rv = diario[(coluna, "Controle")], diario[(coluna, "Variante")]
    dif = rv / diario[("sessoes", "Variante")] - rc / diario[("sessoes", "Controle")]
    base = (rc / diario[("sessoes", "Controle")]).mean()
    media, erro = dif.mean(), dif.std(ddof=1) / math.sqrt(len(dif))
    return media / base, (media - 1.96 * erro) / base, (media + 1.96 * erro) / base, len(dif)


rp = diferenca_diaria("receita_passagem")
rt = diferenca_diaria("receita_total")
testes = (
    "Testes calculados sobre a base fictícia (as conclusões são as mesmas do teste real).\n"
    f"Conversão: z = {br(z_conv, 1)} | p-valor {'< 0,001' if p_conv < 0.001 else '= ' + br(p_conv, 3)}\n"
    f"Adoção do CG: z = {br(z_adoc, 1)} | p-valor {'< 0,001' if p_adoc < 0.001 else '= ' + br(p_adoc, 3)}\n"
    f"Receita da passagem por sessão (diferença diária, {rp[3]} dias): {pct(rp[0], 1)} "
    f"| IC 95% [{pct(rp[1], 1)} ; {pct(rp[2], 1)}]\n"
    f"Receita total por sessão (diferença diária, {rt[3]} dias): {pct(rt[0], 1)} "
    f"| IC 95% [{pct(rt[1], 1)} ; {pct(rt[2], 1)}]\n"
)
(PASTA_RES / "testes.txt").write_text(testes, encoding="utf-8")
print("\n" + testes)


# ---------------------------------------------------------------------------
# 4. Visual 1: funil em cartões, Controle x Variante
# ---------------------------------------------------------------------------
def retangulo(ax, x, y, w, h, cor, raio=1.0, borda=None, lw=0, z=2):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={raio}",
                                facecolor=cor, edgecolor=borda or cor, linewidth=lw, zorder=z))


def selo(ax, x, y, texto, positivo, tamanho=9.5, neutro=False):
    fundo, cor = ("#EDEDED", "#4A4A4A") if neutro else (ALTA if positivo else QUEDA)
    ax.text(x, y, texto, ha="center", va="center", fontsize=tamanho, color=cor,
            fontweight="semibold", zorder=4,
            bbox=dict(boxstyle="round,pad=0.35,rounding_size=0.8", fc=fundo, ec="none"))


def desenhar_funil():
    fig = plt.figure(figsize=(10, 8.4))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    fig.text(0.045, 0.955, "Crédito Garantido marcado por padrão: o que mudou",
             fontsize=16, fontweight="semibold", va="top")
    fig.text(0.045, 0.905, "Teste A/B  ·  11/06 a 11/08/2026  ·  sessões divididas 50/50  ·  "
             "valores absolutos fictícios, taxas e variações reais",
             fontsize=10, color=TINTA_SUAVE, va="top")

    etapas = ["Sessões", "Pedidos", "Receita da passagem", "Receita do CG", "Receita total",
              "Receita total por sessão"]
    nomes = ["Sessões", "Pedidos", "Receita da passagem", "Receita do Crédito Garantido",
             "Receita total (passagem + CG)", "Receita total por sessão"]
    taxas = ["Conversão", "Ticket médio", "Adoção do CG", "Cancelamento do CG",
             "Receita da passagem por sessão"]
    nomes_taxas = ["conversão", "ticket médio", "adoção do Crédito Garantido",
                   "cancelamento dos pedidos com CG", "receita da passagem por sessão"]
    larguras = [90, 84, 78, 72, 66, 66]
    altura, espaco = 8.2, 4.6
    y = 73.5

    ax.text(5 + 1.2, y + altura + 1.6, "CONTROLE  ·  DESMARCADO", fontsize=8.5,
            color=COR_CONTROLE, fontweight="semibold")
    ax.text(95 - 1.2, y + altura + 1.6, "VARIANTE  ·  MARCADO", fontsize=8.5,
            color=COR_VARIANTE, fontweight="semibold", ha="right")

    for i, (chave, nome) in enumerate(zip(etapas, nomes)):
        w = larguras[i]
        x = 50 - w / 2
        ultimo = i == len(etapas) - 1
        retangulo(ax, x, y, w, altura, "#FFF4EE" if ultimo else FUNDO_FAIXA, raio=1.2,
                  borda=COR_VARIANTE if ultimo else None, lw=1.1 if ultimo else 0)
        retangulo(ax, x + 1.6, y + 2.0, 0.55, altura - 4.0, COR_CONTROLE, raio=0.25, z=3)
        retangulo(ax, x + w - 2.15, y + 2.0, 0.55, altura - 4.0, COR_VARIANTE, raio=0.25, z=3)
        ax.text(x + 3.2, y + altura / 2, formatar(chave, ctrl[chave]), fontsize=15,
                fontweight="semibold", va="center", zorder=3)
        ax.text(x + w - 3.2, y + altura / 2, formatar(chave, vari[chave]), fontsize=15,
                fontweight="semibold", va="center", ha="right", zorder=3)
        ax.text(50, y + altura - 2.1, nome, fontsize=9, color=TINTA_SUAVE, ha="center",
                va="center", zorder=3)
        texto, positivo = variacao(chave, ctrl[chave], vari[chave])
        if ultimo:  # a diferença da métrica de decisão não é estatisticamente significativa
            selo(ax, 50, y + 2.6, f"{texto}  ·  sem diferença estatística", positivo, neutro=True)
        else:
            selo(ax, 50, y + 2.6, texto, positivo)

        if i < len(taxas):
            yc = y - espaco / 2
            ax.plot([50, 50], [y - 0.5, y - espaco + 0.5], color=LINHA, lw=1, zorder=1)
            t = taxas[i]
            ax.text(48.5, yc, nomes_taxas[i], fontsize=8.5, color=TINTA_SUAVE, ha="right",
                    va="center", bbox=dict(fc="white", ec="none", pad=1.5), zorder=3)
            ax.text(51.5, yc, f"{formatar(t, ctrl[t])}   →   {formatar(t, vari[t])}",
                    fontsize=8.5, color=TINTA, ha="left", va="center", fontweight="medium",
                    bbox=dict(fc="white", ec="none", pad=1.5), zorder=3)
        y -= altura + espaco

    fig.text(0.045, 0.025, AVISO, fontsize=7.5, color=TINTA_SUAVE, va="bottom")
    fig.savefig(PASTA_IMG / "01_funil_controle_variante.png")
    plt.close(fig)


with plt.rc_context({"font.family": ["Inter", "DejaVu Sans"], "font.size": 10}):
    desenhar_funil()


# ---------------------------------------------------------------------------
# Peças comuns dos gráficos
# ---------------------------------------------------------------------------
def cabecalho(fig, titulo, subtitulo):
    altura = fig.get_size_inches()[1]
    fig.text(0.04, 1 - 0.25 / altura, titulo, fontsize=15, fontweight="bold", va="top")
    fig.text(0.04, 1 - 0.58 / altura, subtitulo, fontsize=10, color=CINZA, va="top")


def nota_rodape(fig, texto=AVISO):
    fig.text(0.04, 0.15 / fig.get_size_inches()[1], texto, fontsize=8.5, color=CINZA,
             style="italic", va="bottom")


def eixos_limpos(ax):
    for lado in ["top", "right"]:
        ax.spines[lado].set_visible(False)
    ax.grid(axis="y", color=GRADE, lw=0.6)
    ax.set_axisbelow(True)
    ax.tick_params(labelsize=9.5)


# ---------------------------------------------------------------------------
# 5. Visual 2: conversão e adoção por semana
# ---------------------------------------------------------------------------
df["semana"] = df["data"] - pd.to_timedelta(df["data"].dt.dayofweek, unit="D")
semanal = df.groupby(["semana", "grupo"]).sum(numeric_only=True).unstack("grupo")
# a primeira e a última semana são parciais (o período começa numa quinta e termina numa terça)

fig, eixos = plt.subplots(2, 1, figsize=(9.5, 6.6), sharex=True)
fig.subplots_adjust(left=0.1, right=0.86, top=0.82, bottom=0.14, hspace=0.38)
cabecalho(fig, "Conversão e adoção do Crédito Garantido, semana a semana",
          "A variante perde conversão em todas as semanas e ganha adoção em todas as semanas.")
for ax, (num, den, titulo, casas) in zip(eixos, [
    ("pedidos", "sessoes", "Conversão (pedidos ÷ sessões)", 1),
    ("pedidos_com_cg", "pedidos", "Adoção do Crédito Garantido (pedidos com CG ÷ pedidos)", 0),
]):
    for grupo, cor in [("Controle", COR_CONTROLE), ("Variante", COR_VARIANTE)]:
        serie = semanal[(num, grupo)] / semanal[(den, grupo)] * 100
        ax.plot(semanal.index, serie, color=cor, lw=2, marker="o", ms=4)
        ax.text(semanal.index[-1] + pd.Timedelta(days=3), serie.iloc[-1],
                f"{grupo}  {br(serie.iloc[-1], casas)}%", color=TINTA, fontsize=9.5, va="center")
    ax.set_title(titulo, loc="left", fontsize=11.5, fontweight="bold")
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{br(v, 0)}%"))
    eixos_limpos(ax)
eixos[0].set_ylim(8, 15)
eixos[1].set_ylim(0, 28)
eixos[1].xaxis.set_major_formatter(FuncFormatter(
    lambda v, _: matplotlib.dates.num2date(v).strftime("%d/%m")))
eixos[1].set_xlabel("Semana (início na segunda-feira)", fontsize=9.5, color=CINZA)
nota_rodape(fig, AVISO.replace(" Gráfico", "\nGráfico") + " A primeira e a última semana são parciais.")
fig.savefig(PASTA_IMG / "02_conversao_adocao_semanal.png")
plt.close(fig)

# ---------------------------------------------------------------------------
# 6. Visual 3: receita por sessão, passagem + Crédito Garantido
# ---------------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(9.5, 4.6))
fig.subplots_adjust(left=0.2, right=0.95, top=0.72, bottom=0.2)
cabecalho(fig, "A variante troca receita de passagem por receita de Crédito Garantido",
          "Receita por sessão. No total, os dois grupos ficam praticamente iguais.")
grupos = [("Controle\n(desmarcado)", ctrl), ("Variante\n(marcado)", vari)]
for i, (rotulo, m) in enumerate(grupos):
    p, c = m["Receita da passagem por sessão"], m["Receita do CG por sessão"]
    ax.barh(i, p, color="#9DB0D3", height=0.55, label="Passagem" if i == 0 else None)
    ax.barh(i, c, left=p, color=COR_CG, height=0.55, label="Crédito Garantido" if i == 0 else None)
    ax.text(p / 2, i, reais(p), ha="center", va="center", fontsize=10.5)
    ax.text(p + c + 0.15, i, f"{reais(c)} de CG  ·  total {reais(p + c)}", va="center", fontsize=10.5)
ax.set_yticks([0, 1])
ax.set_yticklabels([g for g, _ in grupos], fontsize=10.5)
ax.invert_yaxis()
ax.set_xlim(0, 20)
ax.set_xticks([0, 5, 10, 15, 20])
ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: reais(v, 0)))
for lado in ["top", "right", "left"]:
    ax.spines[lado].set_visible(False)
ax.tick_params(length=0, labelsize=9.5)
ax.legend(frameon=False, ncol=2, loc="lower left", bbox_to_anchor=(0, 1.0), fontsize=9.5)
nota_rodape(fig)
fig.savefig(PASTA_IMG / "03_receita_por_sessao.png")
plt.close(fig)

# ---------------------------------------------------------------------------
# 7. Visual 4: por dispositivo
# ---------------------------------------------------------------------------
DISPOSITIVOS = [("Android", "App Android"), ("iOS", "App iOS"), ("Desktop", "Site desktop")]
fig, eixos = plt.subplots(1, 2, figsize=(10.5, 4.8))
fig.subplots_adjust(left=0.06, right=0.98, top=0.74, bottom=0.16, wspace=0.18)
cabecalho(fig, "O mesmo padrão em todos os dispositivos",
          "A conversão cai em todos; a receita total por sessão fica perto do controle.")
for ax, (indicador, titulo, fmt) in zip(eixos, [
    ("Conversão", "Conversão", lambda v: pct(v, 1)),
    ("Receita total por sessão", "Receita total por sessão", lambda v: reais(v)),
]):
    valores = []
    for chave, rotulo in DISPOSITIVOS:
        parte = df[df["dispositivo"] == chave]
        valores.append((rotulo, indicadores(parte[parte["grupo"] == "Controle"])[indicador],
                        indicadores(parte[parte["grupo"] == "Variante"])[indicador]))
    pos_x = np.arange(len(valores))
    b1 = ax.bar(pos_x - 0.19, [a for _, a, _ in valores], 0.36, color=COR_CONTROLE, label="Controle")
    b2 = ax.bar(pos_x + 0.19, [b for _, _, b in valores], 0.36, color=COR_VARIANTE, label="Variante")
    maximo = max(max(a, b) for _, a, b in valores)
    for barras in (b1, b2):
        for barra in barras:
            v = barra.get_height()
            ax.text(barra.get_x() + barra.get_width() / 2, v + maximo * 0.02, fmt(v),
                    ha="center", va="bottom", fontsize=8.5)
    ax.set_xticks(pos_x)
    ax.set_xticklabels([r for r, _, _ in valores])
    ax.set_ylim(0, maximo * 1.2)
    ax.set_yticks([])
    for lado in ["top", "right", "left"]:
        ax.spines[lado].set_visible(False)
    ax.tick_params(length=0, labelsize=9.5)
    ax.set_title(titulo, loc="left", fontsize=11.5, fontweight="bold")
eixos[1].legend(frameon=False, ncol=2, loc="upper right", bbox_to_anchor=(1, 1.22), fontsize=9.5)
nota_rodape(fig)
fig.savefig(PASTA_IMG / "04_dispositivos.png")
plt.close(fig)

print(f"Imagens salvas em {PASTA_IMG}")
