# Cidade Latina

**English:** [README.en.md](README.en.md) · **Español:** [README.es.md](README.es.md)

Addon open source para Blender que gera ruas, bairros e encostas com identidade brasileira e latino-americana: casas geminadas, sobrados, comércio de bairro, postes com fios, calçadas, vegetação, relevo e arquiteturas regionais — sem depender de modelos ou texturas externas.

Versão atual: **1.7.0** · Blender **3.6+** · Autor: **Vagner Silva Santos**

## Regiões

- **Brasil | Interior paulista** — bairro com lotes, garagens, sobrados, comércio local (bar, mercearia, padaria), postes, fios, calçadas e árvores.
- **Brasil | Favela de encosta** — casas em patamares, escadarias, passagens e vegetação em terreno inclinado.
- **Minas Gerais | Ouro Preto**
- **Rio de Janeiro | Paraty**
- **Argentina | La Boca**
- **Brasil | São Paulo**
- **Nordeste | Olinda**
- **Chile | Valparaíso**
- **Colômbia | Guatapé**

Cada região muda paleta, fachadas, coberturas, acessos e detalhes urbanos. A mesma semente reproduz a mesma rua; trocar a semente gera outra variação.

## Instalação

1. Baixe o ZIP do addon (`Cidade_Latina_1.7.zip`) ou compacte a pasta `cidade_latina` em um `.zip`.
2. No Blender, abra **Editar > Preferências > Add-ons > Instalar do disco** (em versões novas: **Instalar**).
3. Selecione o ZIP e ative **Cidade Latina**.
4. Na vista 3D, aperte **N** e abra a aba **Cidade Latina**.

## Como funciona

1. Escolha o **idioma** da interface: português, inglês ou espanhol.
2. Escolha a **região**.
3. Ajuste os controles:
   - **Lotes por lado** (ou casas por nível, na encosta): tamanho da rua/bairro. Valores altos deixam a cena pesada.
   - **Altura das paredes**, **irregularidade** e **variação das plantas baixas**: proporção e variedade das construções.
   - **Comércio (%)** e **incluir sobrados** (interior paulista): mistura de casas e lojas.
   - **Relevo da rua**: curvatura, intensidade da subida, ondulação e inversão da subida; na favela de encosta, também patamares e altura dos patamares.
   - **Vegetação** e **vegetação leve**: árvores, palmeiras e plantas; o modo leve é recomendado para cenas grandes.
   - **Desgaste (%)**: envelhecimento visual de paredes e materiais.
   - **Semente**: número que controla a variação. Mesma semente + mesmos ajustes = mesma rua.
4. Clique em **Gerar ou atualizar rua**.

O resultado vai para a coleção **CidadeLatina**. Gerar de novo substitui as peças geradas anteriormente, sem apagar o resto da sua cena. Objetos que você mover para outra coleção são preservados.

## Dicas de uso

- Comece com poucos lotes (3–6 por lado) para testar região e semente; aumente depois.
- Para exportar para Unity/Unreal/Godot, selecione a coleção gerada e use o exportador FBX/glTF do Blender. Cenas grandes podem precisar de otimização (juntar malhas, reduzir vegetação).
- É um gerador procedural estilizado: ótimo para protótipos, cenários, estudos de composição e base de level design — não substitui modelagem e texturas PBR de produção AAA.

## Estrutura do código

- `cidade_latina/__init__.py` — painel, propriedades e ciclo de geração.
- `cidade_latina/idiomas.py` — interface em português, inglês e espanhol e lista de regiões.
- `cidade_latina/interior.py` — bairro do interior paulista: lotes, comércio, rua e postes.
- `cidade_latina/encosta.py` — favela de encosta: patamares, escadarias e passagens.
- `cidade_latina/fachadas.py` — arquitetura regional das demais regiões.
- `cidade_latina/urbanismo.py` — parcelamento, alinhamento, pavimentação e fios.
- `cidade_latina/relevo.py` — perfis de altitude da rua e do terreno.
- `cidade_latina/recursos.py` — primitivas, materiais PBR procedurais e vegetação.

## Contribuindo

Issues e pull requests são bem-vindos: novas regiões, correções de geometria, melhorias de performance e documentação. Ao propor uma região nova, inclua referências visuais e explique as tipologias (fachada, cobertura, cores, rua) que a definem.

## Licença

GPL-3.0-or-later — veja [LICENSE](LICENSE). Addons de Blender que usam a API Python (`bpy`) são distribuídos sob licença compatível com a GPL.
