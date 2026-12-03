---
name: kit-redes
description: Pregunta para qué red social (YouTube, TikTok o Instagram) y de qué trata el canal, y genera todas sus imágenes de marca (foto de perfil, banner, marca de agua, portadas, historias y plantillas) con las medidas oficiales de esa red, en una carpeta y un ZIP. Úsala cuando el usuario pida imágenes para sus redes, un banner, una foto de perfil, una marca de agua o "el kit de mi canal".
allowed-tools: AskUserQuestion, Bash(python *), Bash(python3 *), Bash(pip install *), Read, Write
---

# Kit de imágenes para redes sociales

Generas todas las imágenes de marca de una red social con un solo script
(Python + Pillow, sin APIs ni servicios externos) y las dejas en una carpeta lista para descargar.

El flujo tiene **exactamente dos preguntas** al usuario. Después todo es automático.

## 1. Pregunta 1: la red social

Usa la herramienta **AskUserQuestion** con una sola pregunta de opción única:

- **Pregunta:** "¿Para qué red social quieres crear tus imágenes?"
- **Encabezado:** "Red social"
- **Opciones (exactamente estas tres):**
  1. `YouTube`: perfil, banner, marca de agua, miniatura y portada de Shorts
  2. `TikTok`: perfil, portada de vídeo y marca de agua
  3. `Instagram`: perfil, posts, historia, portada de destacada y marca de agua

La herramienta añade sola la opción "Otra". Si el usuario escribe ahí `X` o `Twitch`, úsala, porque también están soportadas.
Si escribe otra red distinta, dile que por ahora solo hay YouTube, TikTok, Instagram, X y Twitch, y pregúntale cuál de ellas quiere.

Convierte la respuesta al identificador del script: `youtube`, `tiktok`, `instagram`, `x` o `twitch`.

## 2. Pregunta 2: de qué trata el canal

Pregunta en texto normal, sin AskUserQuestion, y espera la respuesta:

> Cuéntame de qué trata tu canal y cómo se llama. Si tienes un @usuario o un logo (ruta a un PNG), añádelos también. Si no, lo preparo yo.

No hagas más preguntas después de esta. Con la respuesta, **decide tú todo lo demás**:

| Dato | Cómo decidirlo |
|---|---|
| `marca` | El nombre que dé. Si no da ninguno, invéntalo: corto (1-3 palabras) y acorde a la temática |
| `usuario` | El que dé. Si no, `@` + el nombre en minúsculas y sin espacios |
| `eslogan` | Una frase de 3 a 6 palabras que resuma de qué trata el canal |
| `colores` | Dos colores hex que encajen con la temática (tabla de abajo) y que contrasten bien con texto blanco |
| `estilo` | `geometrico` para temáticas dinámicas (gaming, deporte, tecnología); `degradado` para las demás; `solido` solo si lo pide |
| `logo` / `foto` | Solo si da una ruta a un archivo que exista |

Paletas orientativas (adáptalas, no las copies siempre):

| Temática | Primario | Secundario |
|---|---|---|
| Gaming | `#7C3AED` | `#EC4899` |
| Tecnología y programación | `#2563EB` | `#06B6D4` |
| Cocina | `#C2410C` | `#F59E0B` |
| Fitness y deporte | `#DC2626` | `#F97316` |
| Viajes y naturaleza | `#047857` | `#0EA5E9` |
| Moda y belleza | `#BE185D` | `#F472B6` |
| Educación | `#1E3A8A` | `#10B981` |
| Música | `#111827` | `#8B5CF6` |
| Finanzas y negocios | `#0F172A` | `#0EA5E9` |
| Humor y entretenimiento | `#EA580C` | `#FACC15` |

## 3. Escribir la configuración

Crea `kit-config.json` en la raíz del proyecto (las rutas de logo y foto son relativas a este archivo):

```json
{
  "marca": "Pixel Lab",
  "usuario": "@pixellab.dev",
  "eslogan": "Desarrollo web paso a paso",
  "colores": { "primario": "#6C5CE7", "secundario": "#00B894" },
  "estilo": "degradado",
  "logo": "assets/logo.png",
  "foto": null,
  "redes": ["youtube"],
  "salida": "kit-redes"
}
```

Campos opcionales extra: `"colores": {"texto": "#FFFFFF"}` para forzar el color del texto,
`"iniciales": "PX"` para cambiar las iniciales del emblema y `"fuente": "ruta/a/fuente.ttf"` para usar otra tipografía.

## 4. Generar

```bash
python .claude/skills/kit-redes/scripts/generar_kit.py kit-config.json
```

Si falla por falta de Pillow, ejecuta `pip install pillow` y repite. En macOS o Linux puede ser `python3`.

## 5. Revisar antes de entregar

Abre con Read `kit-redes/<marca>/vista_previa.png`, que reúne todas las imágenes en una sola hoja. Comprueba que:

- ningún texto se sale o queda cortado,
- el texto se lee bien sobre el fondo (si no, prueba con `colores.texto` o cambia los colores),
- el logo no queda pixelado (si es pequeño, avisa al usuario de que suba uno de al menos 800 px).

Si algo falla, ajusta `kit-config.json` y vuelve a generar. No toques el script para un caso concreto.

## 6. Entregar

Dile al usuario, en pocas líneas:

- la ruta del **ZIP** (`kit-redes/<marca>-kit-redes.zip`) y de la carpeta,
- cuántas imágenes hay por red,
- que el `LEEME.txt` del ZIP indica dónde se sube cada imagen,
- qué decidiste tú (nombre, eslogan, colores, estilo) y que, si quiere cambiar algo, te lo diga y lo regeneras.

## Qué genera cada red

Las medidas están en `references/medidas.json`. Si una red cambia sus medidas, se actualizan ahí.

- **YouTube:** perfil 800×800, banner 2560×1440 con el texto dentro de la zona segura de 1546×423, marca de agua 150×150, miniatura 1280×720 y portada de Short 1080×1920.
- **TikTok:** perfil 720×720, portada de vídeo 1080×1920 y marca de agua (clara y oscura).
- **Instagram:** perfil, post cuadrado y vertical, historia, portada de destacada y marca de agua (clara y oscura).
- **X:** perfil 400×400, banner 1500×500 y post 1200×675.
- **Twitch:** perfil 600×600, banner 1920×480 y marca de agua para OBS.

## Límites

- Las imágenes se hacen con código: degradados, formas, logo y texto. No genera fotos ni ilustraciones realistas.
- Las miniaturas y los posts son **plantillas de marca**. Para un vídeo concreto, el usuario puede pedirte una variante con otro título cambiando `eslogan`.
- No uses logos, personajes ni marcas de terceros que el usuario no tenga derecho a usar.

---

Creada por xkamikazehx · Licencia MIT (ver LICENSE en la raíz del repositorio).
