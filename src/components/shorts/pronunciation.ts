// How the narrator should say words it gets wrong. Applied to one displayed word at a time, in order.
// The rules live in pronunciations.json so the recorded-voice script (scripts/narrate.py) uses the
// exact same ones. Add a row there when a new short uses a term the voice mispronounces.
import rules from "./pronunciations.json"

const compiled = rules.map(rule => ({ pattern: new RegExp(rule.match, rule.flags), say: rule.say }))

/** The spoken form of one displayed word ("" means: shown, but not read aloud). */
export function say(word: string): string {
  let spoken = word
  for (const { pattern, say } of compiled) spoken = spoken.replace(pattern, say)
  return spoken
}
