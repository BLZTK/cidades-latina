"""Parcelamento, alinhamento das edificações e pavimentação."""

import math
import bpy
import bmesh
import random
from mathutils import Matrix, Vector
from .recursos import _originais, caixa, flora, material_cor, pigmento



def forma(objs, r, x, frente, w, origem, largura, intensidade, interior=False):
    # Perfil de fundo escalonado com recorte central ou lateral.
    sx = largura / w
    sz = 1 + r.uniform(-0.078, 0.09) * intensidade
    perfil = r.choice([(0, 1, 0), (0, 0, 1), (1, 0, 0), (0, 1, 1), (1, 0, 1)])
    delta = r.uniform(1.15, 2.55) * intensidade
    fundo = r.uniform(-0.45, 1.37) * intensidade
    corte = r.uniform(0.12, 0.24) * w
    shift = r.uniform(0, 0.56) * intensidade if not interior else 0
    for ob in sorted(objs, key=lambda o: o.name):
        ox = ob.location.x - x
        oy = ob.location.y - frente
        if ob.type == 'MESH' and oy > 1 and (len(ob.data.vertices) <= 200) and (ob.name.split('.')[0] not in ('Divisa', 'Piso do lote', 'copa', 'agave', 'palmeira')) and intensidade:
            rot = ob.rotation_euler.to_matrix()
            offset = Vector((ox, oy, 0))
            vs = [rot @ v.co + offset for v in ob.data.vertices]
            if vs and max((v.y for v in vs)) > 5.7 and (len(vs) <= 200):
                _originais.add(ob.data)
                ob.data = ob.data.copy()
                bm = bmesh.new()
                bm.from_mesh(ob.data)
                for v in bm.verts:
                    v.co = rot @ v.co + offset
                # Distribuir os cortes nas faces longas, inclusive nas coberturas.
                for plane, normal in [((0, 4.45, 0), (0, 1, 0))] + [((u, 0, 0), (1, 0,
                    0)) for u in (-corte - 0.14, -corte + 0.14, corte - 0.14, corte + 0.14)]:
                    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-05,
                        plane_co=plane, plane_no=normal)
                for v in bm.verts:
                    u = v.co.x
                    factor = perfil[0] if u < -corte else perfil[2] if u > corte else perfil[1]
                    v.co.y += min(1, max(0, (v.co.y - 4.45) / 3.55)) * (fundo - factor * delta)
                    v.co = rot.transposed() @ (v.co - offset)
                bm.normal_update()
                bm.to_mesh(ob.data)
                bm.free()
                ob.data.update()
        ob.location.x = origem + ox * sx
        ob.location.y += shift
        ob.location.z *= sz
        if ob.name.startswith(('agave', 'copa', 'palmeira')):
            continue
        if abs(math.sin(ob.rotation_euler.y)) > 0.99:
            ob.scale.z *= sx
            ob.scale.x *= sz
        elif abs(math.sin(ob.rotation_euler.x)) > 0.96:
            ob.scale.x *= sx
            ob.scale.y *= sz
        else:
            ob.scale.x *= sx
            ob.scale.z *= sz
    return shift
PERFIS = {'BOCA': (0.56, 3.8, 3.15), 'MINAS': (0.37, 1.05, 1.72), 'PORTO': (0.48, 2.65, 2.18),
    'NORDESTE': (0.36, 1.22, 1.72), 'PARATY': (0.115, 0.78, 1.44), 'ANDINO': (0.225, 1.66, 1.91),
    'BRASIL': (0.32, 2.45, 2.47), 'INTERIOR': (0.215, 1.03, 2.25), 'MORRO': (0.38, 0, 0)}


def eixo_urbano(opcoes):
    r = random.Random(opcoes.semente * 553 + 13)
    fase = r.uniform(-0.52, 0.52)
    fator = PERFIS[opcoes.preset][0] * opcoes.curva * r.choice((-1, 1))
    escala = max(16, min(42, PASSOS[opcoes.preset] * opcoes.grade))

    def desvio(x):
        u = x / escala
        if opcoes.preset == 'BOCA':
            a = math.sqrt((u - 0.42 + fase * 0.26) ** 2 + 0.045) - math.sqrt((-0.42 + fase * 0.26) ** 2 + 0.045)
        elif opcoes.preset == 'MINAS':
            # Duas mudanças de direção na subida.
            a = (math.sin(7.6 * u + fase + 0.15) - math.sin(fase + 0.15)) / 7.6 + 0.083 * u
        elif opcoes.preset == 'ANDINO':
            a = 0.64 * (math.hypot(u - 0.68, 0.12) - math.hypot(0.68, 0.12)) + 0.043 * math.sin(8 * u)
        elif opcoes.preset == 'PORTO':
            a = (math.sin(6.42 * u + fase + 1.5) - math.sin(fase + 1.5)) / 6.42 + 0.15 * u
        elif opcoes.preset == 'PARATY':
            a = 0.26 * u + 0.54 * (math.hypot(u - 0.55, 0.07) - math.hypot(0.55, 0.07))
        elif opcoes.preset == 'BRASIL':
            a = (math.sin(5.7 * u + fase + 0.74) - math.sin(fase + 0.74)) / 5.7 + 0.108 * u
        elif opcoes.preset == 'INTERIOR':
            a = 0.94 * (math.hypot(u - 0.31, 0.24) - math.hypot(0.31, 0.24))
        else:
            a = (math.sin(5.2 * u + fase - 1.02) - math.sin(fase - 1.02)) / 5.2
        return escala * fator * a
    return desvio


def parcelas(opcoes, w, lado_rua):
    r = random.Random(opcoes.semente * 991 + lado_rua * 177 + (len(opcoes.preset) if opcoes.preset == 'BOCA' else sum(map(ord, opcoes.preset))))
    n = opcoes.grade
    # Cada lado soma a mesma extensão, sem obrigar alinhamento transversal.
    ordem = list(range(n))
    r.shuffle(ordem)
    giros = set(ordem[:max(1, round(n * (0.36 if opcoes.preset in ('BOCA',
        'PORTO') else 0.21)))]) if n > 1 else set()
    unidade = PERFIS[opcoes.preset]
    ini = -w * 0.5
    limites = [ini] + [ini + k * w + w * r.uniform(-0.19, 0.19) * opcoes.formato for k in range(1,
        n)] + [ini + n * w]
    areas = []
    for i in range(n):
        a, b = limites[i:i + 2]
        acesso = min((b - a) * 0.3, unidade[2] * r.uniform(0.71, 1.14)) * opcoes.formato if i in giros else 0
        if i in giros and opcoes.preset == 'BOCA':
            acesso = min((b - a) * 0.34, acesso * 1.18)
        esq = r.random() < 0.5
        centro = (a + b + (acesso if esq else -acesso)) / 2
        largura = b - a - acesso
        fundo = unidade[1] * (r.uniform(0.62, 1) if i in giros else r.uniform(0.0, 0.43)) * opcoes.formato
        areas.append((centro, largura, fundo, a + acesso / 2 if esq else b - acesso / 2, acesso))
    return areas


def bloco_rigido(colecao, grupo, origem, func, largura_lote, nome, inverter=False):
    # Uma transformação afim comum mantém verticais, pisos e planos das fachadas.
    a = origem - largura_lote * 0.5
    b = origem + largura_lote * 0.5
    inc = (func(b) - func(a)) / largura_lote
    off = func(a) - a * inc
    mat = Matrix.Identity(4)
    i, j = (0, 1) if inverter else (1, 0)
    mat[i][j] = inc
    mat[i][3] = off
    root = bpy.data.objects.new(nome, None)
    colecao.adicionar(root)
    root.empty_display_type = 'PLAIN_AXES'
    root.empty_display_size = 0.13
    root.location[j] = origem
    root.location[i] = off + inc * origem
    rel = Matrix.Translation(-root.location) @ mat
    for ob in grupo:
        ob.parent = root
        ob.matrix_parent_inverse = rel
    return root


def acompanhar_via(colecao, desvio, relevo, encosta=False):
    """Ajusta o espaço público. As casas já foram assentadas lote a lote."""
    transversal, eixo = (0, 1) if encosta else (1, 0)
    altura = relevo.altura
    verticais = ('copa', 'palmeira', 'agave', 'Poste', 'Cruzeta', 'Luminaria', 'Transformador', 'BracoLuz',
        'Vaso', 'Ferro banco')
    for obj in colecao.objects:
        if obj.parent or obj.type == 'EMPTY':
            continue
        if obj.type == 'CURVE':
            for spline in obj.data.splines:
                for ponto in spline.bezier_points:
                    ponto.co.z += altura(ponto.co.x)
                    ponto.co[transversal] += desvio(ponto.co[eixo])
            continue
        if obj.type != 'MESH':
            continue
        origem = obj.location.copy()
        curva = desvio(origem[eixo])
        cota = altura(origem.x)
        obj.location[transversal] += curva
        obj.location.z += cota
        if obj.name.startswith(verticais):
            continue
        malha = obj.data
        matriz = obj.rotation_euler.to_matrix() @ Matrix.Diagonal(obj.scale)
        inversa = matriz.inverted_safe()
        if malha.users > 1:
            malha = malha.copy()
            obj.data = malha
        # Os paralelepípedos já são menores que o intervalo de amostragem.
        if not obj.name.startswith('Calçamento'):
            cortes = bmesh.new()
            cortes.from_mesh(malha)
            cortes.transform(matriz.to_4x4())
            for direcao in sorted({0, eixo}):
                valores = [v.co[direcao] for v in cortes.verts]
                inicio, fim = (min(valores), max(valores))
                if fim - inicio < 0.55:
                    continue
                normal = Vector((1, 0, 0) if direcao == 0 else (0, 1, 0))
                # Cortes nas mesmas coordenadas globais evitam degraus entre
                # uma faixa de asfalto longa e as peças curtas do meio-fio.
                inicio += origem[direcao]
                fim += origem[direcao]
                passo = 0.5
                for indice in range(math.floor(inicio / passo) + 1, math.ceil(fim / passo)):
                    plano = indice * passo - origem[direcao]
                    bmesh.ops.bisect_plane(cortes, geom=cortes.verts[:] + cortes.edges[:] + cortes.faces[:],
                        plane_co=normal * plano, plane_no=normal, dist=1e-05)
            cortes.transform(inversa.to_4x4())
            cortes.to_mesh(malha)
            cortes.free()
        for vertice in malha.vertices:
            ponto = matriz @ vertice.co
            ponto.z += altura(origem.x + ponto.x) - cota
            ponto[transversal] += desvio(origem[eixo] + ponto[eixo]) - curva
            vertice.co = inversa @ ponto
        malha.update()


def escada_de_acesso(bloco, relevo, centro, largura, modulo, lado, piso, posicao, recuo):
    """Liga o patamar horizontal à cota da calçada na posição da porta."""
    x = centro + lado * posicao * largura / modulo
    desnivel = piso - relevo.altura(x) - 0.14
    if desnivel < 0.055:
        return
    quantidade = max(1, math.ceil(desnivel / 0.17))
    profundidade = min(0.27, (0.85 + recuo) / quantidade)
    for indice in range(quantidade):
        altura = desnivel * (1 - indice / quantidade) + 0.22
        bloco('Degrau', posicao, -(indice + 0.5) * profundidade, -desnivel - 0.22 + altura / 2, 1.38,
            profundidade + 0.002, altura, '968f83')


def rua_fundos(colecao, opcoes, lado_rua, centro, largura_lote, borda, recuo, centro_passagem, intervalo, idx,
    sorteio_plantas):

    def piso(x, y, w, d, altura, cor):
        caixa('Piso de acesso', (x, lado_rua * y, altura - 0.105), (w / 2, d / 2, 0.105), pigmento(cor), colecao)
    piso(centro, borda + 6.7, largura_lote + 0.01, 13.5, 0.127, 'ada08b')
    if opcoes.preset not in ('BOCA', 'PORTO'):
        xf = centro + largura_lote * 0.31
        caixa('Muro de fundo', (centro, lado_rua * (borda + 13.29), 0.81), (largura_lote / 2, 0.074, 0.82),
            pigmento('b0a28a'), colecao)
        if opcoes.verde and idx % 3 != 1:
            flora(sorteio_plantas, colecao, (xf, lado_rua * (borda + 12.43), 0.13),
                sorteio_plantas.uniform(3.65, 6.25), 'palmeira' if idx == 3 else 'copa')
    if intervalo > 0.05:
        piso(centro_passagem, borda + 6.7, intervalo + 0.01, 13.5, 0.125, 'a18e73')
        if intervalo > 1.05:
            caixa('Muro do quintal', (centro_passagem, lado_rua * (borda + 10.8), 0.99), (intervalo * 0.5,
                0.09, 0.97), pigmento('a37b54'), colecao)
            if opcoes.verde:
                flora(sorteio_plantas, colecao, (centro_passagem, lado_rua * (borda + 8.76), 0.13),
                    sorteio_plantas.uniform(4.3, 7.4), 'copa')
    if recuo > 1.52 and opcoes.preset in ('BOCA', 'ANDINO', 'BRASIL', 'PORTO'):
        y = lado_rua * (borda + recuo * 0.24)
        x = centro - lado_rua * largura_lote * 0.335
        if opcoes.verde:
            caixa('Canteiro', (x, y, 0.29), (0.37, 0.34, 0.16), pigmento('864d39'), colecao)
            flora(sorteio_plantas, colecao, (x, y, 0.45), 1.15, 'agave')
        if opcoes.preset == 'BOCA':
            x = centro + lado_rua * largura_lote * 0.31
            for u in (-0.42, 0.42):
                caixa('Ferro banco', (x + u, y, 0.34), (0.044, 0.205, 0.21), pigmento('3b3d36'), colecao)
            for k in range(3):
                caixa('Madeira banco', (x, y + lado_rua * (k - 1) * 0.154, 0.58), (0.64, 0.068, 0.036),
                    pigmento('9a512c'), colecao)
PASSOS = {'MORRO': 6.6, 'MINAS': 6.4, 'PARATY': 6.15, 'BOCA': 7.2, 'BRASIL': 6, 'NORDESTE': 5.25,
    'ANDINO': 5.55, 'PORTO': 6.45, 'INTERIOR': 8.5}


def orientar(objetos, x, y, iy, elevacao=0):
    for obj in objetos:
        if not obj.name.startswith(('Estaca_', 'Trapiche_', 'Acesso_')):
            obj.location.z += elevacao
        if iy < 0:
            obj.location.x = 2 * x - obj.location.x
            obj.location.y = 2 * y - obj.location.y
            obj.rotation_euler.z += math.pi


def _fio(a, b, colecao, barriga=0.7):
    curva = bpy.data.curves.new('Fio', 'CURVE')
    curva.dimensions = '3D'
    curva.bevel_depth = 0.02
    spline = curva.splines.new('BEZIER')
    spline.bezier_points.add(2)
    meio = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2 - barriga)
    for ponto, co in zip(spline.bezier_points, [a, meio, b]):
        ponto.co = co
        ponto.handle_left_type = ponto.handle_right_type = 'AUTO'
    obj = bpy.data.objects.new('Fio', curva)
    obj.data.materials.append(material_cor('CL_Fio', (0.05, 0.05, 0.05, 1.0)))
    colecao.adicionar(obj)
