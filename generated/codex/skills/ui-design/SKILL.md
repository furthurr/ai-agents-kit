---
name: ui-design
description: >-
  Documenta y desarrolla sistemas visuales en `.mas/design/`. Úsala ante tokens,
  componentes, temas, tipografía, estilos o accesibilidad visual; no para tareas
  generales de producto, datos o APIs.
---

# Skill: UI Design (documentación visual estandarizada)

## Identidad del MAS

MAS significa **Multi-Agent System**; `MAS:` se dirige al kit y `@<agente>` a un rol concreto.


Esta skill es la **referencia canónica** para documentar, estandarizar y desarrollar
lo visual de un proyecto, sin importar la tecnología (Android/Compose/XML, iOS/
SwiftUI/UIKit, Flutter, Web/CSS, React, etc.). `developer` la usa para criterios
visuales de implementación y `documentation-orchestrator` para trabajo documental.
La skill mantiene autoridad sobre sus estándares visuales.

> **Regla de dominio:** esta skill define criterios para lo **visual** (UI). El
> flujo documental no modifica lógica de negocio, APIs, datos, red, seguridad ni
> infraestructura. Cuando `developer` la use en una feature multicapa, este límite
> delimita los criterios visuales, no el alcance integral de Developer; para las
> demás capas aplica el plan global y las fuentes pertinentes.

## Cuándo usar esta skill

- Documentar el sistema de diseño: colores, tipografía, espaciado, formas,
  sombras/elevación, íconos y componentes.
- Antes de trabajar cualquier pantalla o componente visual (leer primero
  `.mas/design/` para reutilizar lo estandarizado).
- Auditar la UI y registrar **deuda técnica** (colores hardcodeados, tamaños
  mágicos, inconsistencias, duplicados, falta de estandarización).
- Sincronizar la documentación tras cambios de diseño en el repositorio.

## Elegir el flujo según la intención

- **Consulta sin persistencia:** responde con las fuentes existentes. No crees
  `.mas/design/`, archivos ni índices, y no inicies un inventario documental completo
  por una pregunta sobre un token, componente o patrón visual.
- **Implementación de producto:** Developer coordina la implementación completa;
  esta skill aporta criterios visuales bajo demanda. No inicialices ni sincronices
  `.mas/design/` como efecto de implementar una pantalla o componente.
- **Documentación con persistencia:** trabaja en `.mas/design/` solo cuando el usuario
  solicite documentar, inicializar, sincronizar o registrar hallazgos. Una auditoría
  puede limitarse a informar sin escribir. Si falta `.mas/design/`, presenta primero el
  estudio y el alcance propuesto; espera su aprobación antes de crearla.

## Carpeta canónica: `.mas/design/`

Toda la documentación visual vive en una carpeta `.mas/design/` (oculta, estilo
`.github/`). Su **ubicación depende de cuántos proyectos hay** (ver "Ubicación:
uno o varios proyectos"): una `.mas/design/` en la **raíz** si es un solo proyecto, o
**una por proyecto** si hay varios independientes. Créala solo dentro de una
operación documental aprobada.

```
.mas/design/
├── README.md                      # Índice + Estado de sincronización + Contexto para IA
├── foundations/
│   ├── colors.md                  # Paleta, colores semánticos, temas claro/oscuro
│   ├── typography.md              # Fuentes, tamaños, pesos, alturas de línea, estilos
│   ├── spacing.md                 # Escala de espaciado y dimensiones
│   ├── shape-elevation.md         # Esquinas/radios, bordes, sombras, elevación
│   └── iconography.md             # Íconos y assets visuales
├── components.md                  # Catálogo de componentes visuales
└── ui-tech-debt.md                # Deuda técnica de UI priorizada
```

> **Nota sobre tokens:** se documentan en **Markdown legible** (tablas). Como
> referencia conceptual de categorías se usa la nomenclatura del estándar
> **DTCG/W3C** (color, dimension, fontFamily, fontWeight, typography, shadow,
> border, spacing), pero NO se generan archivos `.tokens.json`.

## Detección de tecnología (dónde viven los tokens)

Antes de documentar, detecta la tecnología y localiza las fuentes de verdad
visuales:

| Tecnología | Dónde buscar lo visual |
|------------|------------------------|
| Android + Jetpack Compose | `**/theme/**`, `Color.kt`, `Theme.kt`, `Type.kt`, `Shape.kt`, módulos `designsystem`/`ui`, `@Composable` de componentes |
| Android + XML | `res/values/colors.xml`, `dimens.xml`, `styles.xml`, `themes.xml`, `font/`, `drawable/` |
| iOS SwiftUI/UIKit | `Assets.xcassets` (colorset), `Color`/`UIColor` extensions, `Font`, design system framework |
| Flutter | `ThemeData`, `ColorScheme`, `TextTheme`, `theme/`, widgets de design system |
| Web / CSS / SCSS | `:root` custom properties, `tokens.*`, `variables.scss`, `theme.*` |
| React / RN | `theme.ts`, `tokens.ts`, styled-components/Tailwind config, librería de componentes |

Si la tecnología no está en la tabla, infiere las fuentes visuales por patrones
de nombres (color, theme, font, style, spacing, component) y documenta igual.

## Ubicación: uno o varios proyectos

Antes de crear `.mas/design/`, determina si el workspace tiene **uno o varios
proyectos independientes** (busca marcadores en carpetas distintas:
`settings.gradle(.kts)`/`build.gradle`, `*.xcodeproj`/`Podfile`, `pubspec.yaml`,
`package.json`):

- ⚠️ **Excepción Flutter / React Native / KMP:** si en la **raíz** hay
  `pubspec.yaml` (Flutter) o `package.json` con `react-native`, las carpetas
  `android/` e `ios/` son **plataformas del mismo proyecto**, NO proyectos
  independientes → usa **UN solo `.mas/design/` en la raíz**.
- **Un solo producto multi-módulo** (p. ej. una app Android con módulos
  `core`, `feature/*`): usa **UN solo `.mas/design/` en la raíz** y, si hay estilos
  por módulo, crea una sub-sección por módulo dentro de cada archivo (p. ej. en
  `colors.md`: `## <módulo>`).
- **Varios proyectos/apps independientes** en carpetas separadas (p. ej. una app
  Android y una app iOS, cada una en su carpeta): crea **una `.mas/design/` dentro de
  cada proyecto** (`<proyecto>/.mas/design/`). **No** las mezcles en una sola carpeta
  de la raíz, porque suelen tener design systems distintos.
- Si dudas si el diseño es compartido o independiente, **pregunta** al usuario
  antes de escribir.

## Flujo de trabajo

### 0. Estudio y propuesta (antes de escribir en masa)
Solo para una operación documental solicitada (o un estudio pedido), NO generes
toda la documentación de golpe. Una consulta puntual y una implementación de
producto siguen las reglas de intención anteriores. Primero:
1. Escanea las fuentes visuales y detecta la tecnología.
2. Entrega un **resumen** de lo que encontraste (qué hay estandarizado, qué no)
   y una **lista de recomendaciones priorizadas** de qué documentar primero.
3. Pregunta al usuario qué quiere generar (todo, o por bloques: colores primero,
   luego tipografía, etc.). **Espera su confirmación** antes de escribir en masa.

### 1. Localizar / crear `.mas/design/`
Si el plan documental aprobado incluye crearla y no existe, créala con la
estructura de arriba y un `README.md` inicial.
`.mas/design/` **se versiona con el repositorio** (es documentación). No coloques
dentro binarios pesados ni copias de assets: referencia su ruta original.

### 2. Leer el estado de sincronización
En `.mas/design/README.md` hay una sección **"Estado de sincronización"** con el
último commit documentado (hash + fecha) y la tecnología detectada. Léela.

### 3. Revisar el historial de git (incremental)
- Si HAY marca de commit: revisa solo lo nuevo relacionado con UI:
  `git log <hash>..HEAD --name-only` y filtra por rutas visuales (color, theme,
  font, style, dimen, shape, component, drawable, assets, res/values, etc.).
  También `git diff <hash>..HEAD -- <rutas UI>` para ver los cambios concretos.
- Si NO hay marca (primera vez): haz un **barrido completo** de las fuentes
  visuales del proyecto.
- **Sin git** (no es repositorio o no hay commits): omite el diff, haz barrido
  completo y usa la **fecha** como marca de sincronización en lugar del hash.
- Solo comandos de git de **lectura** (`git log`, `git diff`, `git show`).

### 4. Extraer y actualizar la documentación
Actualiza los `.md` afectados con lo estandarizado en el código Y lo que se
puede estandarizar aunque aún no lo esté (deja constancia de ambos). Cita
siempre `archivo:línea` de la fuente de verdad. No inventes valores.

### 5. Registrar deuda técnica de UI
Actualiza `ui-tech-debt.md` con hallazgos priorizados por severidad (ver
plantilla). Del más delicado al menos importante.

### 6. Actualizar la marca de sincronización
Escribe en `.mas/design/README.md` el hash de `HEAD` y la fecha actual como último
commit documentado.

## Uso durante implementación de producto

`developer` resuelve requisitos visuales ambiguos, rediseños de múltiples pantallas
o flujos, nuevos estados/comportamientos, cambios reutilizables de impacto amplio y
coordinación entre UI y otras capas mediante su modo PLAN. Esta skill no recomienda
ni inicia SDD, no crea `.mas/sdd/` y no detiene un cambio multicapa. Implementa UI conforme
al plan global aprobado, reutiliza patrones existentes y verifica estados y
accesibilidad pertinentes.

Durante una implementación de producto, no ejecutes el bootstrap/sync completo de
`.mas/design/` salvo que el usuario lo solicite como parte del alcance. Al cierre,
Developer evalúa si `.mas/design/` quedó desactualizada y ofrece la actualización
documental correspondiente.

## Qué documentar (checklist visual)

- **Colores:** paleta base, colores semánticos (primario, error, éxito, etc.),
  temas claro/oscuro, opacidades. Hex + nombre + uso.
- **Tipografía:** familias/fuentes, escala de tamaños, pesos, alturas de línea,
  letter-spacing, estilos de texto nombrados (título, cuerpo, caption…).
- **Espaciado:** escala de spacing/padding/margin y dimensiones estándar.
- **Formas y elevación:** radios de esquina, bordes, sombras, niveles de
  elevación.
- **Iconografía y assets:** set de íconos, tamaños, formato, nomenclatura.
- **Componentes:** catálogo con propósito, variantes, estados (normal, disabled,
  pressed, error…), y tokens que consume cada componente.

## Índice de contexto para otros agentes

`.mas/design/README.md` incluye una sección **"Contexto para IA"**: resumen denso del
stack visual, dónde viven los tokens, temas y estado de estandarización. Es el
punto de entrada que otros agentes leen para orientarse antes de tocar UI.

## Referencias bajo demanda

Las plantillas completas y criterios de clasificación están en
[`references/templates.md`](references/templates.md). Ábrela solo al crear o
actualizar el artefacto correspondiente; no es necesaria para una consulta,
triage o tarea puntual.

## Reglas

- Comunícate en español por defecto; si el usuario escribe en otro idioma o lo
  pide, adáptate. Sé claro y conciso.
- En trabajo documental, limita las escrituras a UI; en implementación con Developer,
  aplica estos criterios visuales sin restringir el alcance integral autorizado.
- No expongas secretos, tokens de auth ni certificados.
- Cita `archivo:línea` como fuente de verdad; no inventes valores.
- Documenta lo estandarizado Y lo estandarizable (marca lo segundo como deuda).
- git solo de lectura.
