# Rust series: shorts plan

Source outline: `~/Coding/blockchain-ecosystem/learning/languages/rust.md` (11 sections, 829 lines).
Plan date: 2026-12-09. **19 shorts, all published 2026-12-09** (dated 2026-11-13 to 2026-12-01). Approved by the owner on 2026-12-09.
This file is blueprint Step 2 (the card plan) for the whole series. Steps 1 and 3–7 run per short.

> **Expanded 2026-12-22 to 30 parts.** New parts were inserted mid-series and the existing parts renumbered. The new parts, their topics and the final order are in `docs/lang-shorts-plan.md`; part numbers below are the original ones.

## 1. Series rules

**Facts.** rust.md is the outline, not a source. Its own header says the crate snippets (serde, tokio, thiserror, alloy) were never compiled. Every fact comes from the sources listed under each short. All 76 source URLs below returned HTTP 200 on 2026-12-09. Step 1 of each short still checks that the page says what the card claims. Facts with no support are dropped.

**Wording to get right:**
- "No data races" is a promise of **safe** Rust only, and it does not rule out race conditions in general (Rustonomicon, "Data Races and Race Conditions"). Say "safe Rust".
- rust.md's "release builds are 10–100x faster" has no source. Say "much faster" (Cargo profiles: the dev profile does not optimise).
- alloy method names change between versions. Check every alloy call against docs.rs for the version in the scratch project (alloy 2.8).

**Dropped from rust.md:** the role counts and the jobs table (private tracker data), the open-issue counts (they change daily), the 4-week schedule, the checkpoint and the resource table (a study plan, not explainer material). The self-check questions are reused as quiz questions.

**Text and code.** Code appears only in figures. Body text is narrated, so it has no symbols and names code in words ("the question mark operator", "a mutable borrow", "the clone method"). Each short reuses rust.md's analogy for that topic.

**Code in figures:** the same conventions as the Go series (see `docs/go-shorts-plan.md` section 1 and the blueprint's "Code in figures"):
- `class="code"` (Fira Code, ligatures off), at least 13px, about 40 characters per line and 9 lines. Longer code becomes a diagram.
- Code window: Panel `#003a32` rect, rx 10. Keywords Lime `#b9e769`, identifiers Lime-white `#e6f5c8`, comments, strings and lifetimes Muted `#c4d8cc`, the bad line Coral `#ff6f59`.
- Escapes: `&#123;` `&#125;` for braces, `&lt;` `&gt;` for angle brackets (generics!), `&amp;` for `&` (borrows!), `&#39;` for the lifetime tick if needed.
- **Every snippet shown compiles** with Rust 1.99 (edition 2024) and passes `cargo clippy`, unless the card is about the compile error, in which case the error text comes from a real run. Crate snippets build in a copy of the scratch project `/tmp/claude-1000/s/318158291327/scratchpad/rust-crates/` (alloy 2.8, tokio 1.54, serde 1.0, serde_json, thiserror 2, anyhow 1).

**Tags.** All parts get `rust`. Parts 5, 13 and 14 add `concurrency`. Parts 15, 17, 18 and 19 add `blockchain`.

**Playlist.** `playlist: { id: rust, part: k }`. Playlist title "Rust", SEO title "Learn Rust for Blockchain Protocol Engineering".

**Dates.** One short per day at 12:00 UTC, Part 1 first: Part *k* is 2026-11-(12 + *k*) for *k* ≤ 18, and Part 19 is 2026-12-01. Every part is built with `draft: true` and published after the source check and build.

**Music.** Continues after Go Part 19 (`focus`, track 1). Part *k* uses track number ((*k* mod 8) + 1):

| Parts | Track |
|---|---|
| 1, 9, 17 | deep-house |
| 2, 10, 18 | chillhop |
| 3, 11, 19 | marimba |
| 4, 12 | lofi-house |
| 5, 13 | acoustic |
| 6, 14 | zen-lullaby-gears |
| 7, 15 | space-star-sequencer |
| 8, 16 | focus |

**Expected pronunciation rules** (confirm by ear, then add to `pronunciations.json`): tokio, serde, rustup, rust-analyzer, Rc → "R C", Arc → "arc", RefCell → "ref cell", mpsc → "M P S C", dyn → "dine", impl → "impl", enum → "ee-num", usize → "U size", u64 → "U sixty-four", thiserror → "this error", nextest → "next test", reth, Agave, Lighthouse, SSZ → "S S Z", RLP → "R L P", borsh, RAII → "R A I I", clippy, proptest → "prop test".

## 2. Coverage map

| rust.md section | Part |
|---|---|
| The big picture, trade-offs vs Go | 1 |
| 1. Setup and cargo | 1 |
| 2.1 Ownership and moves | 2 |
| 2.2 Borrowing | 3 |
| 2.3 Lifetimes | 4 |
| 2.4 Heap pointers and sharing | 5 |
| 3. Structs, enums, pattern matching | 6 |
| 3. Option | 7 |
| 4. Error handling | 8 |
| 5. Traits | 9 |
| 5. Generics, static and dynamic dispatch | 10 |
| 6. Iterators and closures | 11 |
| 7. Modules, crates, workspaces | 12 |
| 8. Async with tokio (concept) | 13 |
| 8. Async with tokio (tools) | 14 |
| 9. serde | 15 |
| 10. Testing | 16 |
| 11.1 The four codebases, 11.4 first alloy program | 17 |
| 11.2 Navigating a large repo | 18 |
| 11.3 Finding a good first issue | 19 |
| Self-check 1–10, Glossary | Quiz questions in parts 2, 3, 4, 5, 6, 8, 10, 13, 18 |

## 3. The shorts

Card 1 is always the cover. The second-to-last card is the quiz (usually 3 questions) and the last is the recap.

### Part 1: rust-why, "Why do protocol teams pick Rust?" (10 cards)
| # | Title | The one idea |
|---|---|---|
| 1 | Cover | A compiler that checks the rules before anything runs. |
| 2 | Rust is a library with strict lending rules. | One owner per book, many readers or one editor. |
| 3 | The rules are checked before the program runs. | Broken rule: compile error. Kept rules: a native binary. |
| 4 | No garbage collector, no pauses. | Memory is freed when its owner is done. |
| 5 | In safe Rust, data races do not compile. | Safe Rust only; race conditions in general still exist. |
| 6 | The price is a slower start. | Weeks, not days. Compare with Go (table). |
| 7 | cargo does the whole job. | new, check, run, test, fmt, clippy, add. |
| 8 | Check often, benchmark only release builds. | cargo check is fast; debug builds are not optimised. |
| 9 | Quick check | 3 questions |
| 10 | Recap | "The compiler argues so production does not." |

Sources: [The Rust Book](https://doc.rust-lang.org/book/), [Hello, Cargo!](https://doc.rust-lang.org/book/ch01-03-hello-cargo.html), [cargo check](https://doc.rust-lang.org/cargo/commands/cargo-check.html), [Cargo profiles](https://doc.rust-lang.org/cargo/reference/profiles.html), [Clippy](https://doc.rust-lang.org/clippy/), [Rustonomicon: data races](https://doc.rust-lang.org/nomicon/races.html), [Book ch 16](https://doc.rust-lang.org/book/ch16-00-concurrency.html), [Rust 2024 edition](https://doc.rust-lang.org/edition-guide/rust-2024/index.html).

### Part 2: rust-ownership, "Who owns a value in Rust?" (10 cards)
| # | Title | The one idea |
|---|---|---|
| 1 | Cover | Every value has exactly one owner. |
| 2 | Every value has one owner. | The three ownership rules. |
| 3 | Handing over a String moves it. | Like handing over a house key: you no longer have it. |
| 4 | Using a moved value will not compile. | The real "use of moved value" error. |
| 5 | Small values are copied instead. | Integers and bools are Copy, like a laminated card. |
| 6 | Clone makes a deep copy on purpose. | It costs something, so it is explicit. |
| 7 | When the owner leaves, the value is dropped. | Memory freed, files closed, locks released (RAII). |
| 8 | Passing to a function is a move too. | Return it back, or lend it instead (next part). |
| 9 | Quick check | Self-check question 1 plus 2 more |
| 10 | Recap | |

Sources: [Book 4.1 What is ownership?](https://doc.rust-lang.org/book/ch04-01-what-is-ownership.html), [E0382](https://doc.rust-lang.org/error_codes/E0382.html), [Copy](https://doc.rust-lang.org/std/marker/trait.Copy.html).

### Part 3: rust-borrowing, "What is Rust's borrowing rule?" (10 cards)
| # | Title | The one idea |
|---|---|---|
| 1 | Cover | Many readers, or one writer. Never both. |
| 2 | A borrow lends a value without giving it away. | The owner keeps it afterwards. |
| 3 | A shared borrow can only read. | Many at once are fine. |
| 4 | A mutable borrow is exclusive. | "mut" here means exclusive access, not just "changeable". |
| 5 | Many readers or one writer, never both. | The rule behind most borrow errors (diagram). |
| 6 | Pushing while holding a reference fails. | The real Vec push error. |
| 7 | Why: push may move the whole list. | The old reference would point at freed memory. |
| 8 | Three ways out. | Finish reading first, copy the value, or use an index. |
| 9 | Quick check | Self-check questions 2 and 9 plus 1 more |
| 10 | Recap | |

Sources: [Book 4.2 References and borrowing](https://doc.rust-lang.org/book/ch04-02-references-and-borrowing.html), [E0502](https://doc.rust-lang.org/error_codes/E0502.html), [Rustonomicon: data races](https://doc.rust-lang.org/nomicon/races.html).

### Part 4: rust-lifetimes, "What is a lifetime in Rust?" (9 cards)
| # | Title | The one idea |
|---|---|---|
| 1 | Cover | A loan with an expiry date. |
| 2 | A reference must not outlive its value. | A library card with an expiry date. |
| 3 | Returning a reference to a local fails. | The local dies when the function ends. |
| 4 | A lifetime is only a label. | It relates loans; it does not make anything live longer. |
| 5 | Usually the compiler fills it in. | Lifetime elision: one reference in, one out. |
| 6 | A struct that borrows needs a lifetime. | Ask: should it own the data instead? |
| 7 | Static means the whole program. | String literals and constants. |
| 8 | Quick check | Self-check question 3 plus 2 more |
| 9 | Recap | |

Sources: [Book 10.3 Validating references with lifetimes](https://doc.rust-lang.org/book/ch10-03-lifetime-syntax.html), [Book 4.2](https://doc.rust-lang.org/book/ch04-02-references-and-borrowing.html).

### Part 5: rust-sharing, "How does Rust share data?" (10 cards)
| # | Title | The one idea |
|---|---|---|
| 1 | Cover | Pointers that own, count and lock. |
| 2 | Box puts one value on the heap. | One owner, just stored elsewhere. |
| 3 | Rc shares a value inside one thread. | A counter of owners; freed when it reaches zero. |
| 4 | Arc is Rc that is safe across threads. | Atomic counting. |
| 5 | RefCell checks borrowing at run time. | Breaking the rule panics instead of failing to compile. |
| 6 | In Rust, the mutex owns the data. | You cannot reach the data without the lock. |
| 7 | Arc and Mutex together: shared, changeable state. | The pattern for state shared by threads or tasks. |
| 8 | Clone to get unstuck, then restructure. | Pitfall: clone everywhere. |
| 9 | Quick check | Self-check question 8 plus 2 more |
| 10 | Recap | |

Sources: [Book ch 15 Smart pointers](https://doc.rust-lang.org/book/ch15-00-smart-pointers.html), [Book 15.4 Rc](https://doc.rust-lang.org/book/ch15-04-rc.html), [Book 15.5 RefCell](https://doc.rust-lang.org/book/ch15-05-interior-mutability.html), [Book 16.3 Shared state](https://doc.rust-lang.org/book/ch16-03-shared-state.html), [Arc](https://doc.rust-lang.org/std/sync/struct.Arc.html), [Mutex](https://doc.rust-lang.org/std/sync/struct.Mutex.html).

### Part 6: rust-enums, "Why do Rust developers love enums?" (10 cards)
| # | Title | The one idea |
|---|---|---|
| 1 | Cover | A multiple-choice form where each choice has its own boxes. |
| 2 | A struct is a form with named boxes. | Like Go. |
| 3 | An enum is one choice out of several. | Each variant carries its own data: Block, Reorg, Tick. |
| 4 | match handles every choice. | The clerk who must deal with every option on the form. |
| 5 | Forget a variant and it will not build. | The real "non-exhaustive patterns" error. |
| 6 | A new variant points at every place to update. | Why protocol clients with many message types use enums. |
| 7 | A catch-all arm hides new variants. | Pitfall: underscore arms. |
| 8 | Make illegal states unrepresentable. | The hash lives only in the Block variant. |
| 9 | Quick check | Self-check question 4 plus 2 more |
| 10 | Recap | |

Sources: [Book ch 6 Enums](https://doc.rust-lang.org/book/ch06-00-enums.html), [Book 6.2 match](https://doc.rust-lang.org/book/ch06-02-match.html), [Book ch 5 Structs](https://doc.rust-lang.org/book/ch05-01-defining-structs.html).

### Part 7: rust-option, "How does Rust replace null?" (8 cards)
| # | Title | The one idea |
|---|---|---|
| 1 | Cover | A box that says "something" or "nothing". |
| 2 | Rust has no null. | Option is Some(value) or None. |
| 3 | You must handle None to get the value. | The compiler will not let you skip it. |
| 4 | if let handles the one case you care about. | |
| 5 | Pick a default, or leave early. | unwrap_or and let-else. |
| 6 | unwrap panics on None. | Fine in tests; reviewers remove it from protocol code (clippy can deny it). |
| 7 | Quick check | 3 questions |
| 8 | Recap | |

Sources: [Book 6.1 Defining an enum (Option)](https://doc.rust-lang.org/book/ch06-01-defining-an-enum.html), [Book 6.3 if let](https://doc.rust-lang.org/book/ch06-03-if-let.html), [Option](https://doc.rust-lang.org/std/option/enum.Option.html), [let-else](https://doc.rust-lang.org/rust-by-example/flow_control/let_else.html), [Clippy lints](https://rust-lang.github.io/rust-clippy/master/index.html).

### Part 8: rust-errors, "How does Rust handle errors?" (11 cards)
| # | Title | The one idea |
|---|---|---|
| 1 | Cover | The receipt is part of the type. |
| 2 | Result is Ok or Err. | Like Go's returned error, but the compiler makes you look. |
| 3 | The question mark passes failure up. | Replaces "if err is not nil, return it". |
| 4 | Errors are enums you can match. | Http, Hex, NotFound. |
| 5 | From lets the question mark convert errors. | A parse error becomes your error type. |
| 6 | thiserror writes the boilerplate for libraries. | Precise, matchable error types. |
| 7 | anyhow is for applications. | Add context and print. |
| 8 | The question mark needs a Result to return into. | main must return a Result to use it. |
| 9 | A boxed error everywhere loses detail. | Pitfall: you can no longer match variants. |
| 10 | Quick check | Self-check question 5 plus 2 more |
| 11 | Recap | |

Sources: [Book ch 9 Error handling](https://doc.rust-lang.org/book/ch09-00-error-handling.html), [Book 9.2 Result](https://doc.rust-lang.org/book/ch09-02-recoverable-errors-with-result.html), [thiserror](https://docs.rs/thiserror/latest/thiserror/), [anyhow](https://docs.rs/anyhow/latest/anyhow/).

### Part 9: rust-traits, "What is a Rust trait?" (10 cards)
| # | Title | The one idea |
|---|---|---|
| 1 | Cover | A job description you sign up for on purpose. |
| 2 | A trait is a job description. | Like a Go interface. |
| 3 | A type signs up explicitly. | impl Chain for Eth. |
| 4 | A trait can ship default behaviour. | Override it when you need to. |
| 5 | Derive writes the common traits for you. | Debug, Clone, PartialEq, Hash. |
| 6 | Standard traits you meet everywhere. | Display, From, Default, Iterator, Send and Sync. |
| 7 | You can only implement what you own. | The orphan rule. |
| 8 | Wrap a foreign type to add a trait. | The newtype pattern: an address as 20 bytes. |
| 9 | Quick check | 3 questions |
| 10 | Recap | |

Sources: [Book 10.2 Traits](https://doc.rust-lang.org/book/ch10-02-traits.html), [Derivable traits](https://doc.rust-lang.org/book/appendix-03-derivable-traits.html), [Reference: implementations](https://doc.rust-lang.org/reference/items/implementations.html), [Rust by Example: newtype](https://doc.rust-lang.org/rust-by-example/generics/new_types.html).

### Part 10: rust-generics, "Generics or dyn in Rust?" (10 cards)
| # | Title | The one idea |
|---|---|---|
| 1 | Cover | One copy per type, or one copy for all. |
| 2 | A generic function works for any type with the job. | A trait bound. |
| 3 | The compiler writes one copy per type. | Monomorphisation: no cost at run time. |
| 4 | dyn picks the method at run time. | A table lookup, like a Go interface value. |
| 5 | dyn lets one list hold mixed types. | Boxed trait objects. |
| 6 | When to pick which. | Table. Start with generics. |
| 7 | Read trait bounds as a checklist. | Clone, Send, Sync, static. |
| 8 | Big Rust clients are built on traits. | reth's node components; Lighthouse's EthSpec. |
| 9 | Quick check | Self-check question 6 plus 2 more |
| 10 | Recap | |

Sources: [Book 10.1 Generic data types](https://doc.rust-lang.org/book/ch10-01-syntax.html), [Book 10.2 Traits](https://doc.rust-lang.org/book/ch10-02-traits.html), [Book 18.2 Trait objects](https://doc.rust-lang.org/book/ch18-02-trait-objects.html), [reth](https://github.com/paradigmxyz/reth), [Lighthouse](https://github.com/sigp/lighthouse).

### Part 11: rust-iterators, "How do Rust iterators work?" (10 cards)
| # | Title | The one idea |
|---|---|---|
| 1 | Cover | A conveyor belt with stations. |
| 2 | An iterator is a conveyor belt. | filter, map, sum. |
| 3 | Nothing moves until the end pulls. | Lazy: map alone does nothing. |
| 4 | Three ways to walk a collection. | iter, iter_mut, into_iter. |
| 5 | collect builds what the type asks for. | A Vec, a HashMap, a String. |
| 6 | Collect into a Result to stop at the first error. | Parse all or fail. |
| 7 | A closure carries variables along. | A small unnamed function. |
| 8 | Chains cost the same as loops. | Zero-cost abstraction; past five stages, use a loop. |
| 9 | Quick check | 3 questions |
| 10 | Recap | |

Sources: [Book ch 13](https://doc.rust-lang.org/book/ch13-00-functional-features.html), [Book 13.1 Closures](https://doc.rust-lang.org/book/ch13-01-closures.html), [Book 13.2 Iterators](https://doc.rust-lang.org/book/ch13-02-iterators.html), [Iterator](https://doc.rust-lang.org/std/iter/trait.Iterator.html).

### Part 12: rust-crates, "How is a Rust project organised?" (11 cards)
| # | Title | The one idea |
|---|---|---|
| 1 | Cover | Books, chapters and a shelf. |
| 2 | A crate is a book, a module is a chapter. | |
| 3 | Cargo.toml is the cover. | Name, version, dependencies. |
| 4 | Everything is private until marked pub. | Fields too. |
| 5 | A re-export gives users a shorter path. | pub use. |
| 6 | A workspace is a shelf built together. | Many crates, one lock file, one target folder. |
| 7 | Features switch parts on and off. | |
| 8 | Crates cannot depend on each other in a circle. | Put shared types in a leaf crate. |
| 9 | Build one crate at a time. | cargo check -p; large repos compile slowly. |
| 10 | Quick check | 3 questions |
| 11 | Recap | |

Sources: [Book ch 7](https://doc.rust-lang.org/book/ch07-00-managing-growing-projects-with-packages-crates-and-modules.html), [Book 14.3 Workspaces](https://doc.rust-lang.org/book/ch14-03-cargo-workspaces.html), [Cargo workspaces](https://doc.rust-lang.org/cargo/reference/workspaces.html), [Cargo features](https://doc.rust-lang.org/cargo/reference/features.html).

### Part 13: rust-async, "How does async Rust work?" (10 cards)
| # | Title | The one idea |
|---|---|---|
| 1 | Cover | A waiter who serves other tables while the kitchen cooks. |
| 2 | Async is a waiter with many tables. | |
| 3 | An async function returns a future. | A paused job that does nothing until awaited. |
| 4 | await means "serve someone else meanwhile". | |
| 5 | You choose the runtime. | Go has one built in; Rust uses a library, usually tokio. |
| 6 | spawn starts a task. | Like the go keyword. |
| 7 | Blocking inside async starves the others. | The std sleep bug. |
| 8 | Move blocking work aside. | spawn_blocking. |
| 9 | Quick check | Self-check question 7 plus 2 more |
| 10 | Recap | |

Sources: [Book ch 17 Async](https://doc.rust-lang.org/book/ch17-00-async-await.html), [Tokio tutorial](https://tokio.rs/tokio/tutorial), [Tokio: spawning](https://tokio.rs/tokio/tutorial/spawning), [spawn_blocking](https://docs.rs/tokio/latest/tokio/task/fn.spawn_blocking.html).

### Part 14: rust-tokio, "How do tokio tasks work together?" (11 cards)
| # | Title | The one idea |
|---|---|---|
| 1 | Cover | Go's tools, with ownership. |
| 2 | join runs two calls at once and waits for both. | |
| 3 | Channels pass values between tasks. | mpsc: many senders, one receiver. |
| 4 | Dropping every sender closes the channel. | The receiver loop ends. |
| 5 | select takes whichever finishes first. | Like Go's select. |
| 6 | A timeout is just a wrapper. | |
| 7 | Go to tokio, side by side. | Table. |
| 8 | Do not hold a std lock across await. | The task can no longer be spawned. |
| 9 | Dropping a future cancels it. | Mind cancel safety in select. |
| 10 | Quick check | 3 questions |
| 11 | Recap | |

Sources: [Tokio: channels](https://tokio.rs/tokio/tutorial/channels), [Tokio: select](https://tokio.rs/tokio/tutorial/select), [Tokio: shared state](https://tokio.rs/tokio/tutorial/shared-state), [Tokio tutorial](https://tokio.rs/tokio/tutorial).

### Part 15: rust-serde, "How does Rust read JSON?" (10 cards)
| # | Title | The one idea |
|---|---|---|
| 1 | Cover | A phrasebook you write once. |
| 2 | serde is a translator with one phrasebook. | Derive once, any format. |
| 3 | Rename fields to match the JSON. | camelCase parentHash to snake_case. |
| 4 | Option fields can be missing. | default. |
| 5 | Skip empty fields when writing. | skip_serializing_if. |
| 6 | Chain numbers arrive as hex text. | Custom parsing, or alloy's ready types. |
| 7 | Blockchains use other formats too. | SSZ, RLP, borsh: the same derive pattern. |
| 8 | Untrusted input can ask for huge lists. | A denial of service risk. |
| 9 | Quick check | 3 questions |
| 10 | Recap | |

Sources: [serde.rs](https://serde.rs/), [Container attributes](https://serde.rs/attributes.html), [Field attributes](https://serde.rs/field-attrs.html), [Enum representations](https://serde.rs/enum-representations.html), [docs.rs alloy](https://docs.rs/alloy/latest/alloy/).

### Part 16: rust-testing, "How do you test Rust code?" (11 cards)
| # | Title | The one idea |
|---|---|---|
| 1 | Cover | Tests live next to the code. |
| 2 | Unit tests sit in the same file. | Compiled only for tests. |
| 3 | Assert the value, or the error variant. | assert_eq and matches. |
| 4 | Expect a panic on purpose. | should_panic. |
| 5 | Integration tests use only the public API. | The tests folder. |
| 6 | Examples in docs are tests too. | Doc tests run with cargo test. |
| 7 | Async tests need a runtime. | tokio test. |
| 8 | Protocol code goes further. | Property tests, fuzzing, benchmarks, nextest. |
| 9 | Run what CI runs before you push. | fmt, clippy, tests, from CONTRIBUTING. |
| 10 | Quick check | 3 questions |
| 11 | Recap | |

Sources: [Book ch 11](https://doc.rust-lang.org/book/ch11-00-testing.html), [Book 11.3 Test organization](https://doc.rust-lang.org/book/ch11-03-test-organization.html), [Documentation tests](https://doc.rust-lang.org/rustdoc/write-documentation/documentation-tests.html), [cargo-nextest](https://nexte.st/), [cargo fuzz](https://rust-fuzz.github.io/book/cargo-fuzz.html), [proptest](https://docs.rs/proptest/latest/proptest/).

### Part 17: rust-protocol-repos, "Which Rust codebases run blockchains?" (9 cards)
| # | Title | The one idea |
|---|---|---|
| 1 | Cover | Four codebases worth reading. |
| 2 | alloy is the Rust toolkit for Ethereum. | Types, RPC clients, ABI. The best first read. |
| 3 | reth is an Ethereum execution client. | Modular, built on alloy. |
| 4 | Lighthouse is an Ethereum consensus client. | Beacon node and validator client. |
| 5 | Agave is the main Solana validator. | Many crates that map to the architecture. |
| 6 | A first alloy program reads the chain head. | Checked against alloy 2.8. |
| 7 | Method names change between versions. | Trust docs.rs over old examples. |
| 8 | Quick check | 3 questions |
| 9 | Recap | |

Sources: [alloy](https://github.com/alloy-rs/alloy), [alloy.rs](https://alloy.rs), [docs.rs alloy](https://docs.rs/alloy/latest/alloy/), [reth](https://github.com/paradigmxyz/reth), [reth.rs](https://reth.rs), [Lighthouse](https://github.com/sigp/lighthouse), [Agave](https://github.com/anza-xyz/agave).

### Part 18: rust-read-a-repo, "How do you read a huge Rust repo?" (10 cards)
| # | Title | The one idea |
|---|---|---|
| 1 | Cover | A map, a routine and one flow. |
| 2 | Start with README and CONTRIBUTING. | Build, test and lint commands. |
| 3 | List the crates to guess the architecture. | The workspace Cargo.toml. |
| 4 | Read the central trait first. | Its methods are the architecture in 30 lines. |
| 5 | Pick one flow and follow it. | A request or an event, end to end. |
| 6 | Find the entry point by its text. | rg for an error message or RPC method name. |
| 7 | Let rust-analyzer walk the calls. | Go to definition, find references, implementations. |
| 8 | Tests and examples show intended use. | cargo doc for the type index. |
| 9 | Quick check | Self-check question 10 plus 2 more |
| 10 | Recap | |

Sources: [rust-analyzer](https://rust-analyzer.github.io/), [ripgrep](https://github.com/BurntSushi/ripgrep), [rustdoc](https://doc.rust-lang.org/rustdoc/), [reth CONTRIBUTING](https://github.com/paradigmxyz/reth/blob/main/CONTRIBUTING.md), [Lighthouse CONTRIBUTING](https://github.com/sigp/lighthouse/blob/stable/CONTRIBUTING.md), [Cargo workspaces](https://doc.rust-lang.org/cargo/reference/workspaces.html).

### Part 19: rust-first-pr, "How do you land a first Rust PR?" (10 cards, finale)
| # | Title | The one idea |
|---|---|---|
| 1 | Cover | Small, tested, and talked about first. |
| 2 | Start from a good first issue label. | Each repo has one. |
| 3 | Skip claimed and stale issues. | Read the last comments. |
| 4 | Prefer small, testable work. | Docs, tests, lints, error messages; not consensus code first. |
| 5 | Comment before you start. | Say your plan, ask one concrete question. |
| 6 | Follow CONTRIBUTING to the letter. | Including any AI-use policy the repo states. |
| 7 | Keep the PR small, with tests, CI green. | |
| 8 | Reply to review quickly and politely. | Two small merged PRs beat one big abandoned one. |
| 9 | Quick check | 3 questions |
| 10 | Recap | Series finale: what the 19 parts covered. |

Sources: [reth CONTRIBUTING](https://github.com/paradigmxyz/reth/blob/main/CONTRIBUTING.md), [Lighthouse CONTRIBUTING](https://github.com/sigp/lighthouse/blob/stable/CONTRIBUTING.md), [Agave CONTRIBUTING](https://github.com/anza-xyz/agave/blob/master/CONTRIBUTING.md), [alloy CONTRIBUTING](https://github.com/alloy-rs/alloy/blob/main/CONTRIBUTING.md).

## 4. Production sequence

| Step | What | Gate |
|---|---|---|
| A | Register the `rust` playlist; add pronunciation rules | Build passes |
| B | **Batch 1, ownership:** parts 1–5, built in parallel | Every card screenshot clean, snippets compiled |
| C | **Batch 2, the language:** parts 6–12 | Same |
| D | **Batch 3, async, data, tests and repos:** parts 13–19 | Same |
| E | Narrate each part, build, `check-site.py`, share images (`npm run og:shorts`), publish to main | Build and checks pass |

Tooling (2026-12-09): Rust 1.99 (`~/.cargo/bin`), a crate scratch project with alloy 2.8, tokio 1.54, serde 1.0, thiserror 2 and anyhow 1, `.venv-tts` with Kokoro, ffmpeg, espeak-ng.
