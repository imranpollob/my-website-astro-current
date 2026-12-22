# Go and Rust: the parts added on 2026-12-22

The Go and Rust playlists began as career tracks (blockchain infrastructure in Go, protocol engineering in Rust). A review on 2026-12-22 found they skip language basics a learner needs. The owner approved adding **8 Go parts and 11 Rust parts**, inserted where they belong, so each playlist reads as one complete course. Go grows from 19 to 27 parts, Rust from 19 to 30.

- The existing shorts were renumbered in commit `4a713ab`. They keep their dates and slugs.
- A new part takes the **date of the part it follows, with a later time**, so the feed and the playlist both stay in order.
- Builders follow `docs/lang-builder-brief.md`. The series rules in `docs/go-shorts-plan.md` and `docs/rust-shorts-plan.md` section 1 still apply.

## Final order

Go (new parts in bold): 1 go-why, 2 go-modules-packages, 3 go-types, 4 go-slices, 5 go-maps-loops, **6 go-strings**, **7 go-enums-switch**, 8 go-functions-methods, **9 go-closures**, 10 go-interfaces, **11 go-embedding**, **12 go-type-switch**, **13 go-generics**, 14 go-errors, **15 go-io**, 16 go-goroutines-channels, 17 go-sync, 18 go-context-select, 19 go-worker-pool, 20 go-json-rpc, 21 go-postgres, 22 go-testing, **23 go-performance**, 24 go-ethereum, 25 go-reorg-safe, 26 go-observability, 27 go-blockchain-service.

Rust (new parts in bold): 1 rust-why, **2 rust-basics**, 3 rust-ownership, 4 rust-borrowing, **5 rust-strings**, **6 rust-structs**, 7 rust-lifetimes, 8 rust-sharing, 9 rust-enums, 10 rust-option, **11 rust-patterns**, **12 rust-collections**, 13 rust-errors, **14 rust-integers**, 15 rust-traits, 16 rust-generics, **17 rust-advanced-traits**, **18 rust-closures**, 19 rust-iterators, **20 rust-macros**, 21 rust-crates, **22 rust-threads**, **23 rust-unsafe**, 24 rust-async, 25 rust-tokio, 26 rust-serde, 27 rust-testing, 28 rust-protocol-repos, 29 rust-read-a-repo, 30 rust-first-pr.

## The new parts

Each entry gives the part, date, music, title idea, what to teach, the neighbours to read first, and what the existing parts already cover (do not reteach it; point to it in one sentence).

### Go Part 6: go-strings (2026-10-29T15:00:00Z, marimba)
"Why is a Go string not a list of characters?" A string is read-only bytes; `len` counts bytes; UTF-8 and runes; indexing gives a byte; `range` over a string gives runes with their byte offsets; converting to `[]byte` or `[]rune` copies; slicing in the middle of a character; building strings with `strings.Builder` instead of `+` in a loop; a few everyday `strings` functions. Watch out: `s[i]` on non-ASCII text.
Read first: Parts 4 (slices) and 5 (maps and loops). Already covered: slices share their backing array (Part 4); `for` and `range` (Part 5).
Sources: Go blog "Strings, bytes, runes and characters in Go", the language spec (string types, conversions, for statements), `strings` and `unicode/utf8` package docs.

### Go Part 7: go-enums-switch (2026-10-29T18:00:00Z, focus)
"How does Go do enums and switch?" `if` with a short statement; `switch` with no automatic fallthrough, several values in one case, and `switch` with no condition as a clean if-else chain; `fallthrough` exists but is rare; enums as typed constants with `iota`; giving an enum a `String` method (the `stringer` tool generates it); `break` inside a `switch` inside a `for` leaves only the switch, so use a label. Watch out: a missing case gives no warning; start an enum at an "unknown" zero value.
Read first: Parts 3 (types: zero values, constants) and 5 (loops). Already covered: constants are fixed when you compile (Part 3), the one loop keyword (Part 5).
Sources: the spec (switch statements, iota, constants), Effective Go (switch), Tour of Go (flow control), `golang.org/x/tools/cmd/stringer` docs.

### Go Part 9: go-closures (2026-10-30T16:00:00Z, chillhop)
"How do Go functions remember things?" Functions are values (store, pass, return); anonymous functions; a closure captures variables, not copies (a counter generator); variadic functions and spreading a slice with `...`; method values (`obj.Method` as a function value); `defer` evaluates its arguments right away but a deferred closure reads variables at the end; the functional options pattern as a real use.
Read first: Parts 8 (functions and methods) and 5 (the Go 1.22 loop variable card). Already covered: multiple results, `defer` basics, receivers (Part 8); each loop turn gets its own variable (Part 5).
Sources: Tour of Go (function values, closures), the spec (function literals, passing arguments to ... parameters, method values), Effective Go (defer), Go blog "Fixing for loops in Go 1.22".

### Go Part 11: go-embedding (2026-10-31T15:00:00Z, deep-house)
"How does Go reuse code without inheritance?" Struct embedding; promoted fields and methods; it is composition, not inheritance: the outer type's method hides the inner one, but the inner type's methods never call the outer's (no virtual dispatch); embedding interfaces in interfaces (`io.ReadWriter`); embedding an interface in a struct to override one method; name clashes at the same depth are a compile error when used. Watch out: embedding `sync.Mutex` exports `Lock` and `Unlock` to every caller; a nil embedded interface panics when called.
Read first: Parts 8 (methods) and 10 (interfaces). Already covered: interfaces are satisfied implicitly, accept interfaces return structs (Part 10).
Sources: Effective Go (embedding), the spec (struct types, selectors, promoted methods), `io` package docs.

### Go Part 12: go-type-switch (2026-10-31T18:00:00Z, focus)
"How do you get the real type out of an interface?" `any`; a type assertion; the comma-ok form, and the panic without it; the type switch; the `fmt.Stringer` interface and the formatting verbs `%v`, `%+v`, `%#v`, `%T`, `%q`; why a big type switch often means a missing method on the interface.
Read first: Parts 10 (interfaces) and 11 (embedding). Already covered: a nil pointer inside an interface is not nil (Part 10). Do not reteach `errors.As` (Part 14 covers it).
Sources: Tour of Go (type assertions, type switches, Stringers), the spec (type assertions, type switches), `fmt` package docs.

### Go Part 13: go-generics (2026-10-31T21:00:00Z, zen-lullaby-gears)
"When should you use Go generics?" Type parameters on functions; constraints: `any`, `comparable`, `cmp.Ordered`, unions and the `~` tilde; type inference; generic types (`Stack[T]`); the `slices` and `maps` packages as everyday generics; when an interface is the better tool; generic methods, new in Go 1.27 (methods may now declare their own type parameters; see the Go 1.27 release notes).
Read first: Parts 10 (interfaces: its last card introduces generics) and 12. Go deeper than Part 10's one card.
Sources: Go tutorial "Getting started with generics", Go blog "An Introduction To Generics" and "When To Use Generics", the spec (type parameters, constraints), `cmp`, `slices` and `maps` docs.

### Go Part 15: go-io (2026-11-01T16:00:00Z, space-star-sequencer)
"Why is io.Reader everywhere in Go?" The `io.Reader` and `io.Writer` contracts (Read fills a buffer and returns n and an error; `io.EOF` means done); one interface fits files, network bodies, `strings.Reader`, `bytes.Buffer`; wrapping readers like pipes (`bufio.Scanner` for lines, gzip, `io.TeeReader`, `io.LimitReader`); `io.Copy` streams without loading everything; close what you open. Watch out: use the n bytes before you check the error; `io.ReadAll` on an unbounded body.
Read first: Parts 10, 11 and 14 (errors). Already covered: `errors.Is` (Part 14), close the response body (Part 20).
Sources: `io`, `bufio`, `bytes`, `strings`, `compress/gzip` package docs; Effective Go; Tour of Go (Readers).

### Go Part 23: go-performance (2026-11-08T16:00:00Z, focus)
"How do you make Go code faster?" Measure first: benchmarks with `-benchmem` (point to Part 22 for writing them); CPU and memory profiles with pprof; reading allocations; escape analysis with `-gcflags=-m` (what moves to the heap and why); preallocating slices and maps; `strings.Builder`; `sync.Pool` for hot temporary buffers; the garbage collector and `GOGC` / `GOMEMLIMIT`. Show numbers you measured on this machine, labelled as one run; never invent speedups.
Read first: Parts 4 (slices, capacity), 22 (testing: benchmarks) and 26 (observability). Already covered: writing a benchmark (Part 22).
Sources: Go docs "Diagnostics", "A Guide to the Go Garbage Collector", `runtime/pprof` and `testing` docs, Go blog "Profiling Go Programs".

### Rust Part 2: rust-basics (2026-11-13T16:00:00Z, space-star-sequencer)
"What does everyday Rust look like?" `let` and immutability by default; `mut`; shadowing (and how it differs from `mut`); scalar types (`i32`, `u64`, `usize`, `f64`, `bool`, `char`) and type inference; functions with typed parameters; expressions and statements (a block's last line without a semicolon is its value); `if` as an expression; `loop` that breaks with a value, `while`, `for` over a range; constants. Keep integer overflow to one sentence (Part 14 covers it).
Read first: Parts 1 and 3 (ownership). Already covered: Cargo and the build tools (Part 1).
Sources: The Rust Book chapter 3, the Rust Reference (statements and expressions, types), Rust by Example.

### Rust Part 5: rust-strings (2026-11-15T15:00:00Z, zen-lullaby-gears)
"Why does Rust have two kinds of string?" `String` owns its text; `&str` is a borrowed view; a string literal is a `&str` that lives for the whole program; a `&String` turns into `&str` automatically, so take `&str` parameters; slices `&[T]` of arrays and vectors work the same way; UTF-8: `len` counts bytes, `s[0]` does not compile, `.chars()`, slicing in the middle of a character panics; building with `push_str` and `format!`; `+` moves the left string.
Read first: Parts 3 (ownership) and 4 (borrowing). Already covered: move, clone, shared and mutable borrows (Parts 3 and 4).
Sources: The Rust Book chapters 4.3 (slices) and 8.2 (strings), `std::string::String` and `str` docs.

### Rust Part 6: rust-structs (2026-11-15T18:00:00Z, deep-house)
"How do Rust types get their own methods?" Defining a struct; field init shorthand and struct update syntax; tuple structs and unit structs; `impl` blocks; methods taking `&self`, `&mut self` or `self` (consumes it), and what each means for the caller; associated functions like `new`; `Self`; printing with `#[derive(Debug)]` (traits come in Part 15). Watch out: a method taking `self` moves the value.
Read first: Parts 3, 4 and 5. Then Part 9 (enums), whose first card says "a struct is a form with named boxes": that card stays; this part comes first and goes deeper.
Sources: The Rust Book chapter 5, the Rust Reference (structs, associated items).

### Rust Part 11: rust-patterns (2026-11-19T15:00:00Z, lofi-house)
"What can a Rust pattern match?" Matching tuples; destructuring structs, enums and references; match guards; ranges and `|`; binding with `@`; ignoring with `_` and `..`; `let else`; `while let`; the `matches!` macro; refutable and irrefutable patterns (why `let Some(x) = opt;` does not compile).
Read first: Parts 9 (enums: match, exhaustiveness) and 10 (Option: `if let`). Already covered: match must cover every variant, catch-all arms (Part 9); `if let` (Part 10).
Sources: The Rust Book chapter 19 (patterns), the Rust Reference (patterns, let-else).

### Rust Part 12: rust-collections (2026-11-19T18:00:00Z, acoustic)
"Which Rust collection should you use?" `Vec`: push, indexing panics while `.get` returns an Option, iterating by reference or mutable reference; `HashMap`: insert, `get` returns an Option, the `entry` API for counting; `HashSet`; `BTreeMap` when you need sorted keys; `VecDeque` for a queue. Inserting a `String` moves it into the map.
Read first: Parts 4 (borrowing: pushing while holding a reference fails) and 10 (Option). Already covered: the push-while-borrowed error (Part 4).
Sources: The Rust Book chapter 8, `std::collections` module docs (including its "when should you use which collection" section).

### Rust Part 14: rust-integers (2026-11-20T16:00:00Z, marimba)
"What happens when a Rust number overflows?" Fixed-width integer types; overflow panics in debug builds and wraps silently in release builds by default (Cargo's `overflow-checks`); `checked_`, `wrapping_`, `saturating_` and `overflowing_` methods; `as` casts truncate silently, `TryFrom` / `try_into` return a Result; integer division truncates, division by zero panics; why blockchain code uses 256-bit integers (U256 in alloy's primitives) and checked math for balances.
Read first: Parts 2 (basics), 10 (Option) and 13 (errors: Result). Already covered: Option and Result handling (Parts 10 and 13).
Sources: The Rust Book chapter 3.2 (integer overflow), the Rust Reference (arithmetic overflow), Cargo profiles docs (`overflow-checks`), `std` primitive integer docs, `TryFrom` docs.

### Rust Part 17: rust-advanced-traits (2026-11-22T15:00:00Z, focus)
"Which traits make a Rust type feel built-in?" Associated types (`Iterator`'s `Item`) and why they differ from generic parameters; operator overloading with `std::ops::Add`; `Display` against `Debug`; `From` and `Into` (implement `From`, get `Into` free); `Default`; `PartialEq`, `Eq`, `Hash`, `Ord` and why a map key needs them; supertraits in one card.
Read first: Parts 15 (traits) and 16 (generics). Already covered: derive, the common standard traits in one card, the orphan rule (Part 15). Go deeper; do not reteach.
Sources: The Rust Book chapter 20.2 (advanced traits) and 10.2, `std::ops`, `std::fmt`, `std::convert` docs.

### Rust Part 18: rust-closures (2026-11-22T18:00:00Z, space-star-sequencer)
"How do Rust closures capture their world?" Closure syntax; capture by shared borrow, mutable borrow or move, chosen by what the body does; the `Fn`, `FnMut` and `FnOnce` traits; the `move` keyword; taking closures as `impl Fn` parameters and returning them (`impl Fn`, `Box<dyn Fn>`); closures with `sort_by_key` and other everyday APIs.
Read first: Parts 16 (generics: `impl Trait`) and 19 (iterators, which has one closure card). This part comes before iterators and goes deeper.
Sources: The Rust Book chapter 13.1, the Rust Reference (closure expressions, closure types), `std::ops::Fn` docs.

### Rust Part 20: rust-macros (2026-11-23T16:00:00Z, deep-house)
"What is a Rust macro doing?" A macro writes code at compile time; why `println!`, `vec!` and `format!` are macros (any number of arguments, checked format strings); `macro_rules!` with a pattern and a repetition; derive macros (`#[derive(Debug)]`, serde's `Serialize`); attribute macros like `#[test]` and `#[tokio::main]` as an idea; hygiene in one sentence; prefer a function when a function works.
Read first: Parts 15 (traits: derive) and 21 (crates). Already covered: derive writes common traits (Part 15).
Sources: The Rust Book chapter 20.5 (macros), The Little Book of Rust Macros, the Rust Reference (macros by example, procedural macros).

### Rust Part 22: rust-threads (2026-11-24T15:00:00Z, chillhop)
"How do Rust threads stay safe?" `std::thread::spawn` with a `move` closure; `join` and what it returns when the thread panicked; scoped threads (`std::thread::scope`) that borrow local data without Arc; channels (`std::sync::mpsc`, several senders, one receiver); the `Send` and `Sync` marker traits and the real compile error when an `Rc` crosses threads. Point to Part 8 for Arc and Mutex.
Read first: Parts 8 (sharing: Arc, Mutex, one `thread::spawn` example) and 18 (closures: move). Already covered: Arc, Mutex, Arc with Mutex (Part 8).
Sources: The Rust Book chapter 16, `std::thread` and `std::sync::mpsc` docs, the Rustonomicon (Send and Sync).

### Rust Part 23: rust-unsafe (2026-11-24T18:00:00Z, focus)
"What does unsafe Rust actually allow?" The five extra powers (dereference a raw pointer, call an unsafe function, use a mutable static, implement an unsafe trait, read union fields); unsafe does not switch off the borrow checker; raw pointers; wrapping unsafe code in a safe function (`split_at_mut`); calling C through `extern "C"`; `SAFETY` comments; `unsafe impl Send`; Miri as a checker; why protocol clients keep unsafe small and reviewed.
Read first: Parts 4 (borrowing) and 22 (threads: Send and Sync).
Sources: The Rust Book chapter 20.1 (unsafe Rust), the Rustonomicon, the Rust Reference (unsafety, behavior considered undefined), Miri's README.
