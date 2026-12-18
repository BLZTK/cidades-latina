"""Cidade Latina — painel e ciclo de geração no Blender."""

bl_info = {
    "name": "Cidade Latina",
    "author": "Vagner Silva Santos",
    "version": (1, 7, 0),
    "blender": (3, 6, 0),
    "location": "View3D > Sidebar (N) > Cidade Latina",
    "description": "Gera quarteiroes com cara de cidade brasileira/latino-americana",
    "category": "Add Mesh",
}

import bpy
from bpy.types import Operator, Panel, PropertyGroup
from bpy.props import EnumProperty, FloatProperty, IntProperty
from . import recursos
from .idiomas import IDIOMAS, ROTULOS, regioes
from .urbanismo import PASSOS, acompanhar_via, eixo_urbano
from .encosta import encosta
from .interior import bairro
from .fachadas import regiao
from .relevo import Relevo



class CidadeLatinaProps(PropertyGroup):
    curva: FloatProperty(name='Curvatura da rua', default=1.0, min=0, max=2)
    leve: bpy.props.BoolProperty(name='Vegetação leve', default=True)
    verde: bpy.props.BoolProperty(name='Vegetação', default=True)
    formato: FloatProperty(name='Variação das plantas', default=0.84, min=0, max=1)
    camadas: IntProperty(name='Patamares', default=3, min=2, max=12)
    desgaste: IntProperty(name='Desgaste (%)', min=0, max=100, default=65)
    inclinacao: FloatProperty(name='Intensidade', default=1.0, min=0, max=2.5)
    ondulacao: FloatProperty(name='Ondulação', default=1.0, min=0, max=2.5)
    inverter: bpy.props.BoolProperty(name='Inverter subida', default=False)
    desnivel: FloatProperty(name='Altura dos patamares', default=1, min=0, max=2)
    sobrados: bpy.props.BoolProperty(name='Incluir sobrados', default=True)
    grade: IntProperty(name='Lotes por lado', default=3, min=1, max=100, soft_max=30)
    altura_max: FloatProperty(name='Altura das paredes (m)', default=14.0, min=3.0, max=60.0)
    bagunca: FloatProperty(name='Irregularidade', default=0.4, min=0.0, max=1.0)
    semente: IntProperty(name='Semente', default=42)
    idioma: EnumProperty(name='Idioma / Language', items=IDIOMAS, default='PT')
    preset: EnumProperty(name='Região', items=regioes, default=0)
    comercio: IntProperty(name='Comércio (%)', default=16, min=0, max=100)


def quantidade(props):
    return props.grade * (props.camadas if props.preset == 'MORRO' else 2)


def limpar(col, parcial=False):
    remover, geometrias = ([], set())
    for obj in list(col.objects):
        if not parcial and (not obj.get('cl09')):
            continue
        if len(obj.users_collection) > 1:
            col.objects.unlink(obj)
            continue
        remover.append(obj)
        if obj.data:
            geometrias.add(obj.data)
    if remover:
        bpy.data.batch_remove(ids=remover)
    sobras = [g for g in geometrias if not g.users]
    if sobras:
        bpy.data.batch_remove(ids=sobras)
    if col.objects or col.children:
        del col['cl09']
        col.name = 'CidadeLatina - preservados'
    else:
        bpy.data.collections.remove(col)


class CIDADE_OT_gerar(Operator):

    @classmethod
    def poll(cls, context):
        return context.mode == 'OBJECT'
    bl_idname = 'cidade_latina.gerar'
    bl_label = 'Gerar ou atualizar rua'
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        props = context.scene.cidade_latina
        anterior = next((c for c in context.scene.collection.children if c.get('cl09')), None)
        colecao = bpy.data.collections.new('CidadeLatina')
        colecao['cl09'] = True
        context.scene.collection.children.link(colecao)
        recursos.iniciar(props)
        try:
            self.construir(props, recursos.Construcao(colecao))
        except Exception:
            recursos.descartar_referencias(colecao)
            limpar(colecao, parcial=True)
            raise
        finally:
            recursos.finalizar()
        for obj in colecao.objects:
            obj['cl09'] = True
        if anterior:
            limpar(anterior)
        colecao.name = 'CidadeLatina'
        self.report({'INFO'}, ROTULOS[props.idioma]['total'].format(quantidade(props)))
        return {'FINISHED'}

    def construir(self, props, colecao):
        relevo = Relevo(props)
        gerador = {'MORRO': encosta, 'INTERIOR': bairro}.get(props.preset, regiao)
        gerador(props, colecao, relevo)
        acompanhar_via(colecao, eixo_urbano(props), relevo, props.preset == 'MORRO')


class CIDADE_PT_painel(Panel):
    bl_label = 'Cidade Latina'
    bl_idname = 'CIDADE_PT_painel'
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'Cidade Latina'

    def draw(self, context):
        props = context.scene.cidade_latina
        layout = self.layout

        t = ROTULOS[props.idioma]
        morro = props.preset == 'MORRO'

        def campo(nome, rotulo=None, painel=layout):
            painel.prop(props, nome, text=t[rotulo or nome], translate=False)

        layout.prop(props, 'idioma', text='Idioma / Language', translate=False)
        layout.prop(context.space_data.overlay, 'show_relationship_lines',
                    text=t['linhas'], toggle=True, translate=False)
        campo('preset')
        campo('grade', 'nivel' if morro else 'grade')
        if props.preset == 'INTERIOR':
            campo('sobrados')
            campo('comercio')
        else:
            campo('altura_max')
        if props.preset in ('BRASIL', 'INTERIOR'):
            campo('bagunca')

        terreno = layout.box()
        terreno.label(text=t['relevo'], translate=False)
        for nome in ('curva', 'inclinacao', 'ondulacao', 'inverter'):
            campo(nome, painel=terreno)
        if morro:
            campo('desnivel', painel=terreno)
            campo('camadas')
        campo('formato', 'lotes' if morro else 'formato')
        campo('verde')
        if props.verde:
            campo('leve')
        campo('desgaste')
        campo('semente')

        total = quantidade(props)
        metros = props.grade * PASSOS[props.preset]
        resumo = t['casas'].format(total) if morro else t['rua'].format(total, f'{metros:g}')
        layout.label(text=resumo)
        if total > 50:
            layout.label(text=t['peso'], icon='INFO')
        layout.operator('cidade_latina.gerar', text=t['gerar'], icon='HOME', translate=False)
        layout.label(text=t['aviso'], translate=False)


classes = (CidadeLatinaProps, CIDADE_OT_gerar, CIDADE_PT_painel)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)
    bpy.types.Scene.cidade_latina = bpy.props.PointerProperty(type=CidadeLatinaProps)


def unregister():
    del bpy.types.Scene.cidade_latina
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
if __name__ == '__main__':
    register()
