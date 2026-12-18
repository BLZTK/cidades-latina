"""Casas em patamares, escadarias e passagens da encosta."""

import math
import random
from mathutils import Matrix, Vector
from . import recursos
from .recursos import caixa, cilindro, flora, malha, pigmento, texto, vaso_de_planta
from .urbanismo import _fio, bloco_rigido, eixo_urbano



def encosta(opcoes, colecao, relevo):
    """Combina o declive longitudinal com níveis independentes na transversal."""
    tracado = eixo_urbano(opcoes)
    sorteio = random.Random(opcoes.semente)
    sorteio_plantas = random.Random(345 + opcoes.semente)
    pal = 'b65e3b f2d397 719d99 c98e75 dabca0 91b8c0 d89152 b9af9f d5684f c2c984'.split()

    def bloco(n, x, y, z, w, d, h, c):
        return caixa(n, (x, y, z), (w / 2, d / 2, h / 2), pigmento(c), colecao)

    def tubo(n, x, y, z, radius, h, c):
        return cilindro(n, (x, y, z), radius, h, pigmento(c), colecao)

    def abertura(x, y, z, porta=False):
        w, h = (0.92, 2.1) if porta else (1.26, 1.06)
        z += 1.05 if porta else 1.51
        bloco('Requadro', x, y - 0.044, z, w + 0.14, 0.12, h + 0.14, 'e4dbbd')
        bloco('Porta' if porta else 'Vidro', x, y - 0.12, z, w, 0.064, h, sorteio.choice(['446d67', '845034',
            '7d3f35']) if porta else '273b43')
        if porta:
            bloco('Fechadura', x + 0.32, y - 0.168, z - 0.04, 0.073, 0.041, 0.22, '827560')
            bloco('Ferro', x + 0.26, y - 0.21, z, 0.17, 0.045, 0.036, 'b8afa2')
            if detalhe.random() < 0.61:
                for a in (-0.46, 0.43):
                    bloco('Painel', x, y - 0.17, z + a, 0.63, 0.04, 0.66, '81543d')
        if not porta:
            for dx in (-0.42, 0, 0.42):
                bloco('Ferro', x + dx, y - 0.167, z, 0.032, 0.04, h, 'b8b6a5')
            bloco('Caixilho', x, y - 0.18, z, w, 0.043, 0.045, 'dad8c4')
            bloco('Peitoril', x, y - 0.14, z - 0.61, w + 0.22, 0.3, 0.07, 'acaa99')
    # O traçado é independente do detalhamento e da vegetação.
    sorteio_lotes = random.Random(opcoes.semente * 437 + 7)
    detalhe = random.Random(opcoes.semente * 19 + 48)
    irregular = opcoes.formato
    passo = 6.6
    n = opcoes.grade
    meio = (n - 1) * passo / 2
    bloco('Via', meio, -2.65, -0.15, n * passo + 16, 5.32, 0.3, '4c4c4b')
    bloco('Sarjeta', meio, -0.13, 0.009, n * passo + 16, 0.25, 0.023, '797872')
    y = z = 0
    caminhos = []
    for j in range(opcoes.camadas):
        altura = (2.82 + irregular * sorteio_lotes.uniform(-0.57, 0.69)) * opcoes.desnivel
        prof = 9.7 + irregular * sorteio_lotes.uniform(-0.36, 1.45)
        desloc = irregular * (math.sin(1.67 * j) * 2.15 + sorteio_lotes.uniform(-0.45, 0.45))
        # Partição da faixa com passagens reservadas antes das construções.
        bordas = [(k - 0.5) * passo + desloc + (sorteio_lotes.uniform(-0.95,
            0.95) * irregular if 0 < k < n else 0) for k in range(n + 1)]
        escadas = set(range((j + 1) % 3 if n >= 3 else 0, n, 3))
        if n >= 5 and (not j):
            escadas = {1, n - 1}
        bloco('Contenção', meio, y + prof / 2, z - (z + 0.64) / 2, n * passo + 13, prof, z + 0.64, '877f6e')
        bloco('Passeio', meio, y + prof / 2, z + 0.044, n * passo + 13, prof, 0.088, 'a69d8e')
        bloco('Guia', meio, y + 0.067, z + 0.071, n * passo + 13, 0.134, 0.056, 'c6bba5')
        for k in sorted(escadas):
            centro_x = bordas[k]
            if j == 0:
                caminhos.append(centro_x)
            if j == opcoes.camadas - 1:
                continue
            m = max(1, math.ceil(altura / 0.174))
            landing = 0.78 if m > 8 else 0
            inicio = y + prof - m * 0.295 - landing
            bloco('Passeio', centro_x, (inicio + y + 1.66) / 2, z + 0.09, 1.48, inicio - y - 1.66, 0.012, 'aea595')
            for q in range(m):
                h = altura * (q + 1) / m + 0.088
                centro_y = inicio + (q + 0.5) * 0.295 + (landing if q >= m // 2 else 0)
                bloco('Degrau', centro_x, centro_y, z + h / 2, 1.5, 0.295, h, 'a39c90')
                bloco('Borda do degrau', centro_x, centro_y - 0.122, z + h + 0.003, 1.49, 0.048, 0.009, 'c1b9ab')
                if q == m // 2 - 1 and landing:
                    bloco('Patamar', centro_x, centro_y + 0.1475 + landing / 2, z + h / 2, 1.5, landing, h,
                        'b6aca2')
                if q % 4 == 0 or q == m - 1:
                    tubo('Ferro', centro_x - 0.66, centro_y, z + h + 0.43, 0.024, 0.86, '3c4b49')
                    pt = Vector((centro_x - 0.66, centro_y, z + h + 0.86))
                    if q:
                        bar = tubo('Ferro', *(ant + pt) * 0.5, 0.029, (pt - ant).length, '3c4b49')
                        bar.rotation_euler = (pt - ant).to_track_quat('Z', 'Y').to_euler()
                    ant = pt
        for i in range(n):
            a0 = bordas[i] + (0.84 if i in escadas else 0.09)
            a1 = bordas[i + 1] - (0.84 if i + 1 in escadas else 0.09)
            ang = sorteio_lotes.uniform(-0.118, 0.118) * irregular
            front = y + 2.05 + sorteio_lotes.uniform(0.05, 1.45) * irregular + abs(ang) * (a1 - a0) * 0.5
            depth = y + prof - 0.32 - front - abs(ang) * (a1 - a0) * 0.5
            center = (a0 + a1) / 2
            width = a1 - a0 - 0.16 - abs(ang) * (depth + 0.73)
            if width < 3.9:
                ang = 0
                width = a1 - a0 - 0.16
            antes = len(colecao.criados)
            andares = sorteio_lotes.randint(1, max(1, min(4, int(opcoes.altura_max / 2.72))))
            modelo = sorteio_lotes.randrange(7)
            altura_casa = sorteio_lotes.uniform(0.94, 1.055)
            porta_esquerda = sorteio_lotes.choice((True, False))
            for f in range(andares):
                floor = z + 0.09 + 2.72 * f
                recuo = sorteio.choice([0, 0.26, 0.91, 1.18]) if f else 0
                split = sorteio.uniform(0.39, 0.61)
                cor = sorteio.choice(pal)
                tijolo = sorteio.random() < (0.42 if f else 0.17)
                if tijolo:
                    cor = 'a75035'
                cap = f == andares - 1
                for k in range(2):
                    l = width * (split if k == 0 else 1 - split)
                    centro_x = center - width / 2 + l / 2 if k == 0 else center + width / 2 - l / 2
                    intervalo = sorteio.uniform(0.41, 1.33) if (i + j + f) % 2 == k else 0
                    intervalo = min(intervalo, max(0.0, depth - recuo - 3.05))
                    a = front + recuo + intervalo
                    d = depth - recuo - intervalo
                    if cap and f and (k == 1) and (depth - recuo - intervalo > 4.5) and (sorteio.random() < 0.34):
                        a += 1.55
                        d -= 1.55
                    if cap and f and (k == 1) and (modelo == 1):
                        continue
                    bloco('Ampliação', centro_x, a + d / 2, floor + 1.31, l, d, 2.62, cor)
                    bloco('Laje', centro_x, a + d / 2 - 0.1, floor + 2.67, l + 0.05, d + 0.27, 0.135, 'aaa39a')
                    if not f:
                        bloco('Fundação', centro_x, a + d / 2 - 0.018, floor + 0.044, l, 0.036 + d, 0.16, '726f61')
                    if modelo == 2 and (not f) and (k == 1):
                        bloco('Portão', centro_x, a - 0.08, floor + 1.12, l - 0.2, 0.13, 2.24, '5f7879')
                        for q in range(17):
                            bloco('Travessa', centro_x, a - 0.17, floor + 0.08 + q * 0.13, l - 0.21, 0.038,
                                0.033, '98a6a5')
                    else:
                        porta = (k == 0 if modelo == 2 else (k == 0) == porta_esquerda) and (not f or recuo > 0.7)
                        abertura(centro_x, a, floor, porta)
                        if not f and porta:
                            bloco('Soleira', centro_x, a - 0.235, floor - 0.019, 1.1, 0.47, 0.074, '968779')
                            bloco('Número', centro_x + 0.61, a - 0.09, floor + 1.91, 0.24, 0.06, 0.156, '264662')
                            texto('Endereço', str(12 + 2 * i + 33 * j), (centro_x + 0.61, a - 0.133,
                                floor + 1.91), 0.121, pigmento('fff9db'), colecao)
                        if not porta and detalhe.random() < 0.42:
                            bloco('Toldo', centro_x, a - 0.37, floor + 2.19, min(l - 0.13, 1.72), 0.73, 0.068,
                                detalhe.choice(('a35435', '578583', 'c49843'))).rotation_euler.x = 0.17
                        if not porta and detalhe.random() < 0.32:
                            for barra in range(8):
                                bloco('Ferro', centro_x - 0.55 + barra * 0.157, a - 0.216, floor + 1.51,
                                    0.021, 0.028, 1.07, '464236')
                    if i in escadas and k == 0 or ((i + 1 in escadas or i == n - 1) and k == 1):
                        face = centro_x + (l / 2 + 0.03) * (1 if k else -1)
                        bloco('Requadro', face, a + d * 0.5, floor + 1.5, 0.1, 1.48, 1.21, 'efe3cb')
                        bloco('Vidro', face + (0.065 if k else -0.065), a + d * 0.5, floor + 1.5, 0.06, 1.32,
                            1.06, '394552')
                    if cap and modelo in (0, 3):
                        for row in range(2):
                            material = 'aa4b30' if modelo == 0 else '858783'
                            caimento = 0.31 if modelo == 0 else 0.145
                            yy = a + d * (0.25 + 0.5 * row)
                            ztop = floor + 2.8 + math.tan(caimento) * d * 0.25

                            obj = bloco('Telha' if modelo == 0 else 'Zinco', centro_x, yy, ztop, l + 0.11,
                                d * 0.5 / math.cos(caimento) + 0.14, 0.113, material)
                            obj.rotation_euler.x = caimento * (1 - 2 * row)
                            for q in range(13):
                                bar = tubo('Telha' if modelo == 0 else 'Zinco',
                                    centro_x - l * 0.46 + q * l * 0.92 / 12, yy, ztop + 0.055, 0.046,
                                    d * 0.5 / math.cos(caimento) + 0.1, material)
                                bar.rotation_euler.x = math.pi / 2 + caimento * (1 - 2 * row)
                        verts = [(dx, dy, dz) for dx in (-l / 2, l / 2) for dy, dz in ((0, 0), (d, 0), (d / 2,
                            math.tan(caimento) * d * 0.5))]
                        malha('Oitão', verts, [(0, 2, 1), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3,
                            5)], [cor], [0] * 5, colecao, (centro_x, a, floor + 2.785))
                    if tijolo:
                        bloco('Pilar', centro_x + (-1 if not k else 1) * (l / 2 - 0.075), a - 0.025,
                            floor + 1.3, 0.15, 0.16, 2.6, '948c7d')
                    if f:
                        bloco('Laje', centro_x, front + (a - front) / 2 - 0.08, floor - 0.067, l,
                            0.36 + a - front, 0.13, 'ada49a')
                        if recuo + intervalo > 0.55:
                            bloco('Ferro', centro_x, front - 0.14, floor + 0.92, l, 0.05, 0.055, '393e3c')
                            for q in range(11):
                                bloco('Ferro', centro_x - l / 2 + q * l / 10, front - 0.14, floor + 0.46,
                                    0.032, 0.042, 0.92, '434a45')
                    elif modelo != 2 and (not porta) and (detalhe.random() < 0.68):
                        vaso_de_planta(sorteio_plantas, centro_x - 0.47, a - 0.42, 'vaso', colecao, z - 0.08)
            roof = z + 0.09 + 2.72 * andares
            if modelo == 1 and andares > 1:
                roof -= 2.72
            if sorteio.random() < 0.65 and modelo not in (0, 3, 1):
                tx = center - width * 0.23
                tubo('Caixa', tx, front + depth * 0.69, roof + 0.46, 0.69, 0.92, '275589')
                tubo('Tampa', tx, front + depth * 0.69, roof + 0.96, 0.76, 0.1, '316da0')
            if modelo in (0, 3):
                pass
            elif modelo == 1 and andares > 1:
                for a in (0.19, 0.39):
                    flora(sorteio_plantas, colecao, (center + width * a, front + depth * 0.74, roof + 0.035),
                        1.15, 'agave')
            elif (j + i) % 3 != 1:
                for u in (-0.82, 0.82):
                    for v in (depth - 2.43, depth - 0.93):
                        bloco('Ferro', center + u, front + v, roof + 0.94, 0.07, 0.07, 1.88, '544b40')
                bloco('Zinco', center, front + depth - 1.68, roof + 1.91, 2.55, 2.25, 0.09,
                    'b8b4a4').rotation_euler.x = 0.105
            else:
                for a in (-1.38, 1.38):
                    tubo('Ferro', center + a, front + depth * 0.73, roof + 0.8, 0.032, 1.6, '534e42')
                _fio((center - 1.38, front + depth * 0.73, roof + 1.57), (center + 1.38, front + depth * 0.73,
                    roof + 1.57), colecao, 0.09)
                for k, c in enumerate(['c98256', 'f8f0de', '698cad', 'b44945']):
                    bloco('Roupa', center - 0.9 + k * 0.59, front + depth * 0.73, roof + 1.19, 0.46, 0.024,
                        0.63, c)
            if modelo in (4, 5, 6):
                xx = center + width * 0.32
                tubo('Antena', xx, front + depth - 0.46, roof + 0.99, 0.022, 1.99, '535150')
                for h in (1.62, 1.94):
                    bloco('Ferro', xx, front + depth - 0.46, roof + h, 0.88, 0.036, 0.028, '716e66')
            if modelo == 6 and andares >= 1:
                for q in range(3):
                    bloco('Platibanda', center, front + depth - 0.11, roof + 0.13 + q * 0.21, width - 0.14,
                        0.13, 0.19, 'b96442')
            # Uma única transformação rígida por casa mantém as janelas no seu vão.
            pivot = Vector((center, front + depth / 2, z + 0.09))
            rot = Matrix.Rotation(ang, 3, 'Z')
            conjunto = colecao.desde(antes)
            baixa, alta = relevo.extremos(center, a1 - a0)
            for parte in conjunto:
                parte.location.z += alta
                if parte.name.startswith('Fundação'):
                    parte.location.z -= (alta - baixa) * 0.5
                    parte.scale.z *= 1 + (alta - baixa) / 0.16
            for ob in conjunto:
                ob['lote'] = f'{j}-{i}'
                ob['limites'] = [a0, a1, y + 1.66, y + prof]
                if ob.type == 'CURVE':
                    for spline in ob.data.splines:
                        for point in spline.bezier_points:
                            u = point.co - pivot
                            u.z *= altura_casa
                            point.co = pivot + rot @ u
                    continue
                u = ob.location - pivot
                u.z *= altura_casa
                ob.location = pivot + rot @ u
                ob.rotation_euler.z += ang
                if abs(ob.rotation_euler.x) < 0.5:
                    ob.scale.z *= altura_casa
            bloco_rigido(colecao, conjunto, y + prof / 2, tracado, prof, f'Encosta {j + 1} • Casa {i + 1}', True)
            if (j + i) % 3 == 1 and i not in escadas and recursos.vegetacao_ativa():
                px = a0 + 0.44
                bloco('Canteiro', px, y + 0.42, z + 0.143, 0.84, 0.72, 0.115, '664935')
                flora(sorteio_plantas, colecao, (px, y + 0.42, z + 0.18), sorteio_plantas.uniform(3.75, 5.85),
                    'copa')
            if j == 0 and i % 2 == 0:
                bloco('Boca de lobo', a0 + 0.56, -0.13, 0.026, 0.82, 0.205, 0.018, '303332')
                for u in range(9):
                    bloco('Ferro', a0 + 0.195 + u * 0.09, -0.13, 0.04, 0.029, 0.203, 0.023, '656764')
        for side in (-1, 1):
            for v in range(3):
                px = meio + side * (n * passo / 2 + 4.1 + sorteio_plantas.uniform(0, 1.55))
                flora(sorteio_plantas, colecao, (px, y + 1.85 + v * 2.9, z), sorteio_plantas.uniform(4.2,
                    8.3), 'copa' if v != 1 else 'palmeira')
        y += prof
        z += altura
    if caminhos:
        colecao.colecao['acesso'] = caminhos[0]
    if recursos.vegetacao_ativa():
        bloco('Terra', meio, y + 1.7, (z - altura - 0.51) / 2, n * passo + 13, 3.4, z - altura + 0.686, '71674d')
        for k in range(n * 2 + 3):
            x = meio - (n * passo + 9) * 0.5 + (n * passo + 9) * k / (n * 2 + 2)
            flora(sorteio_plantas, colecao, (x, y + 1.45, z - altura + 0.088), sorteio_plantas.uniform(5.1,
                9.3), 'copa' if k % 4 else 'palmeira')
    for i in range(0, n + 1, 3):
        x = i * passo - 1.83
        tubo('Poste', x, 0.16, 3.44, 0.103, 6.88, '968f83')
        bloco('Cruzeta', x, 0.16, 6.49, 0.095, 1.16, 0.08, '635648')
        if i:
            for v in (-0.3, 0, 0.3, 0.61):
                _fio((x - 3 * passo, v, 6.49), (x, v, 6.49), colecao, 0.62)
