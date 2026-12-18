# Cidade Latina

**Português:** [README.md](README.md) · **English:** [README.en.md](README.en.md)

Addon open source para Blender que genera calles, barrios y laderas con identidad brasileña y latinoamericana: casas adosadas, casas de dos plantas, comercio de barrio, postes con cables, aceras, vegetación, relieve y arquitecturas regionales — sin depender de modelos ni texturas externas.

Versión actual: **1.7.0** · Blender **3.6+** · Autor: **Vagner Silva Santos**

## Regiones

- **Brasil | Interior paulista** — barrio con lotes, garajes, casas de dos plantas, comercio local (bar, almacén, panadería), postes, cables, aceras y árboles.
- **Brasil | Favela en ladera** — casas en terrazas, escalinatas, pasajes y vegetación en terreno inclinado.
- **Minas Gerais | Ouro Preto**
- **Río de Janeiro | Paraty**
- **Argentina | La Boca**
- **Brasil | São Paulo**
- **Nordeste | Olinda**
- **Chile | Valparaíso**
- **Colombia | Guatapé**

Cada región cambia la paleta, las fachadas, los techos, los accesos y los detalles urbanos. La misma semilla reproduce la misma calle; cambiar la semilla genera otra variación.

## Instalación

1. Descarga el ZIP del addon (`Cidade_Latina_1.7.zip`) o comprime la carpeta `cidade_latina` en un `.zip`.
2. En Blender, abre **Editar > Preferencias > Add-ons > Instalar desde disco** (en versiones nuevas: **Instalar**).
3. Selecciona el ZIP y activa **Cidade Latina**.
4. En la vista 3D, pulsa **N** y abre la pestaña **Cidade Latina**.

## Cómo funciona

1. Elige el **idioma** de la interfaz: portugués, inglés o español.
2. Elige la **región**.
3. Ajusta los controles:
   - **Lotes por lado** (o casas por nivel, en la ladera): tamaño de la calle/barrio. Valores altos hacen la escena pesada.
   - **Altura de muros**, **irregularidad** y **variación de plantas**: proporción y variedad de las construcciones.
   - **Comercios (%)** y **casas de dos plantas** (interior paulista): mezcla de casas y tiendas.
   - **Relieve de la calle**: curvatura, intensidad de la pendiente, ondulación e inversión de la subida; en la favela en ladera, también terrazas y altura de terrazas.
   - **Vegetación** y **vegetación ligera**: árboles, palmeras y plantas; el modo ligero se recomienda para escenas grandes.
   - **Desgaste (%)**: envejecimiento visual de paredes y materiales.
   - **Semilla**: número que controla la variación. Misma semilla + mismos ajustes = misma calle.
4. Haz clic en **Generar o actualizar calle**.

El resultado va a la colección **CidadeLatina**. Generar de nuevo sustituye las piezas generadas anteriormente, sin borrar el resto de tu escena. Los objetos que muevas a otra colección se preservan.

## Consejos de uso

- Empieza con pocos lotes (3–6 por lado) para probar región y semilla; aumenta después.
- Para exportar a Unity/Unreal/Godot, selecciona la colección generada y usa el exportador FBX/glTF de Blender. Las escenas grandes pueden necesitar optimización (unir mallas, reducir vegetación).
- Es un generador procedural estilizado: ideal para prototipos, escenarios, estudios de composición y base de level design — no sustituye el modelado ni las texturas PBR de producción AAA.

## Estructura del código

- `cidade_latina/__init__.py` — panel, propiedades y ciclo de generación.
- `cidade_latina/idiomas.py` — interfaz en portugués, inglés y español y lista de regiones.
- `cidade_latina/interior.py` — barrio del interior paulista: lotes, comercio, calle y postes.
- `cidade_latina/encosta.py` — favela en ladera: terrazas, escalinatas y pasajes.
- `cidade_latina/fachadas.py` — arquitectura regional de las demás regiones.
- `cidade_latina/urbanismo.py` — parcelamiento, alineación, pavimentación y cables.
- `cidade_latina/relevo.py` — perfiles de altitud de la calle y del terreno.
- `cidade_latina/recursos.py` — primitivas, materiales PBR procedurales y vegetación.

## Contribuir

Issues y pull requests son bienvenidos: nuevas regiones, correcciones de geometría, mejoras de rendimiento y documentación. Al proponer una región nueva, incluye referencias visuales y explica las tipologías (fachada, techo, colores, calle) que la definen.

## Licencia

GPL-3.0-or-later — ver [LICENSE](LICENSE). Los addons de Blender que usan la API Python (`bpy`) se distribuyen bajo una licencia compatible con la GPL.
