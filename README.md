# kit-redes · Skill para Claude Code

Skill para [Claude Code](https://code.claude.com) que genera todas las imágenes de marca de tu canal
(foto de perfil, banner, marca de agua, portadas, historias y plantillas de post) con las medidas
correctas de cada red social, y te las da en una carpeta y un ZIP.

Creada por **xkamikazehx**.

![Ejemplo de kit generado](docs/ejemplo.png)

## Cómo funciona

1. Escribes `/kit-redes` en Claude Code.
2. Eliges la red social: **YouTube**, **TikTok** o **Instagram** (también acepta X y Twitch).
3. Cuentas de qué trata tu canal y cómo se llama.
4. Claude elige el eslogan, los colores y el estilo, genera las imágenes, las revisa y te entrega el ZIP.

No usa APIs ni servicios de pago: las imágenes se dibujan con Python y Pillow.

## Qué genera

| Red | Imágenes |
|---|---|
| YouTube | Perfil 800×800, banner 2560×1440 (texto en la zona segura 1546×423), marca de agua 150×150, miniatura 1280×720, portada de Short 1080×1920 |
| TikTok | Perfil 720×720, portada de vídeo 1080×1920, marca de agua clara y oscura |
| Instagram | Perfil, post 1080×1080 y 1080×1350, historia 1080×1920, portada de destacada, marca de agua clara y oscura |
| X | Perfil 400×400, banner 1500×500, post 1200×675 |
| Twitch | Perfil 600×600, banner 1920×480, marca de agua para OBS |

Cada kit incluye un `LEEME.txt` que explica dónde se sube cada imagen.

## Instalación

Requisitos: Claude Code, Python 3 y Pillow.

```bash
pip install pillow
```

**Opción A: usarla en este repositorio**

```bash
git clone https://github.com/xkamikazehx/kit-redes-skill.git
cd kit-redes-skill
claude
```

**Opción B: tenerla en todos tus proyectos**

Copia la carpeta `.claude/skills/kit-redes` a tu carpeta personal de skills:

- Windows (PowerShell): `Copy-Item -Recurse .claude\skills\kit-redes "$env:USERPROFILE\.claude\skills\"`
- macOS / Linux: `cp -r .claude/skills/kit-redes ~/.claude/skills/`

Después, en Claude Code, escribe `/kit-redes`.

## Uso sin Claude Code

El script también funciona solo:

```bash
python .claude/skills/kit-redes/scripts/generar_kit.py .claude/skills/kit-redes/ejemplo-config.json
```

## Estructura

```
.claude/skills/kit-redes/
├── SKILL.md                 # Instrucciones para Claude (preguntas y flujo)
├── ejemplo-config.json      # Configuración de ejemplo
├── references/medidas.json  # Medidas de cada red social
└── scripts/generar_kit.py   # Generador de imágenes
```

¿Una red ha cambiado sus medidas? Actualiza `references/medidas.json`.

## Licencia

[MIT](LICENSE) © 2026 xkamikazehx
