"""Perfis de altitude. Todas as medidas estão em metros."""

from math import ceil, cos, pi, sin


# Inclinação média, variação da rampa, comprimento de onda e fase inicial.
# São escolhas de direção de arte, não levantamentos topográficos.
PERFIS_VERTICAIS = {
    "MINAS":    (0.112, 0.082, 32,  0.20),
    "PORTO":    (0.128, 0.082, 40, -0.32),
    "NORDESTE": (0.079, 0.085, 29,  0.80),
    "INTERIOR": (0.036, 0.062, 44,  0.52),
    "BRASIL":   (0.065, 0.077, 35,  1.30),
    "ANDINO":   (0.048, 0.064, 30, -0.35),
    "BOCA":     (0.017, 0.036, 39,  0.55),
    "PARATY":   (0.011, 0.028, 32, -0.16),
    "MORRO":    (0.023, 0.027, 39,  0.73),
}


class Relevo:
    """A mesma curva guia a pavimentação, os acessos e as fundações."""

    def __init__(self, opcoes):
        media, amplitude, onda, fase = PERFIS_VERTICAIS[opcoes.preset]
        self.media = media
        self.amplitude = amplitude
        self.frequencia = 2 * pi / onda
        self.fase = fase + 0.46 * sin(opcoes.semente * 0.37)
        self.ganho = opcoes.inclinacao * (-1 if opcoes.inverter else 1)
        self.ondulacao = opcoes.ondulacao

    def altura(self, x):
        """Integral da declividade. A origem permanece na cota zero."""
        fase = self.fase
        k = self.frequencia
        onda = (cos(fase) - cos(k * x + fase)) / k
        return self.ganho * (self.media * x + self.amplitude * self.ondulacao * onda)

    def extremos(self, centro, largura):
        """Amostra também dentro do lote, pois a crista pode cair no meio."""
        inicio = centro - largura / 2
        segmentos = max(2, ceil(largura / 0.20))
        cotas = [self.altura(inicio + largura * i / segmentos)
                 for i in range(segmentos + 1)]
        return min(cotas), max(cotas)

