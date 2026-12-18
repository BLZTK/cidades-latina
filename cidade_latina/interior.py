"""Lotes, garagens e equipamentos urbanos do interior paulista."""

import math
import bpy
import random
from .recursos import COR_MADEIRA, COR_METAL, arvore, caixa, cilindro, flora, material_cor, pigmento, texto, vaso_de_planta
from .urbanismo import _fio, bloco_rigido, eixo_urbano, forma, orientar, parcelas



def _poste(rng, x, y, nome, colecao, com_luminaria=True):
    mat_mad = material_cor('CL_Madeira', COR_MADEIRA)
    cilindro(f'Poste_{nome}', (x, y, 3.75), 0.13, 7.5, mat_mad, colecao)
    caixa(f'Cruzeta_{nome}', (x, y, 7.0), (0.06, 1.0, 0.06), mat_mad, colecao)
    caixa(f'Cruzeta2_{nome}', (x, y, 6.55), (0.06, 0.8, 0.06), mat_mad, colecao)
    if rng.random() < 0.35:
        cilindro(f'Transformador_{nome}', (x + 0.45, y, 6.1), 0.38, 1.0, material_cor('CL_Metal', COR_METAL),
            colecao)
    if com_luminaria:
        caixa(f'BracoLuz_{nome}', (x, y - math.copysign(0.85, y), 7.35), (0.05, 0.85, 0.05),
            material_cor('CL_Metal', COR_METAL), colecao)
        caixa(f'Luminaria_{nome}', (x, y - math.copysign(1.65, y), 7.3), (0.28, 0.16, 0.09),
            material_cor('CL_Luminaria', (1.0, 0.9, 0.6, 1.0)), colecao)
    return (x, y, 7.0)


def bairro(props, colecao, relevo):
    """Assenta as casas em patamares e liga as garagens à calçada."""
    r = random.Random(props.semente)

    def tinta(rgb):
        return material_cor('Rua_' + rgb, tuple(((int(rgb[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4))) + (1,))

    def bloco(n, x, y, z, w, d, h, m):
        return caixa(n, (x, y, z), (w / 2, d / 2, h / 2), tinta(m), colecao)

    def tubo(n, x, y, z, raio, h, m):
        return cilindro(n, (x, y, z), raio, h, tinta(m), colecao)

    def grade(x, y, z, w, h, cor, fechada=False):
        if fechada:
            bloco('Chapa', x, y + 0.035, z, w, 0.045, h, cor)
        for sinal in [-1, 1]:
            bloco('Montante', x + sinal * (w / 2 - 0.025), y, z, 0.05, 0.08, h, cor)
        for f in [-0.48, -0.21, 0.22, 0.48]:
            bloco('Travessa', x, y - 0.02, z + h * f, w, 0.06, 0.055, cor)
        if fechada:
            for j in range(14):
                bloco('Friso', x, y - 0.03, z - h * 0.46 + j * h * 0.071, w, 0.045, 0.032, cor)
            return
        n = int(w / 0.135)
        for k in range(1, n):
            bloco('Perfil', x - w / 2 + k * w / n, y, z, 0.028, 0.045, h, cor)

    def janela(x, y, z, w):
        bloco('Requadro', x, y - 0.04, z, w + 0.19, 0.12, 1.42, 'efe9d9')
        bloco('Vidro', x, y - 0.112, z, w, 0.04, 1.22, '33454a')
        for i in (-1, 1):
            bloco('Veneziana', x + i * w * 0.36, y - 0.15, z, w * 0.28, 0.04, 1.22, 'a7b0ab')
            for j in range(12):
                bloco('Aleta', x + i * w * 0.36, y - 0.18, z - 0.55 + j * 0.1, w * 0.28, 0.04, 0.026, 'd5d5c9')
        grade(x, y - 0.23, z, w, 1.26, '464b48')
        bloco('Peitoril', x, y - 0.13, z - 0.72, w + 0.26, 0.32, 0.08, 'e5ddcb')

    def telha(x, y, z, w, d):
        ang = 0.24
        for lado in [-1, 1]:
            for k in range(2):
                yy = y + lado * d * 0.25
                zz = z + d * 0.25 * math.tan(ang)
                if k == 0:
                    obj = bloco('Agua', x, yy, zz, w, d * 0.5 / math.cos(ang), 0.1, 'aa5033')
                    obj.rotation_euler.x = -lado * ang
                else:
                    for j in range(int(w / 0.2)):
                        obj = tubo('Capa', x - w / 2 + 0.1 + j * 0.2, yy, zz + 0.047, 0.053,
                            d * 0.5 / math.cos(ang), 'c87349')
                        obj.rotation_euler.x = math.pi / 2 - lado * ang
        tubo('Cumeeira', x, y, z + d * 0.5 * math.tan(ang) + 0.07, 0.115, w,
            'b65737').rotation_euler.y = math.pi / 2
        for sy in [-1, 1]:
            bloco('Testeira', x, y + sy * d / 2, z - 0.045, w, 0.075, 0.15, '73442e')
    def comercio(x, y):
        modelo = r.randrange(3)
        cor_placa, listra = [('9e3023', 'da9d34'), ('225947', '49825c'), ('25436b', '416e97')][modelo]
        bloco('Arremate superior', x, y - 0.17, 3.83, 8.12, 0.39, 0.06, 'e7dfcb')
        bloco('Barra do toldo', x, y - 1.71, 2.31, 8, 0.055, 0.11, listra)
        bloco('Comercio', x, y - 0.14, 3.25, 8.05, 0.28, 1.1, cor_placa)
        nomes = ['BAR DO NENÊ', 'MERCEARIA SÃO JOSÉ', 'PADARIA CENTRAL']
        texto('Letreiro', nomes[modelo], (x, y - 0.31, 3.28), 0.55, tinta('fff1bf'), colecao)
        for a in (-1, 1):
            bloco('Vao', x + 1.87 * a, y - 0.06, 1.42, 3.42, 0.15, 2.5, '252f30')
            for j in range(8 if a == 1 else 25):
                bloco('Porta de enrolar', x + 1.87 * a, y - 0.16, 2.62 - j * 0.098, 3.39,
                    0.09, 0.084, '88918e')
        bloco('Balcao', x + 1.87, y - 0.33, 0.67, 3, 0.55, 1, 'cfaa68')
        for k in range(20):
            bloco('Toldo', x - 3.8 + k * 0.4, y - 0.96, 2.52, 0.4, 1.53, 0.07,
                listra if k % 2 else 'f7dfb3').rotation_euler.x = 0.21

    passo = 8.5
    tipos = random.Random(props.semente + 745)
    residencias = (0, 1, 2, 3, 5, 6)
    tracado = eixo_urbano(props)
    plantas = {}
    sorteio_formas = random.Random(props.semente * 91)
    for lado in (1, -1):
        lotes = parcelas(props, passo, lado)
        plantas[lado] = lotes
        for i in range(props.grade):
            antes = len(colecao.criados)
            x = i * passo
            cor = r.choice('ded4b8 a3bbad e2b48d c7c8bd f1d897 94bcc5 d4a099 e2dfd1'.split())
            metal = r.choice('e7e6de 455552 6e8481 633f35 344348'.split())
            tipo = tipos.choice(residencias)
            if tipos.random() < props.comercio / 100:
                tipo = 4
            loja = tipo == 4
            alto = tipo in (1, 5) and props.sobrados
            laje = tipo in (1, 3, 4, 5)
            centro, largura_lote, recuo, centro_passagem, intervalo = lotes[i]
            frente = 5.74 + recuo
            frente_casa = frente + (0.15 if loja else 4.8 + r.uniform(-1, 1) * props.bagunca)
            h = 2.96
            bloco('Piso do lote', x, 12.8, 0.085, 8.49, 14.25, 0.17, 'b6afa3')
            bloco('Casa', x, frente_casa + 4, 0.17 + h / 2, 7.88, 8, h, cor)
            for a in (-1, 1):
                bloco('Divisa', x + a * 4.17, 12.8, 1.05, 0.15, 14, 2.1, 'c3baaa')
            if not loja:
                janela(x + 1.49, frente_casa, 1.84, 2.15)
                bloco('Porta', x - 0.75, frente_casa - 0.05, 1.26, 1, 0.09, 2.18, '704635')
                janela(x - 2.64, frente_casa, 1.8, 1.46)
            if laje:
                avanco = 0 if loja else 0.39
                bloco('Laje', x, frente_casa + (8.13 - avanco) / 2, 3.2, 8.13, 8.13 + avanco, 0.16, 'aca69a')
                if alto:
                    bruto = tipo == 5
                    bloco('Ampliação', x, frente_casa + 4.4, 4.59, 7.75, 7.2, 2.62, '975038' if bruto else cor)
                    if bruto:
                        for a in (-3.8, 0, 3.8):
                            bloco('Pilar', x + a, frente_casa + 0.77, 4.59, 0.19, 0.16, 2.62, 'a29786')
                    for a in (-1.98, 1.98):
                        janela(x + a, frente_casa + 0.79, 4.65, 1.87)
                    grade(x, frente_casa - 0.25, 3.79, 7.88, 1.02, metal)
                    bloco('Cobertura', x, frente_casa + 4.16, 5.98, 8.13, 8.15, 0.16, 'b7b2a7')
                z = 6.06 if alto else 3.28
                for a in (-1, 1):
                    bloco('Platibanda', x, frente_casa + 4 + a * 3.89, z + 0.16, 8, 0.13, 0.32, cor)
                if not loja:
                    tubo('Reservatorio', x + 2.45, frente_casa + 2, z + 0.49, 0.72, 0.98, '26598d')
                    tubo('Tampa', x + 2.45, frente_casa + 2, z + 1, 0.81, 0.11, '3474ad')
            else:
                telha(x, frente_casa + 4, 3.15, 8.28, 8.95)
            if loja:
                comercio(x, frente_casa)
            else:
                mh = [1.12, 2.08, 1.64, 2.2, 2, 1.36, 1.85][tipo]
                fundo = tipo in (1, 3, 6)
                for a, w in [(-4, 0.49), (-0.44, 0.34), (0.99, 0.35), (2.7, 3.07)]:
                    altura = mh if w > 1 else 2.39
                    bloco('Muro', x + a, frente, 0.17 + altura / 2, w, 0.19, altura, cor)
                    bloco('Pingadeira', x + a, frente, 0.2 + altura, w + 0.03, 0.25, 0.065, 'e2decf')
                if mh < 1.8:
                    grade(x + 2.7, frente, 0.17 + mh + (2.25 - mh) / 2, 3.04, 2.25 - mh, metal)
                grade(x - 2.18, frente, 1.28, 3.12, 2.2, metal, fundo)
                grade(x + 0.27, frente, 1.28, 1.06, 2.2, metal, fundo)
                bloco('Medidor', x + 1.59, frente - 0.125, 1.42, 0.34, 0.12, 0.52, '757a72')
                bloco('Visor', x + 1.59, frente - 0.195, 1.5, 0.22, 0.04, 0.19, '273436')
                bloco('Correio', x + 2.18, frente - 0.12, 1.16, 0.39, 0.075, 0.08, metal)
                bloco('Numero', x - 0.44, frente - 0.115, 1.88, 0.32, 0.05, 0.19, '204476')
                texto('Endereco', str(100 + i * 10 + int(lado < 0)), (x - 0.44, frente - 0.15, 1.88), 0.14,
                    tinta('ffffff'), colecao)
                if tipo in (0, 1, 3, 5):
                    d = frente_casa - frente
                    for a in [-3.94, -0.44]:
                        bloco('Coluna', x + a, frente + 0.14, 1.4, 0.17, 0.17, 2.6, cor)
                    bloco('Garagem', x - 2.19, frente + d / 2, 2.8, 3.78, d + 0.28, 0.12,
                        'b4b3a9').rotation_euler.x = 0.085
                    for k in range(20):
                        bloco('Onda', x - 3.96 + k * 0.185, frente + d / 2, 2.87, 0.045, d + 0.28, 0.055,
                            'd4cfc3').rotation_euler.x = 0.085
                for a in [1.95, 3.02]:
                    vaso_de_planta(r, x + a, frente + 0.8, f'Jardim{i}', colecao)
            if not loja and tipo in (0, 2, 5) and (props.formato > 0.1):
                avanco = (1.68 + 0.31 * tipo) * props.formato
                # Ala da sala, com janela própria e cobertura independente
                for parte in list(colecao.desde(antes)):
                    if parte.location.x > x + 0.18 and frente_casa - 0.35 < parte.location.y < frente_casa and (parte.location.z < 3.07):
                        parte.location.y -= avanco
                bloco('Casa ala', x + 1.82, frente_casa - avanco / 2, 1.58, 3.37, avanco, 2.82, cor)
                bloco('Laje ala', x + 1.82, frente_casa - avanco / 2 - 0.12, 3.055, 3.55, avanco + 0.32, 0.15,
                    'cbc6b2')
            grupo = colecao.desde(antes)
            forma(grupo, sorteio_formas, x, frente_casa, passo, centro, largura_lote, props.formato, True)
            orientar(grupo, centro, 0, lado)
            baixa, alta = relevo.extremos(centro, largura_lote)
            for parte in grupo:
                parte.location.z += alta + 0.035
            apoio = bloco('Fundação', centro, lado * 12.8, baixa + (alta - baixa) * 0.5 - 0.045,
                largura_lote - 0.01, 14.24, alta - baixa + 0.22, '908777')
            grupo.add(apoio)
            # A soleira é horizontal. A borda da rampa encontra a calçada curva.
            rampa = _acesso(colecao, centro, largura_lote, lado, frente, alta, relevo, tracado)
            grupo.add(rampa)
            bloco_rigido(colecao, grupo, centro, tracado, largura_lote, f'Interior {lado} • Lote {i + 1}')
            if intervalo > 0.1:
                caixa('Passagem', (centro_passagem, lado * 12.5, 0.08), (intervalo / 2, 6.82, 0.08),
                    pigmento('ad9b82'), colecao)
                if props.verde:
                    flora(sorteio_formas, colecao, (centro_passagem, lado * 16.5, 0.17), 5.6, 'palmeira')
    rua_e_postes(props.grade, passo, colecao, r, props.semente, plantas)


def rua_e_postes(grade, passo, colecao, rng, semente, plantas):
    """Pavimento, guias rebaixadas e rede aérea do bairro paulista."""
    ini = -passo * 0.5
    fim = (grade - 1) * passo + passo * 0.5
    comprimento = fim - ini
    centro = (ini + fim) / 2
    mat_asfalto = material_cor('CL_Asfalto', (0.22, 0.22, 0.24, 1.0))
    mat_calcada = material_cor('CL_Calcada', (0.72, 0.7, 0.66, 1.0))
    mat_meiofio = material_cor('CL_MeioFio', (0.85, 0.83, 0.78, 1.0))
    mat_grama = material_cor('CL_Grama', (0.35, 0.62, 0.32, 1.0))
    caixa('Grama', (centro, 0, -0.03), (comprimento / 2 + 10, 26, 0.03), mat_grama, colecao)
    # asfalto
    caixa('Rua', (centro, 0, 0.02), (comprimento / 2 + 8, 3.5, 0.02), mat_asfalto, colecao)
    # calcadas e meio-fio dos dois lados
    for lado in (-1, 1):
        caixa(f'Calcada_{lado}', (centro, lado * 4.6, 0.09), (comprimento / 2 + 8, 1.1, 0.09), mat_calcada,
            colecao)
        caixa(f'MeioFio_{lado}', (centro, lado * 3.55, 0.1), (comprimento / 2 + 8, 0.1, 0.1), mat_meiofio, colecao)
        # juntas da calcada
        for t in range(int(comprimento // 2)):
            caixa(f'JuntaCalcada_{lado}_{t}', (ini + t * 2, lado * 4.6, 0.185), (0.03, 1.1, 0.005),
                material_cor('CL_Junta', (0.55, 0.53, 0.5, 1.0)), colecao)

    for lado in (-1, 1):
        for i in range(grade):
            m = material_cor('CL_Piso' + str(i % 3), [(0.32, 0.31, 0.28, 1), (0.53, 0.46, 0.38, 1), (0.41,
                0.42, 0.41, 1)][i % 3])
            caixa('Passeio', (i * passo, lado * 4.67, 0.195), (passo / 2 - 0.012, 1.02, 0.012), m, colecao)
            if (i + (0 if lado == 1 else 3) + semente) % 7 != 4:
                x = plantas[lado][i][0] - 2.18 * lado * plantas[lado][i][1] / passo
                mesh = bpy.data.meshes.new('Guia')
                mesh.from_pydata([(u, v, w) for u in (-1.59, 1.59) for v, w in [(-0.29, 0), (0.29, 0), (0.29,
                    0.18), (-0.29, 0.014)]], [], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2,
                    3, 7, 6), (3, 0, 4, 7)])
                mesh.materials.append(m)
                obj = bpy.data.objects.new('Guia rebaixada', mesh)
                obj.location = (x, lado * 3.33, 0.03)
                obj.rotation_euler.z = math.pi if lado < 0 else 0
                obj.scale.x = plantas[lado][i][1] / passo
                colecao.adicionar(obj)
    cilindro('Bueiro', (ini + 6, 2.7, 0.05), 0.45, 0.04, material_cor('CL_Metal', COR_METAL), colecao)
    # A rede aérea ocupa só uma calçada e acompanha a cota dos postes.
    topos = [_poste(rng, ini + i * passo, 4.9, f"Norte_{i}", colecao)
             for i in range(0, grade + 1, 3)]
    for a, b in zip(topos, topos[1:]):
        for dy in (-.9, -.45, 0, .45, .9):
            _fio((a[0], a[1]+dy, a[2]), (b[0], b[1]+dy, b[2]),
                 colecao, barriga=rng.uniform(.5, 1))

    for lado in (-1, 1):
        for i, (centro, largura, *_) in enumerate(plantas[lado]):
            if (i + lado) % 3:
                continue
            tx = centro + largura * .345 * lado
            arvore(rng, tx, lado * 3.95, f"Calcada{lado}_{i}", colecao, altura=rng.uniform(4.2, 5.4))
            terra = material_cor("CL_Terra", (.4, .28, .18, 1))
            caixa("Canteiro", (tx, lado * 3.95, .2), (.55, .55, .05), terra, colecao)



def _acesso(colecao, centro, largura, lado, frente, alta, relevo, tracado):
    inicio = centro - largura / 2
    fim = centro + largura / 2
    segmentos = math.ceil(largura / .25)
    vertices, faces = [], []
    for i in range(segmentos + 1):
        t = i / segmentos
        x = inicio + t * largura
        corda = (1 - t) * tracado(inicio) + t * tracado(fim)
        y = lado * 4.92 + tracado(x) - corda
        vertices.append((x, y, relevo.altura(x) + .209))
        vertices.append((x, lado * frente, alta + .212))
        if i:
            j = 2*i
            face = (j-2, j, j+1, j-1)
            faces.append(face if lado > 0 else face[::-1])
    malha = bpy.data.meshes.new("Entrada")
    malha.from_pydata(vertices, [], faces)
    malha.materials.append(pigmento("b6afa3"))
    acesso = bpy.data.objects.new("Entrada", malha)
    colecao.adicionar(acesso)
    return acesso
