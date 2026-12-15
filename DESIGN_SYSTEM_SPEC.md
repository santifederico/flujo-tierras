# Especificación técnica del sistema de diseño

## Alcance y trazabilidad

Auditoría realizada sobre el estado del repositorio, sin asumir valores no definidos por el código.

- Convención: `[NO DETECTADO / VERIFICAR]` significa que el valor no está definido concluyentemente en el repositorio.
- “Centralizado” incluye variables CSS o tokens exportados al tema de Tailwind.
- “Hardcodeado” incluye clases arbitrarias, colores literales y propiedades específicas de impresión o mapas.

Archivos fuente principales analizados:

- `app/globals.css`: imports de Tailwind, tema inline, paleta semántica, radio base y estilos de impresión.
- `app/layout.tsx`: carga de fuentes, metadatos, viewport y clases base del documento.
- `postcss.config.mjs`: integración de Tailwind CSS mediante `@tailwindcss/postcss`.
- `components.json`: configuración de componentes estilo `base-nova` y variables CSS.
- `package.json`: versiones y paquetes de interfaz.
- `components/content/page-header.tsx`: contenedores de página, encabezados y bloque `Prose`.
- `components/ui/button.tsx`, `components/ui/badge.tsx`, `components/ui/tabs.tsx`: primitivas reutilizables.
- `components/layout/site-header.tsx`, `components/layout/site-footer.tsx`, `components/layout/site-shell.tsx`: estructura global.
- `app/page.tsx`, `app/login/page.tsx`: formatos especiales de portada y acceso.
- `components/projects/project-catalog.tsx`, `components/documents/document-library.tsx`, `components/documents/upload-form.tsx`, `components/participation/contribution-form.tsx`: formularios, filtros, listas y tarjetas.
- `components/maps/*.tsx`, `lib/status.ts`, `app/proyectos/[id]/page.tsx`: estados, mapas y detalle imprimible.

## 1. Resumen del stack de estilos

| Aspecto | Implementación detectada |
|---|---|
| Framework de aplicación | Next.js 16.2.6, React 19 |
| CSS | Tailwind CSS 4.3.3 con `@tailwindcss/postcss` |
| Configuración Tailwind | No se detectó `tailwind.config.*`; el tema se declara en `app/globals.css` mediante `@theme inline` |
| Sistema de componentes | `shadcn` estilo `base-nova` (`components.json`) con primitivas Base UI |
| Utilidades adicionales | `tailwind-merge`, `clsx`, `class-variance-authority`, `tw-animate-css` |
| Iconografía | `lucide-react` |
| Modo de color | Solo claro. `:root` fija `color-scheme: light`; la variante `.dark` se define pero no se activa por una clase `.dark` ni por preferencia del sistema |
| Enfoque de unidades | Rem en el radio y clases de Tailwind; px en algunos tamaños de iconos/elementos; `mm` y `pt` en impresión |
| Contenedores principales | Tailwind `max-w-6xl` con `px-4` y `md:px-6` |
| Breakpoints | Utilidades `sm`, `md` y `lg` ampliamente usadas; no hay configuración de anchos exactos en el repositorio: `[NO DETECTADO / VERIFICAR]` |

El tema combina variables semánticas con utilidades Tailwind:

```css
@theme inline {
  --color-primary: var(--primary);
  --radius-lg: var(--radius);
}
```

El cuerpo usa `bg-background text-foreground font-sans antialiased`.

## 2. Tipografías y escala tipográfica

### Fuentes cargadas

| Rol | Fuente | Carga | Variable | Fallback declarado |
|---|---|---|---|---|
| Sans principal | Inter | `next/font/google` en `app/layout.tsx` | `--font-sans` | `ui-sans-serif, system-ui, sans-serif` |
| Serif de títulos | Source Serif 4 | `next/font/google` en `app/layout.tsx` | `--font-serif` | `ui-serif, Georgia, serif` |
| Monoespaciada | Clase Tailwind `font-mono` | No se define una familia de fuente local o `next/font` | `[NO DETECTADO / VERIFICAR]` | fallback de Tailwind / sistema: `[NO DETECTADO / VERIFICAR]` |

Ambas fuentes usan:

- `subsets: ['latin']`
- `display: 'swap'`
- No se detectaron archivos locales `.woff`, `.woff2`, `.ttf` u `.otf`.

### Pesos utilizados

| Peso | Uso observado |
|---|---|
| `400` / normal implícito | Texto general y sin clase explícita |
| `500` / `font-medium` | Botones, etiquetas, títulos secundarios, metadatos y estados |
| `600` / `font-semibold` | Encabezados, marcas, botones destacados y datos |
| `700` / `font-bold` | Eyebrows y etiquetas de énfasis |

No se detecta una definición centralizada de `font-weight` por rol.

### Escala tipográfica observada

| Rol / patrón | Familia | Tamaño | Peso | Interlineado | Tracking | Ejemplo |
|---|---|---|---|---|---|---|
| Body base | `font-sans` / Inter | `[NO DETECTADO / VERIFICAR]` | Normal implícito | `[NO DETECTADO / VERIFICAR]` | `[NO DETECTADO / VERIFICAR]` | `<body>` |
| Eyebrow portada | Sans | `text-sm` | `font-bold` | no explícito | `tracking-wider` | `app/page.tsx` |
| Eyebrow página | Sans | `text-xs` | `font-bold` | no explícito | `tracking-wider` | `PageHeader` |
| Login eyebrow | Sans | `text-xs` | `font-bold` | no explícito | `tracking-[0.16em]` | `app/login/page.tsx` |
| H1 portada | Serif | `text-4xl` → `md:text-5xl` | `font-semibold` | `leading-[1.1]` | `tracking-tight` | `app/page.tsx` |
| H1 interior | Serif | `text-3xl` → `md:text-4xl` | `font-semibold` | `leading-tight` | `tracking-tight` | `PageHeader` |
| H1 login | Serif | `text-3xl` | `font-semibold` | no explícito | no explícito | `app/login/page.tsx` |
| H2 sección | Serif | `text-2xl` | `font-semibold` | no explícito | `tracking-tight` | `Section` |
| H3 tarjeta/lista | Sans o Serif | `text-lg` en casos Serif; en otros, tamaño base implícito | `font-medium` o `font-semibold` | `leading-snug` cuando se declara | `tracking-tight` en algunos títulos | Página territorio y componentes |
| H4 información | Sans | `text-sm` o `text-xs` | `font-semibold` | no explícito | `tracking-wide` en etiquetas `text-xs` | Zonas y mapas |
| Texto destacado / dato | Serif | `text-3xl` | `font-semibold` | no explícito | `tracking-tight` | Indicadores |
| Lead portada | Sans | `text-lg` | Normal implícito | `leading-relaxed` | no explícito | `app/page.tsx` |
| Cuerpo | Sans | `text-sm` o tamaño base implícito | Normal / `font-medium` | `leading-relaxed` cuando se declara | no explícito | Formularios y `Prose` |
| Label de formulario | Sans | `text-sm` | `font-medium` | no explícito | no explícito | Inputs, selects y textareas |
| Caption / meta | Sans | `text-xs` | Normal / `font-medium` | `leading-relaxed` cuando se declara | `tracking-wide` o `tracking-wider` en etiquetas | Fechas, ayudas y estados |
| Microtexto | Sans | `text-[11px]`, `text-[10px]` y `text-[0.7rem]` | `font-medium` | no explícito | `tracking-wide` en algunos casos | Kbd, timeline y chips |
| Código / monoespaciado | `font-mono` | `text-xs` o `text-sm` | Normal implícito | no explícito | no explícito | Códigos de proyecto |
| Botón estándar | Sans | `text-sm` | `font-medium` | no explícito | no explícito | `button.tsx` |
| Botón XS | Sans | `text-xs` | `font-medium` | no explícito | no explícito | variante XS |
| Botón SM | Sans | `text-[0.8rem]` | `font-medium` | no explícito | no explícito | variante SM |

Tamaños Tailwind observados y no normalizados a una tabla semántica: `text-xs`, `text-sm`, `text-lg`, `text-2xl`, `text-3xl`, `text-4xl`, `text-5xl`, `text-[0.7rem]`, `text-[0.8rem]`, `text-[10px]`, `text-[11px]`.

## 3. Colores y tokens semánticos

### Tokens centralizados

| Categoría | Variable / clase | Valor | Uso |
|---|---|---|---|
| Fondo | `--background` / `bg-background` | `#fff0e4` | Cuerpo |
| Texto principal | `--foreground` / `text-foreground` | `#143433` | Texto oscuro |
| Tarjeta | `--card` / `bg-card` | `#fffaf3` | Superficie |
| Texto de tarjeta | `--card-foreground` | `#143433` | Texto sobre tarjeta |
| Popover | `--popover` | `#fffaf3` | Superficie emergente |
| Texto popover | `--popover-foreground` | `#143433` | Texto sobre popover |
| Primario / acento | `--primary`, `--brand` | `#007979` | Acentos, botones y enlaces |
| Texto sobre primario | `--primary-foreground`, `--brand-foreground` | `#ffffff` | Contraste sobre acento |
| Secundario / durazno | `--secondary` | `#ffe0c5` | Fondos secundarios |
| Texto secundario | `--secondary-foreground` | `#5a3d28` | Texto sobre durazno |
| Superficie tenue | `--muted` | `#f8e6d6` | Fondos silenciosos |
| Texto tenue | `--muted-foreground` | `#6c6058` | Metadatos y descripciones |
| Acento tenue | `--accent` | `#ffe0c5` | Estados/acento |
| Texto de acento | `--accent-foreground` | `#5a3d28` | Texto sobre acento |
| Destructivo/error | `--destructive` | `#c0392b` | Errores y acciones destructivas |
| Borde | `--border` | `#ecd7c3` | Bordes generales |
| Input | `--input` | `#ecd7c3` | Bordes de controles |
| Focus ring | `--ring` | `#007979` | Contorno/foco |
| Marca tenue | `--brand-muted` | `#d3ebeb` | Badges y fondos suaves |
| Navbar | `--navbar` | `#24b1b1` | Fondo de navegación |
| Texto navbar | `--navbar-foreground` | `#04302f` | Texto de navegación |
| Hover/acento navbar | `--navbar-accent` | `#1a9797` | Estado activo y hover |
| Footer | `--footer` | `#ffe0c5` | Fondo de pie |
| Texto footer | `--footer-foreground` | `#4a3324` | Texto de pie |

### Paleta de gráficos

| Token | Valor |
|---|---|
| `--chart-1` | `#007979` |
| `--chart-2` | `#24b1b1` |
| `--chart-3` | `#e0955c` |
| `--chart-4` | `#4fa3a3` |
| `--chart-5` | `#0c4f4f` |

### Colores hardcodeados o semihardcodeados

| Valor | Uso |
|---|---|
| `oklch(0.6 0.11 150)` | Estado incorporado/finalizado y éxito |
| `oklch(0.62 0.15 50)` | Estado en análisis/demorado y advertencia |
| `oklch(0.55 0.11 150)`, `oklch(0.58 0.15 50)`, `oklch(0.55 0.12 240)` | Verde, naranja/amarillo y azul de usos de zonificación |
| `oklch(0.46 0.09 235)` | Línea azul de mapa atlas |
| `oklch(0.70 0.00 0)` | Color gris neutro fallback de capas |
| `oklch(0.50 0.00 0)` | Color gris fallback de líneas |
| `#4f7f62`, `#37664a`, `#ffffff` | Dibujo de geometría y mapa |
| `#6b7280`, `#0b0b0c` | Popups y contraste del mapa |
| `rgba(36,177,177,0.2)`, gradiente de login `#fff0e4 → #fffaf3 → #ffe0c5` | Fondo decorativo de login |
| `rgba(255,255,255,1)` | Drop shadow blanco de textos sobre imágenes |
| `#143433/10` | Sombra de tarjeta de login |

Estos valores no tienen variables semánticas equivalentes en `:root` y deben conservarse como discrepancias si no se promueven a tokens.

## 4. Formatos espaciales y layout

### Contenedores y estructura

| Patrón | Tamaños/spacing exactos |
|---|---|
| Contenedor global | `mx-auto w-full max-w-6xl px-4`; a partir de `md`: `md:px-6` |
| Header | `h-16`; gap `gap-4`; padding horizontal `px-4`, `md:px-6` |
| Footer | `px-4 py-12`, `md:px-6`; grid de 4 columnas a partir de `md` |
| Sección estándar | `max-w-6xl px-4 py-10 md:px-6 md:py-14` |
| PageHeader | `py-10 md:py-14`; título máximo `max-w-3xl`; descripción `max-w-2xl` |
| Portada | `py-16 md:py-24` |
| Login | `min-h-[calc(100vh-10rem)] px-4 py-16`; tarjeta `max-w-md` |
| Contenido modal/búsqueda | Overlay `p-4 pt-[10vh]`; diálogo `max-w-xl` |

Anchos máximos Tailwind observados: `max-w-md`, `max-w-sm`, `max-w-xl`, `max-w-2xl`, `max-w-3xl`, `max-w-4xl`, `max-w-6xl`.

Valores exactos de los breakpoints predefinidos no están declarados en este repositorio: `[NO DETECTADO / VERIFICAR]`.

### Grid y breakpoints utilizados

| Patrón | Clase detectada |
|---|---|
| Catálogo de proyectos | `md:grid-cols-2` |
| Explorar | `sm:grid-cols-2 lg:grid-cols-4` |
| Indicadores | `sm:grid-cols-2 lg:grid-cols-3` en páginas según secciones observadas |
| Zonas | `lg:grid-cols-[280px_1fr]` |
| Atlas | `lg:grid-cols-[18rem_1fr]` |
| Aportes | `lg:grid-cols-[1fr_18rem]` |
| Footer | `md:grid-cols-[1.4fr_1fr_1fr_1fr]` |
| Timeline | Vertical por defecto y `md:flex-row` |
| Header móvil/desktop | Navegación ocultada hasta `lg`; logout hasta `sm` |

No hay CSS de contenedores personalizados ni grilla propia fuera de Tailwind.

### Escala de espaciado observable

El proyecto usa principalmente la escala de espacios de Tailwind: `0.5`, `1`, `1.5`, `2`, `2.5`, `3`, `4`, `5`, `6`, `8`, `10`, `12`, `14`, `16`, `24` y combinaciones `px/py/pt/pb/pl/pr/mt/mb/space-*`.

Patrones recurrentes:

| Uso | Spacing |
|---|---|
| Gap compacto de acciones | `gap-1`, `gap-1.5`, `gap-2` |
| Gap estándar de tarjetas | `gap-3`, `gap-4` |
| Separación entre secciones internas | `mt-4`, `mt-6`, `mt-8` |
| Padding de tarjeta estándar | `p-4`, `p-5`, `p-6` |
| Padding de sección | `py-10`, `md:py-14` |
| Padding de portada | `py-16`, `md:py-24` |
| Padding de formularios | `p-7`, `sm:p-9` |
| Separación vertical de listas | `space-y-1.5`, `space-y-2`, `space-y-2.5`, `space-y-4`, `space-y-5` |

### Radios de borde

La variable base es `--radius: 0.375rem`.

| Token calculado | Fórmula |
|---|---|
| `--radius-sm` | `calc(var(--radius) * 0.6)` |
| `--radius-md` | `calc(var(--radius) * 0.8)` |
| `--radius-lg` | `var(--radius)` |
| `--radius-xl` | `calc(var(--radius) * 1.4)` |
| `--radius-2xl` | `calc(var(--radius) * 1.8)` |
| `--radius-3xl` | `calc(var(--radius) * 2.2)` |
| `--radius-4xl` | `calc(var(--radius) * 2.6)` |

Aplicación observada:

- `rounded-sm`: radio pequeño, usado en chips, icon containers y controles.
- `rounded-md`: radio estándar de botones, inputs, tabs, tarjetas pequeñas y controles.
- `rounded-lg`: contenedores grandes, mapas y diálogos.
- `rounded-full`: indicadores, progress bars y puntos de estado.
- Botones XS/SM usan `rounded-[min(var(--radius-md),10px)]` o `10px/12px`.
- Cajas impresas usan `2mm`, distinto del sistema web.

### Bordes

- Bordes principales: `1px solid` mediante `border-border` o `border-input`.
- Footer: `border-t border-border/60`.
- Header: `border-b border-navbar-accent`.
- Estados destructivos: `border-destructive/30`.
- Contraste/hover: `hover:border-primary`.
- Zonas y cards: `border border-border`.

No se detectó ancho de borde ni estilo centralizado distinto de Tailwind `border`.

### Sombras

| Patrón | Uso |
|---|---|
| `shadow-sm` | Tab activo |
| `shadow-lg` | Diálogo de búsqueda |
| `shadow-xl shadow-[#143433]/10` | Tarjeta de login |
| `drop-shadow-[0_0_6px_rgba(255,255,255,1)]` | Textos sobre portada e imagen |
| Sombras de mapa u otros componentes | `[NO DETECTADO / VERIFICAR]` |

No existe un token CSS centralizado de sombras en `:root`; se usan utilidades Tailwind y una sombra hardcodeada.

## 5. Patrones en componentes y discrepancias detectadas

### Botones

La variante base usa:

- `inline-flex`, altura flexible o fija según tamaño
- `rounded-lg`
- `text-sm font-medium`
- `border border-transparent`
- gap `1.5` por defecto
- transición global
- foco visible: `border-ring` y `ring-3 ring-ring/50`
- active: desplazamiento `translate-y-px`
- disabled: `pointer-events-none opacity-50`
- inválido: borde y ring destructivo

Tamaños exactos:

| Tamaño | Dimensiones / padding |
|---|---|
| XS | `h-6`, `rounded-[min(var(--radius-md),10px)]`, `px-2`, `text-xs` |
| SM | `h-7`, `rounded-[min(var(--radius-md),12px)]`, `px-2.5`, `text-[0.8rem]` |
| Default | `h-8`, `gap-1.5`, `px-2.5` |
| LG | `h-9`, `gap-1.5`, `px-2.5` |
| Icon | `size-8` |
| Icon XS | `size-6` |
| Icon SM | `size-7` |
| Icon LG | `size-9` |

Variantes semánticas:

| Variante | Fondo/base | Hover | Estado adicional |
|---|---|---|---|
| Default | `primary` / `primary-foreground` | `primary/80` en enlaces | — |
| Outline | `background`, `border-border` | `muted` / `foreground` | `aria-expanded` usa muted |
| Secondary | `secondary` / `secondary-foreground` | `secondary/80` | `aria-expanded` conservado |
| Ghost | transparente implícito | `muted` / `foreground` | `aria-expanded` usa muted |
| Destructive | `destructive/10`, texto destructivo | `destructive/20` | ring destructivo en foco |
| Link | texto primario | subrayado | sin borde |

Hay un botón de login separado que no usa `buttonVariants`: altura `h-11`, `rounded-md`, `bg-primary`, `px-4 py`, `font-semibold`, hover `primary/90`, disabled `opacity-60`.

### Inputs y formularios

- Label: `text-sm font-medium`.
- Inputs estándar: `h-10 w-full rounded-md border-input bg-background px-3 text-sm`, foco con `outline-2 outline-ring`.
- Variante de proyecto/documento: `rounded-sm`, padding `py-2` o `py-2.5`, ring de foco `ring-2 ring-ring`.
- Login: `h-11`, foco `border-primary` y `ring-2 ring-ring/30`.
- Textarea: `rounded-md`, `p-3`, `text-sm leading-relaxed`.
- Placeholder: `placeholder:text-muted-foreground`.
- Campo inválido/descriptivo: `[NO DETECTADO / VERIFICAR]` como patrón único; el botón sí tiene `aria-invalid`.

### Tarjetas

Patrones dominantes:

- `rounded-md border border-border bg-card`
- padding `p-4`, `p-5` o `p-6`
- hover de enlaces: `hover:border-primary`
- hover suave: `hover:bg-muted/40`

Ejemplos: catálogos de proyectos, indicadores, documentos, eventos, normativas y paneles de mapas.

### Badges y chips

Badge reutilizable:

- `inline-flex items-center gap-1.5`
- `rounded-md border px-2 py-0.5`
- `text-xs font-medium whitespace-nowrap`

Variantes:

| Variante | Formato |
|---|---|
| Default | `border-border bg-muted text-muted-foreground` |
| Outline | `border-border bg-transparent text-foreground` |
| Brand | `border-transparent bg-brand-muted text-primary` |
| Solid | `border-transparent bg-primary text-primary-foreground` |

Los chips de filtros usan `rounded-sm px-2.5 py-1 text-xs font-medium ring-1`, activo con `bg-primary text-primary-foreground ring-primary`.

### Tabs

Contenedor: `rounded-md border border-border bg-muted/40 p-1`.

Tab:

- `rounded-sm px-3 py-1.5 text-sm font-medium`
- activa: `bg-background text-foreground shadow-sm`
- inactiva: `text-muted-foreground hover:text-foreground`
- foco: outline ring de `outline-2 outline-ring`.

### Header y navegación

- Header sticky: `top-0 z-40 h-16`, fondo `navbar`, borde `navbar-accent`.
- Contenedor: `max-w-6xl px-4 md:px-6`.
- Navegación desktop: visible desde `lg`.
- Item activo: `bg-navbar-accent text-navbar-foreground`.
- Item inactivo: `text-navbar-foreground/80 hover:bg-navbar-accent hover:text-foreground`.
- Foco: `outline-2 outline-navbar-foreground`.
- Menú móvil: fondo navbar y borde superior `navbar-accent`.

### Estados de contenido

- Loading: `text-sm text-muted-foreground`, icono de 16 px giratorio.
- Error: borde `destructive/30`, fondo `destructive/5`, texto e icono destructivos.
- Empty: icono de 24 px, título con peso normal implícito y descripción `text-sm leading-relaxed text-muted-foreground`.
- Skeleton: `animate-pulse`, `rounded-md`, bordes y superficies muted.

### Estados visuales

Los estados de proyectos, aportes y eventos usan texto y punto de color; no dependen solo del color.

| Estado | Clase hardcodeada |
|---|---|
| Incorporado / finalizado / abierto | `oklch(0.6 0.11 150)` |
| En análisis / demorado | `oklch(0.62 0.15 50)` |
| Neutro / recibido / incubación | `muted-foreground` |
| En ejecución / derivado / próximo | `primary` |
| En pausa / cerrado / no incorporado | `border` |

Hover, foco y active detectados:

- Links: `hover:text-primary`, `hover:underline`, `hover:text-foreground`.
- Tarjetas: `hover:border-primary`, `hover:bg-muted/40`.
- Inputs: foco con `ring-2 ring-ring` o `outline-2 outline-ring`.
- Botones: hover de variantes, active translate para Base UI, disabled opacity.
- Estados de carga: `disabled:opacity-60` o `disabled:opacity-50`.

### Modo claro/oscuro

- El proyecto declara explícitamente que el modo oscuro está desactivado.
- No se detecta bloque `.dark { ... }`; los comentarios de componentes contienen clases `dark:` pero no cambian diseño sin una clase `.dark` aplicada.
- Mapas contienen lógica `isDark`, pero usa fuentes o estilos externos cuando corresponden; no indica un tema global de la interfaz.

### Impresión

La impresión se define específicamente para `.project-detail-page`:

- Formato A4: `@page size: A4; margin: 14mm 15mm`.
- Fondo impreso blanco y texto `#143433`.
- Oculta header, footer, navegación de migas y layout online.
- Texto general: `10pt`, `line-height: 1.45`.
- H1 impreso: `24pt`, `line-height: 1.15`.
- Eyebrows/meta: `8pt`.
- Cards: borde `1px solid #ecd7c3`, borde superior `2px solid #007979`, radio `2mm`, fondo `#fffaf3`, padding `5mm`.
- Margen entre tarjetas impreso: `5mm`.
- Evita dividir cards, headers y líneas cuando es posible.

Estos valores son exclusivos de impresión y no forman parte del sistema web.

### Discrepancias detectadas

1. No existe escala tipográfica semántica (H1, H2, body, caption) como tokens; depende de clases Tailwind sueltas.
2. Hay tamaños arbitrarios `text-[10px]`, `text-[11px]`, `text-[0.7rem]` y `text-[0.8rem]` fuera de roles centralizados.
3. Hay pesos y line-height repetidos pero no configurados como tokens.
4. Los colores semánticos están centralizados, pero estados verdes/naranjas/azules y colores de mapas siguen hardcodeados.
5. La geometría del mapa usa colores literales distintos de la paleta web.
6. Sombras no tienen una escala semántica centralizada; login usa `shadow-xl` más una sombra azulada literal.
7. Los radios web tienen un radio base centralizado, pero existen clases arbitrarias para botones y `rounded-full`.
8. Los tamaños exactos de breakpoints no están definidos por configuración local.
9. La familia monoespaciada no tiene variable o `next/font` propio.
10. Hay variantes `dark:*` en componentes Base UI pese a que el modo oscuro está explícitamente desactivado.

## 6. Checklist de compatibilización para el proyecto destino

- Copiar la carga de Inter y Source Serif 4 mediante `next/font/google` o proporcionar equivalentes con las mismas familias/subsets.
- Importar el bloque completo de variables `:root` de `app/globals.css`, sin reinterpretar los colores.
- Mantener `color-scheme: light` hasta que el destino implemente un tema oscuro real.
- Mapear los tokens Tailwind: `background`, `foreground`, `primary`, `secondary`, `muted`, `accent`, `destructive`, `border`, `input`, `ring`, `card`, `popover`, `brand`, `navbar` y `footer`.
- Crear los radios derivados desde `--radius: 0.375rem`, conservando `sm`, `md`, `lg`, `xl`, `2xl`, `3xl` y `4xl`.
- Adoptar `max-w-6xl` con `px-4` base y `px-6` desde `md` para shell, header, footer y secciones.
- Implementar el patrón responsive `sm` para dos columnas, `md` para dos/cuatro columnas según componente y `lg` para grids complejos y navegación desktop.
- Verificar los valores exactos de los breakpoints antes de replicarlos si el destino no usa Tailwind 4.
- Conservar la escala observada de H1/H2, cuerpos, labels, captions y botones; crear tokens semánticos solo después de acordar los roles.
- No reemplazar `text-[10px]`, `text-[11px]`, `text-[0.7rem]` ni `text-[0.8rem]` por tamaños arbitrarios nuevos: decidir primero si pertenecen a una escala.
- Mantener el patrón de botones con Base UI/CVA o replicar variantes, tamaños, foco, active y disabled con valores equivalentes.
- Mantener badges, tabs, filtros y tarjetas con bordes `border-border`, superficies `card` y radio `sm`/`md`.
- Implementar inputs con borde `input`, fondo `background`, texto `text-sm`, placeholder muted y foco ring.
- Preservar estados con texto y forma además de color.
- Promover a tokens antes de portar los valores verdes, naranjas, azules y gráficos de `oklch`.
- Mantener separados los formatos web y de impresión A4.
- No inventar una familia monoespaciada ni pesos/tamaños body hasta contar con decisión de diseño.
- Validar contraste, foco y teclado después de portar la paleta, especialmente navbar/foreground y footer/foreground.
- Verificar visualmente header sticky, portada, home, login, catálogos, detalles de proyecto y diálogo de búsqueda en todos los breakpoints implementados.
