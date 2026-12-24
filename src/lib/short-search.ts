// Ranking for the shorts search boxes (/shorts/ and each playlist page). A playlist tile carries
// data-search-title (its title) and data-search (summary, tags, playlist and card title words),
// both lowercased.
// A tile matches when every typed word appears in it. Rank, lower first:
//   0. every word starts a word of the title      ("bina" in "Binary Tree ...")
//   1. every word is somewhere in the title       ("tree" in "Street ...")
//   2. every word starts a word of the summary, tags, playlist or card titles
//   3. every word is somewhere in the title, summary, tags, playlist or card titles
//  -1. no match

export const queryWords = (query: string): string[] => query.toLowerCase().split(/[^a-z0-9]+/).filter(Boolean);

export function rankTile(tile: HTMLElement, words: string[]): number {
  return rankText(tile.dataset.searchTitle ?? "", tile.dataset.search ?? "", words);
}

/** The same ranking for plain text: `title` and `other` are lowercased search words. */
export function rankText(titleWords: string, otherWords: string, words: string[]): number {
  const title = ` ${titleWords}`;
  const rest = ` ${otherWords}`;
  const starts = (text: string) => words.every(w => text.includes(` ${w}`));
  const inside = (text: string) => words.every(w => text.includes(w));
  return starts(title) ? 0 : inside(title) ? 1 : starts(rest) ? 2 : inside(`${title} ${rest}`) ? 3 : -1;
}

export const foundText = (shown: number): string => (shown === 0 ? "No shorts match." : `${shown} ${shown === 1 ? "short" : "shorts"} found.`);
