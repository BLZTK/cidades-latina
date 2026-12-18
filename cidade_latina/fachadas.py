"""Arquitetura regional e acessos das casas voltadas à rua."""

import math
import bpy
import random
from .recursos import acabamento_pbr, caixa, cilindro, flora, material_cor, texto
from .urbanismo import PASSOS, _fio, bloco_rigido, eixo_urbano, escada_de_acesso, forma, parcelas, rua_fundos



def regiao(opcoes, colecao, relevo):
    """Monta a via e ajusta o acesso de cada fachada ao perfil do terreno."""
    sorteio = random.Random(opcoes.semente)
    sao_paulo, olinda, valparaiso, guatape = [opcoes.preset == k for k in ('BRASIL', 'NORDESTE', 'PORTO',
        'ANDINO')]
    minas, paraty, boca = [opcoes.preset == k for k in ('MINAS', 'PARATY', 'BOCA')]
    modulo = PASSOS[opcoes.preset]
    tracado = eixo_urbano(opcoes)
    sorteio_formas = random.Random(opcoes.semente * 91)
    sorteio_plantas = random.Random(opcoes.semente + 237)
    borda = 3.85 if boca or paraty or minas else 4.75 if sao_paulo else 3.55 if valparaiso else 3.25 if olinda else 2.85

    def mat(c):
        return material_cor('Local_' + c, tuple(((int(c[j:j + 2], 16) / 255) ** 2.2 for j in (0, 2, 4))) + (1,))

    def bloco(n, x, y, z, dx, dy, dz, c):
        return caixa(n, (x, y, z), (dx / 2, dy / 2, dz / 2), mat(c), colecao)

    def tubo(n, x, y, z, rad, h, c):
        return cilindro(n, (x, y, z), rad, h, mat(c), colecao)

    comprimento = modulo * opcoes.grade
    centro_da_via = (comprimento - modulo) / 2
    via = borda - (1.42 if sao_paulo else 1.05)
    bloco('Via', centro_da_via, 0, -0.16, comprimento + 12, via * 2, 0.32,
        '505359' if sao_paulo or valparaiso else '968d81')
    for lado_rua in [-1, 1]:
        bloco('Passeio', centro_da_via, lado_rua * (via + borda) / 2, 0.025, comprimento + 12, borda - via,
            0.24, 'b9aea0' if not guatape else 'ba7750')
        bloco('Guia', centro_da_via, lado_rua * (via + 0.05), 0.08, comprimento + 12, 0.12, 0.16, 'cec5b7')
    if olinda or guatape or boca or paraty or minas:
        # Pavimento em uma malha, com juntas alternadas.
        vertices, faces = ([], [])
        for j in range(round(via * 2 / 0.23)):
            for k in range(int((comprimento + 10) / 0.39)):
                x = -modulo / 2 - 5 + 0.39 * k + 0.195 * (j % 2)
                y = -via + 0.12 + j * 0.23
                base = len(vertices)
                z = sorteio.uniform(0.004, 0.014)
                for u, v in [(-0.188, -0.109), (0.188, -0.109), (0.188, 0.109), (-0.188, 0.109)]:
                    if paraty:
                        u *= sorteio.uniform(0.74, 1)
                        v *= sorteio.uniform(0.73, 1)
                    vertices.append((x + u, y + v, z))
                faces.append(tuple(range(base, base + 4)))
        mesh = bpy.data.meshes.new('Pedras')
        mesh.from_pydata(vertices, [], faces)
        for cor in ('bcb3a7', 'a39c95', 'aaa39e', 'b5a99c'):
            mesh.materials.append(acabamento_pbr('Pedra', mat(cor)))
        for face in mesh.polygons:
            face.material_index = sorteio.randrange(4)
        colecao.adicionar(bpy.data.objects.new('Calçamento', mesh))
    creme = 'fff0cf'
    escuro = '263d40'

    def grade(x, y, z, l, h, c, num):
        for a in (-1, 1):
            bloco('Travessa', x, y, z + a * h / 2, l, 0.075, 0.06, c)
        for j in range(num + 1):
            bloco('Balaustre', x - l / 2 + l * j / num, y, z, 0.04, 0.05, h, c)

    def vao(x, z, l, h, c, porta=False, y=0):
        bloco('Guarnição', x, y - 0.07, z, l + 0.21, 0.16, h + 0.2, c)
        bloco('Painel' if porta else 'Vidro', x, y - 0.166, z, l, 0.055, h, madeira if porta else '243d49')
        for a in (-1, 1):
            if porta:
                for t in (-0.25, 0.12):
                    bloco('Almofada', x + a * l * 0.234, y - 0.21, z + t * h, l * 0.39, 0.05, h * 0.3,
                        acabamento if guatape else madeira)
            elif olinda or guatape:
                bloco('Folha', x + a * l * 0.39, y - 0.205, z, l * 0.23, 0.06, h, madeira)
                for j in range(10):
                    bloco('Veneziana', x + a * l * 0.39, y - 0.245, z - h * 0.44 + j * h * 0.097, l * 0.225,
                        0.04, 0.037, madeira)
        bloco('Montante', x, y - 0.224, z, 0.042, 0.045, h, c)
        for q in [0.33] if porta else [-0.16, 0.17]:
            bloco('Divisão', x, y - 0.224, z + q * h, l, 0.05, 0.042, c)
        if not porta:
            bloco('Peitoril', x, y - 0.12, z - h / 2 - 0.103, l + 0.32, 0.33, 0.085, c)
        if olinda or guatape:
            bloco('Verga', x, y - 0.109, z + h / 2 + 0.148, l + 0.36, 0.22, 0.1, c)

    def empena(altura_topo, altura):
        mesh = bpy.data.meshes.new('Empena')
        vertices = [(x, y, z) for x in (-modulo / 2 + 0.018, modulo / 2 - 0.018) for y, z in [(0, 0), (8, 0),
            (4, altura)]]
        mesh.from_pydata(vertices, [], [(0, 2, 1), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)])
        mesh.materials.append(mat(parede))
        ob = bpy.data.objects.new('Empena', mesh)
        ob.location.z = altura_topo
        colecao.adicionar(ob)

    def telhado(altura_topo):
        empena(altura_topo, 1.23)
        for lado_rua in (-1, 1):
            a = -lado_rua * 0.26
            yy = 4 + lado_rua * 2.31
            z = altura_topo + 0.614
            bloco('Telhado', 0, yy, z, modulo, 4.8, 0.12, '99472f').rotation_euler.x = a
            for j in range(int(modulo / 0.18)):
                tubo('Telha', -modulo / 2 + 0.09 + j * 0.18, yy, z + 0.067, 0.057, 4.8,
                    'ca7047').rotation_euler.x = math.pi / 2 + a
        tubo('Cumeeira', 0, 4, altura_topo + 1.29, 0.105, modulo, 'b75636').rotation_euler.y = math.pi / 2
        bloco('Beiral', 0, -0.58, altura_topo - 0.05, modulo, 0.14, 0.17, madeira)
        for k in range(12):
            bloco('Cachorro', -modulo / 2 + 0.23 + k * (modulo - 0.46) / 11, -0.29, altura_topo - 0.14, 0.09,
                0.62, 0.12, madeira)
    for lado_rua in (1, -1):
        lotes = parcelas(opcoes, modulo, lado_rua)
        tipos = list(range(6))
        sorteio_tipos = random.Random(opcoes.semente * 801 + lado_rua * 7)
        sorteio_tipos.shuffle(tipos)
        for i in range(opcoes.grade):
            centro, largura_lote, recuo, centro_passagem, intervalo = lotes[i]
            anteriores = len(colecao.criados)
            if i and i % 6 == 0:
                sorteio_tipos.shuffle(tipos)
            variante = tipos[i % 6]
            parede = sorteio.choice(('e2b05d', 'b84e47', '6792ac', '609780', 'e09683', 'e8d5ad'))
            madeira = sorteio.choice(('275456', '753e30', '36567b', '47412e'))
            acabamento = creme
            baixa, alta = relevo.extremos(centro, largura_lote)
            base = alta + 0.166
            if sao_paulo:
                parede = sorteio.choice(('dbbc89', 'd6cec2', '93afa5', 'bb8667', 'bcbdad'))
                acabamento = 'b9c0b9'
                comercio = variante == 2
                andares = min([2, 3, 1, 2, 1, 2][variante], max(1, int(opcoes.altura_max / 3)))
                bloco('Térreo', 0, 4, 1.45, modulo - 0.02, 8, 2.9, parede)
                bloco('Portão', -0.76, -0.08, 1.29, 3.63, 0.14, 2.57, '415356' if not comercio else '777f83')
                for j in range(23):
                    if comercio or variante % 2:
                        bloco('Lâmina', -0.76, -0.17, 0.09 + j * 0.108, 3.59, 0.05, 0.035, '929590')
                    else:
                        bloco('Friso', -2.48 + j * 0.156, -0.17, 1.29, 0.038, 0.06, 2.54, '647573')
                vao(1.94, 1.13, 1.02, 2.25, 'ece3d2', True)
                bloco('Medidor', 1.25, -0.15, 1.52, 0.26, 0.18, 0.4, '60686b')
                for f in range(andares):
                    z = 3 * (f + 1)
                    bloco('Laje', 0, 3.86, z - 0.07, modulo, 8.4, 0.16, 'a9a6a0')
                    if not f:
                        continue
                    frente_casa = sorteio.uniform(0.3, 1.45) * opcoes.bagunca + 0.14
                    tijolo = variante in (0, 3) and f == andares - 1
                    bloco('Ampliação', 0, 4 + frente_casa / 2, z - 1.57, modulo - 0.06, 8 - frente_casa, 2.84,
                        'a75035' if tijolo else parede)
                    if tijolo:
                        for u in (-2.89, 0, 2.89):
                            bloco('Pilar', u, frente_casa - 0.02, z - 1.5, 0.17, 0.17, 2.85, 'aaa397')
                    vao(-1.32, z - 1.45, 1.84, 1.22, creme, y=frente_casa)
                    vao(1.38, z - 1.86, 1.1, 2.15, creme, True, frente_casa)
                    grade(0, -0.3, z - 2.49, modulo - 0.13, 0.95, '3d474a', 36)
                if comercio:
                    bloco('Faixa', 0, -0.46, 2.84, modulo, 0.18, 0.7, '234761')
                    texto('Comércio', 'OFICINA DO BAIRRO', (0, -0.57, 2.84), 0.42, mat(creme), colecao)
                    bloco('Toldo', -0.74, -0.6, 2.36, 3.95, 1.18, 0.09, 'd38431').rotation_euler.x = 0.22
                if variante % 2 == 0:
                    tubo("Caixa d'água", -1.3, 2, z + 0.52, 0.73, 1.04, '23649c')
                    tubo('Tampa', -1.3, 2, z + 1.06, 0.82, 0.12, '184677')
                else:
                    for u in (-2.82, 2.82):
                        for yy in (0.35, 4.86):
                            hh = 2.24 + (yy - 2.5) * 0.093
                            bloco('Coluna', u, yy, z + hh / 2, 0.15, 0.15, hh, '968d80')
                    bloco('Fibrocimento', 0, 2.5, z + 2.24, modulo, 5.4, 0.11, 'bdb9ac').rotation_euler.x = 0.093
            elif boca:
                cores = ['bb3731', '207c85', 'ecae26', '25609c', '468766', 'dc6636']
                andares = min([2, 1, 3, 2, 1, 2][variante], max(1, int(opcoes.altura_max / 3)))
                galeria = variante in (0, 2, 5)
                loja = variante in (1, 3, 5)
                faixa = cores[(variante + 2) % 6]
                parede = cores[variante]
                bloco('Conventillo', 0, 4.2, 1.5 * andares, modulo - 0.02, 8, 3 * andares, cores[variante])
                for f in range(andares):
                    z = f * 3
                    for j in range(3):
                        x = (j - 1) * 2.36
                        color = cores[(variante + f * 2 + (1 if j == 2 and variante != 4 else 0)) % 6]
                        if variante == 3:
                            color = cores[(j + 2 + f) % 6]
                        bloco('Chapa', x, 0.13, z + 1.5, 2.36, 0.17, 2.98, color)
                        for k in range(20):
                            bloco('Canelada', x - 1.11 + k * 0.117, 0.032, z + 1.5, 0.036, 0.057, 2.98, color)
                        madeira = cores[(variante + 3 + j) % 6]
                        acabamento = cores[(variante + 2) % 6]
                        porta_frontal = j == (0 if variante in (1,
                            4) else 1) and (not f or galeria) or (f == 0 and variante == 3)
                        vao(x, z + (1.22 if porta_frontal else 1.63), 1.27, 2.44 if porta_frontal else 1.72,
                            creme, porta_frontal)
                        if not porta_frontal:
                            for side in (-1, 1):
                                bloco('Veneziana', x + side * 0.87, -0.12, z + 1.63, 0.37, 0.15, 1.82, madeira)
                                for k in range(12):
                                    bloco('Aleta', x + side * 0.87, -0.212, z + 0.85 + 0.138 * k, 0.33, 0.05,
                                        0.045, madeira)
                    if f and galeria:
                        bloco('Sacada', 0, -0.48, z, modulo - 0.08, 1.23, 0.17, '604034')
                        grade(0, -1.02, z + 0.56, modulo - 0.21, 1.02, '243331', 36)
                        for side in (-1, 1):
                            bloco('Ferro', side * (modulo / 2 - 0.1), -0.51, z + 1, 0.07, 1.05, 0.07, escuro)
                    if galeria:
                        for a in (-3.47, -1.19, 1.19, 3.47):
                            bloco('Ferro', a, -1, z + 1.49, 0.088, 0.088, 3, faixa)
                            for sinal in (-1, 1):
                                if abs(a + sinal * 0.25) < 3.58:
                                    bloco('Madeira', a + sinal * 0.22, -1, z + 2.69, 0.061, 0.085, 0.71,
                                        faixa).rotation_euler.y = sinal * 0.78
                    elif f:
                        for a in (-2.36, 0, 2.36):
                            bloco('Peitoril', a, -0.28, z + 0.63, 1.7, 0.54, 0.12, madeira)
                            grade(a, -0.52, z + 1, 1.64, 0.74, '222c29', 10)
                avanc = 1.27 if galeria else 0.46
                if variante in (1, 4):
                    empena(andares * 3, 1.04)
                    for sinal in (-1, 1):
                        bloco('Zinco', 0, 4 + 2.23 * sinal, 3 * andares + 0.53, modulo, 4.63, 0.13,
                            '6d7a80').rotation_euler.x = -0.235 * sinal
                else:
                    bloco('Zinco', 0, (8.3 - avanc) / 2, 3 * andares + 0.12, modulo, 8.3 + avanc, 0.17, '68787e')
                bloco('Testeira', 0, -avanc, 3 * andares, modulo, 0.13, 0.29, faixa)
                if loja:
                    nome = {1: 'TALLER DEL SUR', 3: 'LA VUELTA', 5: 'ALMACÉN DEL PUERTO'}[variante]
                    bloco('Painel', 0, -avanc - 0.15, 2.75, 5.2, 0.14, 0.54, '233636')
                    texto('Cartel', nome, (0, -avanc - 0.25, 2.75), 0.38, mat(creme), colecao)
                    if not galeria:
                        for k in range(22):
                            bloco('Toldo', -3.15 + 0.3 * k, -0.77, 2.34, 0.3, 1.32, 0.06,
                                faixa if k % 2 else creme).rotation_euler.x = 0.22
                if intervalo > 0.8 or i in (0, opcoes.grade - 1):
                    # A empena voltada ao acesso recebe revestimento e janelas.
                    side = (1 if lado_rua * (centro_passagem - centro) > 0 else -1) if intervalo > 0.8 else lado_rua * (-1 if i == 0 else 1)
                    for k in range(44):
                        bloco('Chapa', side * modulo / 2, 0.32 + 0.174 * k, 1.5 * andares, 0.06, 0.045,
                            3 * andares, cores[(variante + 1) % 6])
                    for f in range(andares):
                        for y0 in (1.55, 4.25):
                            bloco('Requadro', side * (modulo / 2 + 0.045), y0, f * 3 + 1.6, 0.11, 1.37, 1.68,
                                creme)
                            bloco('Vidro', side * (modulo / 2 + 0.115), y0, f * 3 + 1.6, 0.07, 1.21, 1.51, escuro)
                            bloco('Caixilho', side * (modulo / 2 + 0.17), y0, f * 3 + 1.6, 0.06, 0.055, 1.51,
                                creme)
            elif valparaiso:
                parede = ['b74835', '388898', 'd8a433', '628664', '826795', '3670a0'][variante]
                andares = min([2, 3, 1, 2, 3, 2][variante], max(1, int(opcoes.altura_max / 3)))
                altura_topo = andares * 3
                empena(altura_topo, 0.84)
                bloco('Casa de chapa', 0, 4, altura_topo / 2, modulo - 0.02, 8, altura_topo, parede)
                for k in range(53):
                    bloco('Chapa canelada', -modulo / 2 + 0.063 + k * (modulo - 0.126) / 52, -0.022,
                        altura_topo / 2, 0.036, 0.06, altura_topo, parede)
                for a in (-1, 1):
                    bloco('Canto', a * (modulo / 2 - 0.09), -0.07, altura_topo / 2, 0.15, 0.16, altura_topo, creme)
                for f in range(andares):
                    bloco('Cinta', 0, -0.081, 3 * f + 0.13, modulo, 0.16, 0.19, creme)
                    for j in range(3):
                        porta_frontal = f == 0 and j == 0
                        mirante = f == 1 and j == 1 and (variante % 2 == 0)
                        x = (j - 1) * 1.92
                        if mirante:
                            bloco('Mirador', x, -0.35, 4.54, 1.81, 0.79, 2.83, parede)
                            for z in (3.16, 5.93):
                                bloco('Moldura', x, -0.4, z, 2, 0.94, 0.16, creme)
                        vao(x, 3 * f + (1.21 if porta_frontal else 1.59), 1.09,
                            2.42 if porta_frontal else 1.82, creme, porta_frontal, -0.75 if mirante else -0.03)
                for a in (-1, 1):
                    bloco('Zinco', 0, 4 + a * 2.14, altura_topo + 0.43, modulo, 4.39, 0.15,
                        '69767d').rotation_euler.x = -a * 0.195
                bloco('Cornija', 0, -0.25, altura_topo, modulo, 0.32, 0.21, creme)
            else:
                sobrado = (variante in (1, 4) if guatape else variante == 2) and opcoes.altura_max >= 6.8
                if minas or paraty:
                    sobrado = (variante not in (1, 4) if minas else variante == 3) and opcoes.altura_max >= 6.8
                    parede = sorteio.choice(('efe8d9', 'fff8e7', 'f5f0e7', 'eadfce'))
                    madeira = ['2b546b', '6c332a', '29635e', 'aa862e', '385568', '663e38'][variante]
                    acabamento = madeira
                altura_topo = 6.8 if sobrado else 3.65
                if guatape:
                    parede = ['fcdf9b', 'fff6de', '81cace', 'fccf67', 'ebada5', 'fff1d3'][variante]
                    acabamento = ['24847b', 'b33e36', '2457a1', '22735c', '9b2f4e', '295fb0'][variante]
                    madeira = ['a93426', '258677', 'd37328', '9d3524', '196a76', '297854'][variante]
                bloco('Casario', 0, 4, altura_topo / 2, modulo - 0.008, 8, altura_topo, parede)
                for a in (-1, 1):
                    bloco('Cunhal', a * (modulo / 2 - 0.095), -0.047, altura_topo / 2, 0.18, 0.14,
                        altura_topo, acabamento)
                if minas or paraty:
                    bloco('Pedra', 0, -0.04, 0.24, modulo - 0.22, 0.11, 0.47, '706b62' if minas else '908777')
                    bloco('Cimalha', 0, -0.115, altura_topo - 0.21, modulo, 0.22, 0.12, madeira)
                quantidade_vaos = 2 if largura_lote < 4.65 or (variante == 4 and (not guatape)) else 3
                for j in range(quantidade_vaos):
                    x = (j - (quantidade_vaos - 1) / 2) * modulo * (0.302 if quantidade_vaos == 3 else 0.45)
                    porta_frontal = j == (quantidade_vaos - 1 if variante % 2 else 0)
                    if paraty and variante % 2 == 0:
                        porta_frontal = True
                    if paraty or minas:
                        vao(x, 1.38 if porta_frontal else 1.89, 1.31 if paraty else 1.17,
                            2.76 if porta_frontal else 1.89, acabamento, porta_frontal)
                        if not porta_frontal:
                            for a in (-0.29, 0.29):
                                bloco('Caixilho', x + a, -0.225, 1.89, 0.04, 0.05, 1.88, creme)
                        if minas and sobrado:
                            bloco('Sacada', x, -0.3, 3.54, 1.69, 0.64, 0.17, '827b72')
                            grade(x, -0.59, 4.08, 1.61, 0.93, '222c2b', 10)
                            for a in (-0.77, 0.77):
                                bloco('Ferro', x + a, -0.31, 4.54, 0.045, 0.59, 0.055, escuro)
                    else:
                        vao(x, 1.35 if porta_frontal else 1.93, 1.04,
                            2.7 if porta_frontal else 1.4 if guatape else 1.88, acabamento, porta_frontal)
                    if sobrado:
                        vao(x, 4.85, 1.04, 2.38, acabamento, True)
                    if guatape and (not porta_frontal):
                        for a in (-1, 1):
                            u = x + a * 0.395
                            bloco('Zócalo', u, -0.083, 0.495, 0.776, 0.17, 0.92, acabamento)
                            bloco('Campo', u, -0.18, 0.5, 0.668, 0.058, 0.73, 'f6b849')
                            if variante % 3 == 1:
                                bloco('Casita', u, -0.24, 0.42, 0.39, 0.07, 0.29, creme)
                                bloco('Puerta', u, -0.29, 0.36, 0.11, 0.035, 0.17, madeira)
                                for lado in (-1, 1):
                                    bloco('Tejado', u + lado * 0.124, -0.26, 0.646, 0.326, 0.08, 0.082,
                                        madeira).rotation_euler.y = lado * 0.58
                            elif variante % 3 == 2:
                                for lado in (-1, 1):
                                    bloco('Montaña', u + lado * 0.09, -0.24, 0.47, 0.283, 0.07, 0.283,
                                        madeira).rotation_euler.y = 0.785
                                tubo('Sol', u + 0.15, -0.29, 0.726, 0.077, 0.06,
                                    creme).rotation_euler.x = math.pi / 2
                            else:
                                for k in range(6):
                                    ang = k * math.pi / 3
                                    bloco('Pétala', u + 0.17 * math.cos(ang), -0.239,
                                        0.5 + 0.17 * math.sin(ang), 0.23, 0.07, 0.105,
                                        madeira).rotation_euler.y = -ang
                                tubo('Miolo', u, -0.29, 0.5, 0.094, 0.083, creme).rotation_euler.x = math.pi / 2
                if sobrado and (not minas):
                    bloco('Sacada', 0, -0.43, 3.54, modulo - 0.29, 0.96, 0.16, madeira)
                    grade(0, -0.86, 4.09, modulo - 0.35, 0.92, acabamento, 26)
                    for a in (-1, 1):
                        bloco('Retorno', a * (modulo / 2 - 0.18), -0.44, 4.55, 0.076, 0.85, 0.08, acabamento)
                if olinda and variante % 2:
                    bloco('Platibanda', 0, 0, altura_topo + 0.31, modulo, 0.27, 0.68, parede)
                    for j in range(7):
                        bloco('Friso', -modulo * 0.43 + j * modulo * 0.143, -0.164, altura_topo + 0.32, 0.57,
                            0.083, 0.35, creme)
                    for z in (altura_topo, altura_topo + 0.68):
                        bloco('Cimalha', 0, -0.14, z, modulo, 0.4, 0.14, creme)
                    bloco('Coberta', 0, 4, altura_topo, modulo, 8, 0.13, 'b05232')
                else:
                    telhado(altura_topo)
            # Retornos visíveis nos becos e nas empenas de esquina.
            if not boca and (intervalo > 0.55 or i in (0, opcoes.grade - 1)):
                side = (1 if lado_rua * (centro_passagem - centro) > 0 else -1) if intervalo > 0.55 else lado_rua * (-1 if i == 0 else 1)
                altura_lateral = 3 * andares if valparaiso or sao_paulo else altura_topo
                if valparaiso:
                    for k in range(42):
                        bloco('Chapa lateral', side * (modulo / 2 + 0.006), 0.1 + k * 0.185,
                            altura_lateral / 2, 0.045, 0.055, altura_lateral, parede)
                for andar in range(max(1, int(altura_lateral // 3))):
                    for jn in (1.65, 3.82):
                        if sao_paulo and andar > 0 and (jn < 2):
                            continue
                        zjan = 1.68 + andar * 3
                        bloco('Requadro', side * (modulo / 2 + 0.03), jn, zjan, 0.12, 1.25, 1.47, creme)
                        bloco('Vidro', side * (modulo / 2 + 0.102), jn, zjan, 0.06, 1.11, 1.31, escuro)
                        for a in [-0.21, 0.21]:
                            bloco('Caixilho', side * (modulo / 2 + 0.14), jn + a, zjan, 0.05, 0.048, 1.31, creme)
                        bloco('Caixilho', side * (modulo / 2 + 0.14), jn, zjan, 0.05, 1.14, 0.05, creme)
            altura_frente = 3 * andares if valparaiso or sao_paulo or boca else altura_topo
            if (variante in (1, 2, 4, 5) or valparaiso) and (not sao_paulo):
                xx = (modulo / 2 - 0.185) * (-1 if variante % 2 else 1)
                tubo('Calha vertical', xx, -0.163, altura_frente * 0.5, 0.048, altura_frente,
                    '625e54' if not valparaiso else 'd7d6be')
                for zh in (0.42, altura_frente * 0.61, altura_frente - 0.32):
                    tubo('Ferro', xx, -0.163, zh, 0.063, 0.055, '4a5052')
            if (minas or olinda or paraty or guatape) and variante in (0, 2, 5):
                xx = (modulo / 2 - 0.34) * (-1 if variante % 2 else 1)
                bloco('Ferro arandela', xx, -0.21, 2.83, 0.048, 0.42, 0.05, escuro)
                bloco('Vidro lanterna', xx, -0.39, 2.61, 0.205, 0.208, 0.35, 'e9c688')
                for t0 in (2.41, 2.81):
                    bloco('Ferro tampa', xx, -0.39, t0, 0.26, 0.26, 0.066, escuro)
            if boca and andares > 1 and (variante in (0, 2, 5)):
                for q in (-2.27, 0, 2.27):
                    bloco('Madeira floreira', q, -1.15, 3.82, 0.96, 0.29, 0.23, '874932')
                    if opcoes.verde:
                        for u in (-0.28, 0.28):
                            flora(sorteio_plantas, colecao, (q + u, -1.15, 3.93), 0.42, 'agave')
            espessura = max(0.48, alta - baixa + 0.35)
            bloco('Fundação', 0, 4, -espessura / 2, modulo - 0.007, 8, espessura, '857a70')
            if sao_paulo:
                entradas = [1.94]
            elif boca:
                entradas = [-2.36 if variante in (1, 4) else 0]
            elif valparaiso:
                entradas = [-1.92]
            elif paraty and variante % 2 == 0:
                entradas = [(j - (quantidade_vaos - 1) / 2) * modulo * (0.302 if quantidade_vaos == 3 else 0.45) for j in range(quantidade_vaos)]
            else:
                entradas = [(1 if variante % 2 else -1) * modulo * (0.302 if quantidade_vaos == 3 else 0.225)]
            if sao_paulo and variante in (1, 3) and (andares > 1) and (opcoes.formato > 0.05):
                z = 3 * (andares - 1)
                ext = 0.77 * opcoes.formato
                for parte in list(colecao.desde(anteriores)):
                    if parte.location.x < -0.24 and z + 0.22 < parte.location.z < z + 2.68 and (parte.location.y < frente_casa) and (parte.name.split('.')[0] in ('Guarnição', 'Vidro', 'Montante', 'Divisão', 'Peitoril')):
                        parte.location.y -= ext
                bloco('Casa ala', -1.38, frente_casa - ext / 2, z + 1.43, 2.73, ext + 0.01, 2.82, parede)
                bloco('Laje ala', -1.38, frente_casa - ext / 2 - 0.06, z + 2.935, 2.88, ext + 0.24, 0.15, 'a9a6a0')
            grupo = colecao.desde(anteriores)
            deslocamento = forma(grupo, sorteio_formas, 0, 0, modulo, 0, largura_lote, opcoes.formato)
            deslocamento += recuo
            inicio_degraus = len(colecao.criados)
            for pos in entradas:
                escada_de_acesso(bloco, relevo, centro, largura_lote, modulo, lado_rua, base, pos, recuo)
            for degrau in colecao.desde(inicio_degraus):
                degrau.location.x *= largura_lote / modulo
                degrau.location.y += deslocamento - recuo
                degrau.scale.x *= largura_lote / modulo
                grupo.add(degrau)
            rua_fundos(colecao, opcoes, lado_rua, centro, largura_lote, borda, deslocamento, centro_passagem,
                intervalo, variante, sorteio_plantas)
            for ob in grupo:
                ob.location.x = centro + lado_rua * ob.location.x
                ob.location.y = lado_rua * (borda + recuo + ob.location.y)
                ob.location.z += base
                if lado_rua < 0:
                    ob.rotation_euler.z += math.pi
            bloco_rigido(colecao, grupo, centro, tracado, largura_lote,
                f'{opcoes.preset} {lado_rua} • Lote {i + 1}')
            if opcoes.verde and (not (paraty and variante % 2 == 0)) and (not boca) and (sorteio_tipos.random() < (0.35 if valparaiso else 0.62)):
                px = centro + lado_rua * (largura_lote * 0.4)
                py = lado_rua * (borda - 0.72)
                if (i + int(lado_rua < 0)) % 3 == 0 and (not boca) and (not (paraty and variante % 2 == 0)) and (not valparaiso):
                    flora(sorteio_plantas, colecao, (px, py, 0.15), sorteio_plantas.uniform(3.5, 5.05), 'copa')
                else:
                    xx = centro + lado_rua * (largura_lote * 0.015 if sao_paulo else largura_lote * 0.155)
                    yy = lado_rua * (borda - 0.42 + deslocamento)
                    bloco('Vaso', xx, yy, 0.333, 0.42, 0.39, 0.42, sorteio_tipos.choice(['965136', '80684b',
                        '986d52']))
                    flora(sorteio_plantas, colecao, (xx, yy, 0.54), sorteio_tipos.uniform(0.48, 0.96), 'agave')
    if sao_paulo or valparaiso:
        for j in range(0, opcoes.grade + 1, 3):
            x = (j - 0.5) * modulo
            y = borda - 0.7
            z = 0
            tubo('Poste', x, y, z + 4, 0.11, 8, '8a8881')
            bloco('Cruzeta', x, y, z + 7.6, 0.1, 1.43, 0.12, '6b5a47')
            if j:
                for off in (-0.6, -0.2, 0.2, 0.6):
                    _fio((x - 3 * modulo, y + off, 7.6), (x, y + off, z + 7.6), colecao, 0.61)
