"""Primitivas, materiais e vegetação compartilhados durante uma geração."""

import math
import bpy
import bmesh
import random
from mathutils import Vector


COR_MADEIRA = (0.45, 0.3, 0.18, 1.0)
COR_METAL = (0.65, 0.65, 0.68, 1.0)


def material_cor(nome, cor):
    nome = 'CL09_' + nome
    mat = bpy.data.materials.get(nome)
    if mat is None:
        mat = bpy.data.materials.new(nome)
        mat.diffuse_color = cor
        mat.use_nodes = True
        bsdf = next((n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'))
        bsdf.inputs['Base Color'].default_value = cor
        bsdf.inputs['Roughness'].default_value = 0.75
        # textura procedural: variacao de cor + relevo, pra parede nao
        # ser plastico liso de maquete
        nos = mat.node_tree.nodes
        links = mat.node_tree.links
        ruido = nos.new('ShaderNodeTexNoise')
        ruido.inputs['Scale'].default_value = 6.0
        ruido.inputs['Detail'].default_value = 4.0
        rampa = nos.new('ShaderNodeValToRGB')
        rampa.color_ramp.elements[0].position = 0.35
        rampa.color_ramp.elements[0].color = (cor[0] * 0.88, cor[1] * 0.88, cor[2] * 0.88, 1.0)
        rampa.color_ramp.elements[1].position = 0.75
        rampa.color_ramp.elements[1].color = (min(cor[0] * 1.06, 1.0), min(cor[1] * 1.06, 1.0),
            min(cor[2] * 1.06, 1.0), 1.0)
        relevo = nos.new('ShaderNodeBump')
        relevo.inputs['Strength'].default_value = 0.25
        relevo.inputs['Distance'].default_value = 0.03
        links.new(ruido.outputs['Fac'], rampa.inputs['Fac'])
        links.new(rampa.outputs['Color'], bsdf.inputs['Base Color'])
        links.new(ruido.outputs['Fac'], relevo.inputs['Height'])
        links.new(relevo.outputs['Normal'], bsdf.inputs['Normal'])
        if nome.endswith(('CL_JanelaAcesa', 'CL_Luminaria')):
            socket = 'Emission Color' if 'Emission Color' in bsdf.inputs else 'Emission'
            bsdf.inputs[socket].default_value = cor
            bsdf.inputs['Emission Strength'].default_value = 1.5
    return mat


def acabamento_pbr(nome, original):
    n = nome.lower()

    def tem(*termos):
        return any((t in n for t in termos))
    if tem('vidro', 'vitrine'):
        tipo = 'Vidro'
    elif tem('chapa', 'zinco', 'portão', 'portao', 'grade', 'lâmina', 'metálic', 'medidor', 'perfil',
        'cruzeta', 'friso', 'portão', 'metal', 'travessa', 'balaustre', 'montante', 'ferro', 'portão',
        'enrolar', 'guarda', 'canelada', 'calha'):
        tipo = 'Esmalte'
    elif tem('pilar', 'platibanda', 'laje', 'cimento', 'concreto', 'guia', 'passeio', 'muro', 'calcada',
        'calçada', 'rampa', 'piso', 'degrau', 'fundação', 'poste', 'pedra', 'soleira'):
        tipo = 'Cimento'
    elif n in ('via', 'rua'):
        tipo = 'Asfalto'
    elif tem('telha', 'cumeeira', 'capa', 'água de barro', 'testeira barro'):
        tipo = 'Terracota'
    elif tem('painel', 'almofada', 'veneziana', 'caixilho', 'janela', 'beiral', 'cachorro', 'porta',
        'madeira', 'folha', 'guarnição', 'verga', 'sacada', 'peitoril', 'testeira', 'aleta', 'cunhal',
        'requadro', 'sarraf'):
        tipo = 'Madeira'
    elif tem('ampliação', 'amplia') and original.name.endswith(('a75035', '975038')):
        tipo = 'Tijolo'
    elif tem('térreo', 'casario', 'casa', 'ampliação', 'fachada', 'parede', 'sobrado', 'pano', 'conventillo'):
        tipo = 'Reboco'
    else:
        return original
    key = (tipo, original.name, _uso)
    if key in _acabamentos:
        return _acabamentos[key]
    idmat = 'CL12 • ' + tipo + ' • ' + original.name.replace('CL09_', '')[-25:] + ' ' + str(_uso)
    m = bpy.data.materials.get(idmat)
    if m:
        _acabamentos[key] = m
        return m
    m = bpy.data.materials.new(idmat)
    _acabamentos[key] = m
    m.use_nodes = True
    c = tuple(original.diffuse_color[:3])
    if tipo == 'Vidro':
        c = (0.042, 0.088, 0.116)
    m.diffuse_color = (*c, 1)
    tree = m.node_tree
    tree.nodes.clear()

    def node(tipo, x, y, nome):
        t = tree.nodes.new('ShaderNode' + tipo)
        t.location = (x, y)
        t.label = nome
        return t

    def link(a, saida, b, entrada):
        tree.links.new(a.outputs[saida], b.inputs[entrada])

    def ramp(x, y, label, src, out, a, b, lo, hi):
        t = node('ValToRGB', x, y, label)
        for e, pos, cor in zip(t.color_ramp.elements, (lo, hi), (a, b)):
            e.position = pos
            e.color = (*cor, 1)
        link(src, out, t, 0)
        return t
    # Frequências em metros no espaço local; escala aplicada na criação das malhas.
    rug, metal, escala, micro, dist, contraste = {'Reboco': (0.83, 0, 1.45, 108, 0.0038, 0.36),
        'Cimento': (0.88, 0, 2.8, 69, 0.005, 0.43), 'Asfalto': (0.89, 0, 1.7, 93, 0.009, 0.34),
        'Esmalte': (0.36, 0.52, 4, 64, 0.00065, 0.25), 'Terracota': (0.75, 0, 7, 65, 0.002, 0.34),
        'Tijolo': (0.84, 0, 6, 81, 0.004, 0.37), 'Vidro': (0.11, 0.18, 2, 36, 4e-05, 0.11), 'Madeira': (0.54,
        0, 2.8, 15, 0.0016, 0.32)}[tipo]
    uso = _uso / 100
    tc = node('TexCoord', -1300, 170, 'Coordenadas locais')
    vec = node('VectorMath', -1090, 160, 'Direção do veio' if tipo == 'Madeira' else 'Escala física')
    vec.operation = 'MULTIPLY'
    vec.inputs[1].default_value = (11, 8, 0.7) if tipo == 'Madeira' else (1, 1, 1)
    link(tc, 'Object', vec, 0)
    obj = node('ObjectInfo', -1300, -180, 'Variação por peça')

    def noise(x, y, label, freq, detail):
        t = node('TexNoise', x, y, label)
        t.noise_dimensions = '4D'
        t.inputs['Scale'].default_value = freq
        t.inputs['Detail'].default_value = detail
        t.inputs['Roughness'].default_value = 0.68
        link(vec, 0, t, 'Vector')
        link(obj, 'Random', t, 'W')
        return t
    macro = noise(-840, 480, 'Manchas e pigmento', escala, 5)
    fino = noise(-840, -40, 'Microtextura', micro, 3)
    u = contraste * (0.38 + uso)
    pigmento = ramp(-560, 480, 'Variação de cor', macro, 'Fac', tuple((a * (1 - u) for a in c)), tuple((min(1,
        a * (1 + u * 0.55)) for a in c)), 0.31, 0.69)
    t = ramp(-530, -50, 'Poros e reflexos', fino, 'Fac', (max(0.04, rug - 0.17),) * 3, (min(0.98, rug + 0.13),
        ) * 3, 0.28, 0.73)
    bump = node('Bump', 140, -300, 'Relevo fino')
    bump.inputs['Strength'].default_value = 0.48
    bump.inputs['Distance'].default_value = dist
    link(fino, 'Fac', bump, 'Height')
    bs = node('BsdfPrincipled', 430, 320, tipo)
    bs.inputs['Metallic'].default_value = metal
    link(t, 'Color', bs, 'Roughness')
    link(bump, 0, bs, 'Normal')
    if tipo in ('Reboco', 'Cimento', 'Tijolo'):
        sep = node('SeparateXYZ', -840, 840, 'Altura da peça')
        link(tc, 'Generated', sep, 0)
        mult = node('Math', -580, 850, 'Escorrimento')
        mult.operation = 'MULTIPLY'
        mult.inputs[1].default_value = 0.36
        link(macro, 'Fac', mult, 0)
        add = node('Math', -380, 850, 'Faixa junto ao chão')
        add.operation = 'ADD'
        link(sep, 2, add, 0)
        link(mult, 0, add, 1)
        mask = ramp(-160, 830, 'Pátina', add, 0, (0.84 * uso,) * 3, (0,) * 3, 0.17, 0.41)
        mix = node('MixRGB', 140, 550, 'Umidade e poeira')
        mix.inputs[2].default_value = tuple((a * 0.29 for a in c)) + (1,)
        link(mask, 0, mix, 0)
        link(pigmento, 0, mix, 1)
        link(mix, 0, bs, 'Base Color')
    else:
        link(pigmento, 0, bs, 'Base Color')
    if tipo == 'Tijolo':
        xyz = node('SeparateXYZ', -1110, -540, 'Eixos da parede')
        link(tc, 'Object', xyz, 0)
        soma = node('Math', -910, -600, 'Continuidade nas quinas')
        soma.operation = 'ADD'
        link(xyz, 0, soma, 0)
        link(xyz, 1, soma, 1)
        uv = node('CombineXYZ', -705, -650, 'Projeção vertical')
        link(soma, 0, uv, 0)
        link(xyz, 2, uv, 1)
        brick = node('TexBrick', -480, -620, 'Alvenaria cerâmica')
        link(uv, 0, brick, 'Vector')
        brick.inputs['Scale'].default_value = 1
        brick.inputs['Brick Width'].default_value = 0.39
        brick.inputs['Row Height'].default_value = 0.195
        brick.inputs['Mortar Size'].default_value = 0.006
        brick.inputs['Mortar Smooth'].default_value = 0.66
        brick.inputs['Color1'].default_value = (0.52, 0.155, 0.068, 1)
        brick.inputs['Color2'].default_value = (0.24, 0.055, 0.023, 1)
        brick.inputs['Mortar'].default_value = (0.39, 0.31, 0.25, 1)
        sujo = node('MixRGB', 30, -790, 'Textura da queima')
        sujo.blend_type = 'MULTIPLY'
        sujo.inputs[0].default_value = 0.53
        link(brick, 'Color', sujo, 1)
        link(macro, 'Fac', sujo, 2)
        link(sujo, 0, mix, 1)
        junta = node('Bump', 410, -430, 'Juntas rebaixadas')
        junta.invert = True
        junta.inputs['Strength'].default_value = 0.75
        junta.inputs['Distance'].default_value = 0.008
        link(brick, 'Fac', junta, 'Height')
        link(bump, 0, junta, 'Normal')
        link(junta, 0, bs, 'Normal')
    output = node('OutputMaterial', 750, 320, 'Superfície')
    link(bs, 0, output, 0)
    return m
_uso = 65
_acabamentos = {}
_malhas = {}


def primitiva(nome, loc, escala, mat, colecao, tipo):
    mat = acabamento_pbr(nome, mat)
    chave = (tipo, escala, mat.name)
    mesh = _malhas.get(chave)
    if mesh is None:
        mesh = bpy.data.meshes.new(nome)
        bm = bmesh.new()
        if tipo == 'cubo':
            bmesh.ops.create_cube(bm, size=2)
        elif tipo == 'bola':
            bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1)
            for face in bm.faces:
                face.smooth = True
        else:
            bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=1,
                radius2=0 if tipo == 'folha' else 1, depth=2)
        bmesh.ops.scale(bm, vec=escala, verts=bm.verts[:])
        bm.to_mesh(mesh)
        bm.free()
        mesh.materials.append(mat)
        _malhas[chave] = mesh
    obj = bpy.data.objects.new(nome, mesh)
    obj.location = loc
    colecao.adicionar(obj)
    return obj


def caixa(nome, loc, escala, mat, colecao):
    return primitiva(nome, loc, escala, mat, colecao, 'cubo')


def cilindro(nome, loc, raio, altura, mat, colecao):
    return primitiva(nome, loc, (raio, raio, altura / 2), mat, colecao, 'cilindro')


def texto(nome, corpo, loc, tamanho, mat, colecao):
    fonte = bpy.data.curves.new(nome, 'FONT')
    fonte.body = corpo
    fonte.align_x = fonte.align_y = 'CENTER'
    fonte.size = tamanho
    fonte.extrude = 0.006
    fonte.materials.append(mat)
    obj = bpy.data.objects.new(nome, fonte)
    obj.location = loc
    obj.rotation_euler.x = math.pi / 2
    colecao.adicionar(obj)


def pigmento(hexcode):
    return material_cor('Local_' + hexcode, tuple(((int(hexcode[k:k + 2], 16) / 255) ** 2.2 for k in (0, 2,
        4))) + (1,))


def malha(nome, vs, fs, cores, ids, col, origem):
    m = bpy.data.meshes.new(nome)
    m.from_pydata(vs, [], fs)
    for ix, cor in enumerate(cores):
        mat = pigmento(cor)
        if nome in ('copa', 'palmeira', 'agave'):
            if ix == 0:
                mat = acabamento_pbr('Madeira', mat)
            else:
                # Luz transmitida pelo limbo da folha.
                ident = 'CL14 folhagem ' + cor
                leaf = bpy.data.materials.get(ident)
                if not leaf:
                    leaf = mat.copy()
                    leaf.name = ident
                    nodes = leaf.node_tree.nodes
                    links = leaf.node_tree.links
                    out = next((n for n in nodes if n.type == 'OUTPUT_MATERIAL'))
                    base = next((n for n in nodes if n.type == 'BSDF_PRINCIPLED'))
                    mix = nodes.new('ShaderNodeMixShader')
                    trans = nodes.new('ShaderNodeBsdfTranslucent')
                    trans.inputs[0].default_value = tuple(mat.diffuse_color)
                    mix.inputs[0].default_value = 0.24
                    links.new(base.outputs[0], mix.inputs[1])
                    links.new(trans.outputs[0], mix.inputs[2])
                    links.new(mix.outputs[0], out.inputs[0])
                    mix.location = (500, 0)
                    out.location = (740, 0)
                    trans.location = (245, -420)
                mat = leaf
        m.materials.append(mat)
    m.polygons.foreach_set('material_index', ids)
    m.update()
    ob = bpy.data.objects.new(nome, m)
    ob.location = origem
    col.adicionar(ob)
    return ob


def flora(r, col, pos, h, modo='copa'):
    seed = r.randrange(1000000)
    if not _verde:
        return
    key = (modo, seed % 5)
    if key in _plantas:
        ob = bpy.data.objects.new(modo, _plantas[key])
        col.adicionar(ob)
        ob.location = pos
    else:
        g = random.Random(seed % 5 + 58)
        vs = []
        fs = []
        ids = []
        V = Vector
        up = V((0, 0, 1))

        def face(f, i):
            fs.append(f)
            ids.append(i)

        def eixo(a):
            return V((math.cos(a), math.sin(a), 0))

        def ramo(a, b, r1, r2):
            v = (b - a).normalized()
            u = v.orthogonal().normalized()
            w = v.cross(u)
            a = a - v * r1 * 0.51
            b = b + v * r2 * 0.47
            off = len(vs)
            for pt, rad in ((a, r1), (b, r2)):
                for j in range(6):
                    ang = j * math.pi / 3
                    vs.append(pt + rad * (u * math.cos(ang) + w * math.sin(ang)))
            for j in range(6):
                k = (j + 1) % 6
                face((off + j, off + k, off + k + 6, off + j + 6), 0)

        def folha(a, v, larg, curva, cor):
            lateral = v.cross(up).normalized()
            off = len(vs)
            vs.append(a)
            for t in (0.28, 0.64):
                mid = a + t * v + up * curva * math.sin(t * math.pi)
                vs.extend((mid - lateral * larg, mid + up * larg * 0.35, mid + lateral * larg))
            vs.append(a + v)
            for f in ((0, 1, 2), (0, 2, 3), (1, 4, 5, 2), (2, 5, 6, 3), (4, 7, 5), (5, 7, 6)):
                face(tuple((off + j for j in f)), cor)
        if modo == 'copa':
            last = V((0, 0, 0))
            for j in range(5):
                end = V((0.013 * math.sin(j), 0.009 * j, 0.113 * (j + 1)))
                ramo(last, end, 0.032 - j * 0.003, 0.029 - j * 0.003)
                last = end

            def brotar(a, v, n):
                end = a + v
                ramo(a, end, 0.0038 * n, 0.0029 * n)
                if n > 1:
                    for k in range(3):
                        d = (v.normalized() + eixo(g.random() * 6.283) * 1.42 + up * g.uniform(-0.38,
                            0.59)).normalized()
                        brotar(end, d * g.uniform(0.62, 0.83) * v.length, n - 1)
                else:
                    for k in range(11 if _leve else 16):
                        d = eixo(k * 2.4 + g.random()) * g.uniform(0.033, 0.076) + up * g.uniform(-0.04, 0.047)
                        folha(a + v * g.random(), d * (1.46 if _leve else 1), g.uniform(0.012,
                            0.021) * (1.4 if _leve else 1), 0.01, g.choice((1, 2, 2, 3, 4)))
            for j in range(10):
                brotar(last - up * (j % 3) * 0.048, eixo(j * 2.4) * g.uniform(0.075,
                    0.2) + up * g.uniform(0.086, 0.27), 3 if _leve else 4)
        elif modo == 'palmeira':
            last = V((0, 0, 0))
            for j in range(14):
                end = V((0.05 * (j / 14) ** 2, 0, 0.055 * (j + 1)))
                ramo(last, end, 0.024, 0.021)
                last = end
            for j in range(13 if _leve else 17):
                d = eixo(j * 2.4)
                a = last
                s = d.cross(up)
                for k in range(1, 18):
                    t = k / 17
                    b = last + d * t * 0.345 + up * (0.48 * t - (0.31 + 0.019 * j) * t * t)
                    ramo(a, b, 0.003, 0.002)
                    for sign in (-1, 1):
                        folha(b, s * sign * (0.025 + 0.084 * math.sin(math.pi * t)) + d * 0.041 - up * 0.056,
                            0.009, 0.023, g.randint(1, 4))
                    a = b
        else:
            for j in range(22):
                d = eixo(j * 2.4)
                folha(d * 0.033, d * g.uniform(0.13, 0.56) + up * g.uniform(0.16, 0.92), g.uniform(0.038,
                    0.091), 0.17, g.randint(1, 4))
        ob = malha(modo, vs, fs, ['654731', '234423', '37652c', '628f39', '95ad49'], ids, col, pos)
        _plantas[key] = ob.data
    if modo == 'copa':
        ob.scale = (h * (0.85 + seed % 13 / 41), h * (0.87 + seed % 9 / 39), h)
    else:
        ob.scale = (h, h, h)
    ob.rotation_euler.z = seed % 360 * 0.017453
    return ob
_plantas = {}
_originais = set()
_verde = True
_leve = True


def arvore(rng, x, y, nome, colecao, altura=4.5):
    flora(rng, colecao, (x, y, 0.19), altura, 'copa')


def palmeira(rng, x, y, nome, colecao):
    flora(rng, colecao, (x, y, 0.18), rng.uniform(5, 7), 'palmeira')


def vaso_de_planta(rng, x, y, nome, colecao, base=0):
    if not _verde:
        rng.uniform(0.52, 0.95)
        rng.randrange(1000000)
        return
    cilindro('Vaso', (x, y, base + 0.36), 0.21, 0.38, pigmento('a85637'), colecao)
    cilindro('Borda', (x, y, base + 0.53), 0.238, 0.068, pigmento('b56943'), colecao)
    cilindro('Terra', (x, y, base + 0.57), 0.19, 0.018, pigmento('422719'), colecao)
    flora(rng, colecao, (x, y, base + 0.58), rng.uniform(0.52, 0.95), 'agave')


def iniciar(opcoes):
    global _uso, _verde, _leve
    _uso = opcoes.desgaste
    _verde = opcoes.verde
    _leve = opcoes.leve
    finalizar()


def vegetacao_ativa():
    return _verde


def descartar_referencias(colecao):
    _originais.difference_update((obj.data for obj in colecao.objects))


def finalizar():
    _plantas.clear()
    _malhas.clear()
    _acabamentos.clear()
    sobras = [m for m in _originais if m and (not m.users)]
    if sobras:
        bpy.data.batch_remove(ids=sobras)
    _originais.clear()


class Construcao:
    "Registra as peças na ordem de criação para agrupar cada lote."
    def __init__(self, colecao):
        self.colecao = colecao
        self.objects = colecao.objects
        self.criados = []

    def adicionar(self, objeto):
        self.objects.link(objeto)
        self.criados.append(objeto)

    def desde(self, inicio):
        return set(self.criados[inicio:])
