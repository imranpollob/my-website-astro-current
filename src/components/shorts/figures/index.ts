// Registry of animated figures. "oauth/valet-key" -> ./oauth/ValetKey.astro
// Each figure file holds only the inner SVG elements; Figure.astro adds the 360x300 <svg>.
type FigureComponent = (_props: Record<string, any>) => any

const modules = import.meta.glob<{ default: FigureComponent }>("./*/*.astro", { eager: true })

const kebab = (name: string) => name.replace(/([a-z0-9])([A-Z])/g, "$1-$2").toLowerCase()

export const FIGURES = new Map<string, FigureComponent>(
  Object.entries(modules).map(([path, mod]) => {
    const [, folder, file] = path.match(/^\.\/([^/]+)\/([^/]+)\.astro$/)!
    return [`${folder}/${kebab(file)}`, mod.default]
  }),
)

export function getFigure(name: string): FigureComponent {
  const figure = FIGURES.get(name)
  if (!figure) {
    const [folder, file = ""] = name.split("/")
    const pascal = file.replace(/(^|-)([a-z0-9])/g, (_m, _d, c: string) => c.toUpperCase())
    throw new Error(`Unknown short figure "${name}". Create src/components/shorts/figures/${folder}/${pascal}.astro`)
  }
  return figure
}
