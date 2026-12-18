"""Textos da interface e listas persistentes para o seletor do Blender."""

IDIOMAS = [('PT', 'Português', ''), ('EN', 'English', ''), ('ES', 'Español', '')]

TEXTOS = {
    'preset': ('Região', 'Region', 'Región'),
    'grade': ('Lotes por lado', 'Lots per side', 'Lotes por lado'),
    'nivel': ('Casas por nível', 'Houses per level', 'Casas por nivel'),
    'camadas': ('Patamares', 'Terraces', 'Terrazas'),
    'desnivel': ('Altura dos patamares', 'Terrace height', 'Altura de terrazas'),
    'curva': ('Curvatura da rua', 'Street curvature', 'Curvatura de la calle'),
    'leve': ('Vegetação leve', 'Lightweight vegetation', 'Vegetación ligera'),
    'verde': ('Vegetação', 'Vegetation', 'Vegetación'),
    'formato': ('Variação das plantas baixas', 'Floor plan variation', 'Variación de plantas'),
    'lotes': ('Irregularidade dos lotes', 'Lot irregularity', 'Irregularidad de lotes'),
    'desgaste': ('Desgaste (%)', 'Wear (%)', 'Desgaste (%)'),
    'inclinacao': ('Intensidade', 'Slope strength', 'Intensidad'),
    'ondulacao': ('Ondulação', 'Undulation', 'Ondulación'),
    'inverter': ('Inverter subida', 'Reverse slope', 'Invertir pendiente'),
    'sobrados': ('Incluir sobrados', 'Two-story houses', 'Casas de dos plantas'),
    'comercio': ('Comércio (%)', 'Shops (%)', 'Comercios (%)'),
    'altura_max': ('Altura das paredes (m)', 'Wall height (m)', 'Altura de muros (m)'),
    'bagunca': ('Irregularidade', 'Irregularity', 'Irregularidad'),
    'semente': ('Semente', 'Seed', 'Semilla'),
    'relevo': ('Relevo da rua', 'Street elevation', 'Relieve de la calle'),
    'gerar': ('Gerar ou atualizar rua', 'Generate or update street', 'Generar o actualizar calle'),
    'linhas': ('Linhas de relação', 'Relationship Lines', 'Líneas de relación'),
    'aviso': ('Substitui as peças geradas.', 'Replaces generated parts.', 'Sustituye las piezas generadas.'),
    'peso': ('Cena pesada. Use vegetação leve.', 'Large scene. Use lightweight vegetation.', 'Escena pesada. Usa vegetación ligera.'),
    'total': ('{} lotes gerados', '{} lots generated', '{} lotes generados'),
    'casas': ('{} casas', '{} houses', '{} casas'),
    'rua': ('{} lotes | {} m por lado', '{} lots | {} m per side', '{} lotes | {} m por lado'),
}

REGIOES = [
    ('INTERIOR', 'Brasil | Interior paulista', 'Brazil | Inland São Paulo', 'Brasil | Interior paulista'),
    ('MORRO', 'Brasil | Favela de encosta', 'Brazil | Hillside favela', 'Brasil | Favela en ladera'),
    ('MINAS', 'Minas Gerais | Ouro Preto'),
    ('PARATY', 'Rio de Janeiro | Paraty'),
    ('BOCA', 'Argentina | La Boca'),
    ('BRASIL', 'Brasil | São Paulo', 'Brazil | São Paulo', 'Brasil | São Paulo'),
    ('NORDESTE', 'Nordeste | Olinda', 'Northeast Brazil | Olinda', 'Nordeste | Olinda'),
    ('PORTO', 'Chile | Valparaíso'),
    ('ANDINO', 'Colômbia | Guatapé', 'Colombia | Guatapé', 'Colombia | Guatapé'),
]

ROTULOS = {codigo: {chave: nomes[i] for chave, nomes in TEXTOS.items()}
           for i, (codigo, _, _) in enumerate(IDIOMAS)}
OPCOES = {codigo: [(k, nomes[i % len(nomes)], '', indice)
                   for indice, (k, *nomes) in enumerate(REGIOES)]
          for i, (codigo, _, _) in enumerate(IDIOMAS)}


def regioes(props, context):
    return OPCOES[props.idioma]
