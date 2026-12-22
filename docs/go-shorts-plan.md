# Go series: final shorts plan

Source outline: `~/Coding/blockchain-ecosystem/learning/languages/go.md` (11 steps, 1,429 lines).
Plan date: 2026-12-09. **19 shorts, 199 cards, 161 figures.** Part 1 (go-why) is published; parts 2–19 are in production.
This file is blueprint Step 2 (the card plan) for the whole series. Steps 1 and 3–7 run per short.

> **Expanded 2026-12-22 to 27 parts.** New parts were inserted mid-series and the existing parts renumbered. The new parts, their topics and the final order are in `docs/lang-shorts-plan.md`; part numbers below are the original ones.

## 1. Series rules

**Facts.** go.md is the outline, not a source: its header says its fragments were never compiled. Every fact comes from the sources listed under each short. All 62 source URLs below returned HTTP 200 on 2026-12-09. Step 1 of each short still checks that the page says what the card claims. Facts with no support are dropped.

**Already checked against sources:**
- Go 1.23 release notes: unreferenced timers are now garbage collected, so go.md's "`time.After` in a hot loop" pitfall is **dropped**.
- Go blog (maps) and the spec say map iteration order is "not specified and not guaranteed". So the card says "never count on it", not "random on purpose".
- Go FAQ "Why is my nil error value not equal to nil?" supports the typed-nil card.
- The ethereum.org JSON-RPC docs support "hex with no leading zeros".

**Dropped from go.md:** the role counts (private tracker data), the "10,000 blocks" log limit (varies by provider), and the 12-day schedule, checkpoint and resource table (a study plan, not explainer material). The self-check questions are reused as quiz questions.

**Text and code.** Code appears only in figures. Body text is narrated, so it has no symbols and names code in words ("wrap it with the w verb", "the errors Is function"). Each short reuses go.md's analogy for that topic.

**Code in figures** (conventions; item A in section 4 must pass first):
- `class="code"` on the text or its group (Fira Code, ligatures off; see the blueprint's "Code in figures"), at least 13px. That allows about 40 characters per line and 9 lines. Longer code becomes a diagram.
- Code window: a Panel `#003a32` rect with rx 10. Keywords in Lime `#b9e769`, identifiers in Lime-white `#e6f5c8`, comments and strings in Muted `#c4d8cc`, and the bad line in Coral `#ff6f59`.
- Indent with x offsets (one level = +16px). SVG collapses leading spaces.
- Escapes: `&#123;` and `&#125;` for braces, `&lt;` for `<`, `&amp;` for `&`.
- Every snippet shown compiles and passes `go vet` on Go 1.27.5 before it is drawn.

**Tags.** All parts get `go`. Parts 9–12 add `concurrency`. Parts 13, 16, 17 and 19 add `blockchain`.

**Order, dates and music.** (Dates superseded on 2026-12-09: all shorts were re-dated one per day, Identity and Access from 2026-10-01, Web App Security from 2026-10-14, Go Part 1 on 2026-10-25 to Part 19 on 2026-11-12. The feed now shows a series in part order; see the blueprint.) Originally "Next short" went to the next older short, so Part 1 had to be the newest.
- Every part is built with `draft: true`, then published (`draft: false`) once it passes the source check and the build.
- Day D is 2026-12-10 (fixed when Part 1 was published early). Part *k* gets `2026-12-10T(20 − k):00:00Z`: Part 1 at 19:00, Part 2 at 18:00, Part 19 at 01:00. All are newer than every non-Go short (newest: 2026-12-05T22:00Z).
- Every part sets `playlist: { id: go, part: k }`, so it shows in the Go playlist on /shorts/ and is labelled "Go · Part k".
- Music rotates oldest first, starting after the newest existing short's track (`threat-modeling`, `space-star-sequencer`). Recompute this if any other short is published first.

| Parts | Track |
|---|---|
| 19, 11, 3 | focus |
| 18, 10, 2 | deep-house |
| 17, 9, 1 | chillhop |
| 16, 8 | marimba |
| 15, 7 | lofi-house |
| 14, 6 | acoustic |
| 13, 5 | zen-lullaby-gears |
| 12, 4 | space-star-sequencer |

**Expected pronunciation rules** (confirm when recording, then add to `pronunciations.json`): goroutine → "go routine", gofmt → "go format", slog → "S log", pgx → "P G X", errgroup → "error group", RWMutex → "read write mutex", RPC → "R P C", API → "A P I", ERC → "E R C", abigen → "A B I gen", go-ethereum → "go ethereum", geth, wei, and versions such as "1.22".

## 2. Coverage map

| go.md section | Part |
|---|---|
| The big picture (toolkit) | 1 |
| The big picture (service diagram), and "How this maps to chainwatch" | 19 |
| 1. Setup and tooling | 1, 2 |
| 2. Types, structs, slices, maps, loops | 3, 4, 5 |
| 3. Functions, methods, interfaces, generics | 6, 7 |
| 4. Errors | 8 |
| 5. Packages and layout | 2 |
| 6.1–6.2 Goroutines, channels | 9 |
| 6.3–6.4, 6.8 WaitGroup, Mutex, races, deadlock, copied locks | 10 |
| 6.5, 6.6, 6.9 context, select, shutdown | 11 |
| 6.7–6.8 Worker pool, errgroup, leaks, rate limit | 12 |
| 7. net/http and JSON-RPC | 13 |
| 8. Postgres with pgx | 14 |
| 9. Testing | 15 |
| 10. go-ethereum (types and tools) | 16 |
| 10. go-ethereum (reorg safety) | 17 |
| 11. slog and Prometheus | 18 |
| Self-check 1–10, Glossary | Quiz questions in parts 4, 7, 8, 9, 10, 11, 12, 13, 14 and 17 |

## 3. The shorts

Card 1 is always the cover. The second-to-last card is the quiz (usually 3 questions) and the last is the recap.

### Part 1: go-why, "Why do infra teams pick Go?" (10 cards)
| # | Title | The one idea |
|---|---|---|
| 1 | Cover | A small, standard toolkit that builds one file. |
| 2 | Go builds one file that just runs. | A static binary with no runtime to install. |
| 3 | Go has few tools, and all of them are standard. | A well-equipped workshop: one loop, one formatter, one build tool, one test tool. |
| 4 | The formatter ends style arguments. | gofmt rewrites all code into one style. |
| 5 | Five commands cover a normal day. | run, test, vet, mod tidy, get. |
| 6 | Run the folder, not one file. | Running a single file compiles only that file. |
| 7 | Unused imports stop the build. | Errors, not warnings. An underscore discards on purpose. |
| 8 | The price is more typing. | The error check repeats everywhere. Boring is the point. |
| 9 | Quick check | 3 questions |
| 10 | Recap | "Small language, standard tools." |

Sources: [Getting started](https://go.dev/doc/tutorial/getting-started), [Effective Go](https://go.dev/doc/effective_go), [go command](https://go.dev/cmd/go/), [Language spec](https://go.dev/ref/spec), [Go FAQ](https://go.dev/doc/faq).

### Part 2: go-modules-packages, "How is a Go project organised?" (12 cards)
| # | Title | The one idea |
|---|---|---|
| 1 | Cover | A module is the house, packages are its rooms. |
| 2 | A module is a shopping list with exact versions. | go.mod. |
| 3 | A fingerprint file stops swapped ingredients. | go.sum hashes every dependency. |
| 4 | A module path looks like a web address. | Even if you never publish it. |
| 5 | One folder is one package. | The folder name is usually the package name. |
| 6 | A capital letter makes a name visible outside. | Lowercase stays in the room. |
| 7 | The internal folder is locked from outside. | The compiler enforces it. |
| 8 | Keep main thin. | main wires parts together. Logic lives in testable packages. |
| 9 | Imports must point one way. | Cycles fail to compile. Extract an interface or a third package. |
| 10 | Name a package for what it provides. | store and rpc, not util. |
| 11 | Quick check | 3 questions |
| 12 | Recap | |

Sources: [Organizing a Go module](https://go.dev/doc/modules/layout), [Managing dependencies](https://go.dev/doc/modules/managing-dependencies), [Modules reference](https://go.dev/ref/mod), [Effective Go](https://go.dev/doc/effective_go), [Language spec](https://go.dev/ref/spec).

### Part 3: go-types, "What does every Go value start as?" (10 cards)
| # | Title | The one idea |
|---|---|---|
| 1 | Cover | Go has no "undefined". |
| 2 | Every type has a zero value. | Zero, empty text, false, or nil. |
| 3 | A short declaration infers the type. | Only inside functions. |
| 4 | Constants are fixed when you compile. | |
| 5 | A struct is a form with named boxes. | A block with number, hash and parent hash. |
| 6 | A pointer lets you change the original. | Go follows the pointer for you. |
| 7 | Some numbers fit no built-in integer. | Block numbers fit in 64 bits. Token amounts need big integers. |
| 8 | Know if you hold a copy or a handle. | Structs copy. Slices, maps and channels share. |
| 9 | Quick check | 3 questions |
| 10 | Recap | |

Sources: [A Tour of Go](https://go.dev/tour/), [Go by Example](https://gobyexample.com), [Language spec](https://go.dev/ref/spec), [math/big](https://pkg.go.dev/math/big).

### Part 4: go-slices, "Why do Go slices surprise people?" (8 cards)
| # | Title | The one idea |
|---|---|---|
| 1 | Cover | A slice is a window, not the data. |
| 2 | A slice is a window onto a row of lockers. | The lockers exist once. Many windows can share them. |
| 3 | A slice is three small numbers. | Pointer, length and capacity (diagram). |
| 4 | Always keep what append returns. | When capacity runs out, append moves to new lockers. |
| 5 | Sub-slices share the same lockers. | Change one and the other changes. |
| 6 | Clone before you keep or change. | |
| 7 | Quick check | Self-check question 1 plus 2 more |
| 8 | Recap | |

Sources: [A Tour of Go](https://go.dev/tour/), [Go Slices: usage and internals](https://go.dev/blog/slices-intro), [slices package](https://pkg.go.dev/slices).

### Part 5: go-maps-loops, "How do Go maps and loops work?" (9 cards)
| # | Title | The one idea |
|---|---|---|
| 1 | Cover | A phone book and one loop keyword. |
| 2 | A map is a phone book. | Look up a value by its key. |
| 3 | Ask twice to tell missing from empty. | The "comma ok" form. |
| 4 | Writing to a nil map crashes. | Make it first. Reading one is fine. |
| 5 | Never count on map order. | Sort the keys when output must be stable. |
| 6 | Go has only one loop keyword. | for counts, ranges, and works as while. |
| 7 | Each loop turn now gets its own variable. | Since Go 1.22. The old goroutine bug is gone. |
| 8 | Quick check | 3 questions |
| 9 | Recap | |

Sources: [Go maps in action](https://go.dev/blog/maps), [Language spec](https://go.dev/ref/spec), [Go 1.22 release notes](https://go.dev/doc/go1.22), [Fixing for loops](https://go.dev/blog/loopvar-preview).

### Part 6: go-functions-methods, "How do Go functions and methods work?" (9 cards)
| # | Title | The one idea |
|---|---|---|
| 1 | Cover | Several results, cleanup that always runs, and receivers. |
| 2 | Functions can return several values. | The last one is usually an error. |
| 3 | Defer runs cleanup when the function ends. | Even on an early return or a panic. |
| 4 | Defer in a loop waits for the whole function. | Wrap the loop body in a function. |
| 5 | A method is a function with a receiver. | |
| 6 | A value receiver changes only a copy. | The change silently disappears. |
| 7 | If one method needs a pointer, give it to all. | Always for types holding a lock or a connection. |
| 8 | Quick check | 3 questions |
| 9 | Recap | |

Sources: [A Tour of Go](https://go.dev/tour/), [Effective Go](https://go.dev/doc/effective_go), [Code Review Comments](https://go.dev/wiki/CodeReviewComments).

### Part 7: go-interfaces, "What is a Go interface?" (11 cards)
| # | Title | The one idea |
|---|---|---|
| 1 | Cover | A job description anyone with the right skills can fill. |
| 2 | An interface is a job description. | Any type with those methods gets the job. |
| 3 | Nobody signs a contract. | There is no implements keyword. |
| 4 | The user of a dependency writes the interface. | Keep it small, one to three methods. |
| 5 | Accept interfaces, return structs. | |
| 6 | One line proves a type fits. | A compile-time check. |
| 7 | Interfaces make tests easy. | Swap a fake for the network. |
| 8 | A nil pointer in an interface is not nil. | An interface holds a type and a value. |
| 9 | Generics cover the remaining cases. | One function for many types. |
| 10 | Quick check | Self-check question 2 plus 2 more |
| 11 | Recap | |

Sources: [A Tour of Go](https://go.dev/tour/), [Effective Go](https://go.dev/doc/effective_go), [Code Review Comments](https://go.dev/wiki/CodeReviewComments), [Go FAQ](https://go.dev/doc/faq), [Go 1.18 release notes](https://go.dev/doc/go1.18).

### Part 8: go-errors, "How does Go handle errors?" (12 cards)
| # | Title | The one idea |
|---|---|---|
| 1 | Cover | Errors are values you hand back. |
| 2 | Errors are receipts, not thrown bombs. | Each call returns a result and a note. |
| 3 | Add context as an error travels up. | Wrap it with the w verb. |
| 4 | Is asks if a known error is inside. | Sentinel values. |
| 5 | As finds an error of a type and hands it over. | Read an RPC error's code. |
| 6 | The v verb breaks the chain. | Is and As stop working. |
| 7 | Join several errors into one. | Since Go 1.20, for closing several things. |
| 8 | Panic is for programmer mistakes. | Not for a node that is down. |
| 9 | Log an error or return it, not both. | Otherwise one failure shows up five times. |
| 10 | Split errors worth retrying from the rest. | Timeouts and rate limits, versus bad input. |
| 11 | Quick check | Self-check question 3 plus 2 more |
| 12 | Recap | |

Sources: [Working with errors in Go 1.13](https://go.dev/blog/go1.13-errors), [errors package](https://pkg.go.dev/errors), [fmt package](https://pkg.go.dev/fmt), [Go 1.20 release notes](https://go.dev/doc/go1.20), [Effective Go](https://go.dev/doc/effective_go), [Code Review Comments](https://go.dev/wiki/CodeReviewComments).

### Part 9: go-goroutines-channels, "What are goroutines and channels?" (9 cards)
| # | Title | The one idea |
|---|---|---|
| 1 | Cover | Cooks and conveyor belts. |
| 2 | A goroutine is a cheap cook. | One keyword starts thousands. |
| 3 | When main returns, every goroutine stops. | You must wait for them. |
| 4 | A channel is a conveyor belt. | One cook puts on, another takes off. |
| 5 | An unbuffered channel makes both sides meet. | A buffered one blocks only when full. |
| 6 | Only the sender closes a channel. | Receivers then see that it is done. |
| 7 | Closed and nil channels have sharp edges. | The rules table as a figure. |
| 8 | Quick check | Self-check question 5 plus 2 more |
| 9 | Recap | |

Sources: [A Tour of Go](https://go.dev/tour/), [Effective Go](https://go.dev/doc/effective_go), [Go by Example](https://gobyexample.com), [Language spec](https://go.dev/ref/spec).

### Part 10: go-sync, "How do goroutines share memory safely?" (11 cards)
| # | Title | The one idea |
|---|---|---|
| 1 | Cover | Two cooks, one salt shaker. |
| 2 | Unguarded shared memory corrupts silently. | A data race. |
| 3 | A wait group counts goroutines home. | |
| 4 | A mutex lets one goroutine in at a time. | |
| 5 | Many readers can share a read lock. | Read-write mutex. |
| 6 | A plain counter needs only atomic. | |
| 7 | A copied mutex protects nothing. | Pass it by pointer. vet warns. |
| 8 | A deadlock freezes everyone. | Keep lock order fixed. Never hold a lock while sending. |
| 9 | The race detector finds what tests miss. | Run it locally and in CI. |
| 10 | Quick check | Self-check question 9 plus 2 more |
| 11 | Recap | |

Sources: [The Go race detector](https://go.dev/doc/articles/race_detector), [sync](https://pkg.go.dev/sync), [sync/atomic](https://pkg.go.dev/sync/atomic), [vet](https://pkg.go.dev/cmd/vet), [Go by Example](https://gobyexample.com).

### Part 11: go-context-select, "How do you stop Go code on time?" (10 cards)
| # | Title | The one idea |
|---|---|---|
| 1 | Cover | A stop signal that travels with the work. |
| 2 | A context carries a stop signal and a deadline. | |
| 3 | Always call cancel. | Right after you create it. |
| 4 | Pass the context first and never store it. | |
| 5 | Select waits on several things at once. | |
| 6 | Every blocking loop watches for done. | |
| 7 | Shut down gracefully on Control C. | Stop accepting, finish what is in flight. |
| 8 | Every goroutine needs an owner and an exit. | |
| 9 | Quick check | Self-check question 6 plus 2 more |
| 10 | Recap | |

Sources: [Go Concurrency Patterns: Context](https://go.dev/blog/context), [context](https://pkg.go.dev/context), [os/signal](https://pkg.go.dev/os/signal), [net/http](https://pkg.go.dev/net/http), [Go by Example](https://gobyexample.com).

### Part 12: go-worker-pool, "How do you fetch a million blocks without melting the node?" (10 cards)
| # | Title | The one idea |
|---|---|---|
| 1 | Cover | Bounded workers, one shared stop. |
| 2 | One goroutine per block overwhelms the node. | |
| 3 | A worker pool caps how many run at once. | Jobs in, results out (a diagram). |
| 4 | The first error stops everyone. | Cancel the shared context. |
| 5 | Results come back out of order. | Sort them at the end. |
| 6 | errgroup packages the whole pattern. | With a limit on pool size. |
| 7 | A goroutine waiting on an unread channel leaks. | |
| 8 | Add a rate limit to stay polite. | |
| 9 | Quick check | Self-check question 4 plus 2 more |
| 10 | Recap | |

Sources: [Pipelines and cancellation](https://go.dev/blog/pipelines), [errgroup](https://pkg.go.dev/golang.org/x/sync/errgroup), [rate](https://pkg.go.dev/golang.org/x/time/rate), [Go by Example](https://gobyexample.com).

### Part 13: go-json-rpc, "How does Go talk to an Ethereum node?" (12 cards)
| # | Title | The one idea |
|---|---|---|
| 1 | Cover | Post a form, get a stamped form back. |
| 2 | JSON-RPC is a form you post to a clerk. | Method, params and id. Back comes a result or an error. |
| 3 | The default HTTP client never gives up. | Always set a timeout. |
| 4 | Always close the response body. | Or connections leak. |
| 5 | Tags map Go fields to JSON names. | Only exported fields are decoded. |
| 6 | Send an empty list, not nothing. | A nil list becomes null, and some nodes reject it. |
| 7 | Block numbers arrive as hex text. | No leading zeros. Parse them yourself. |
| 8 | Token amounts need big integers, never floats. | |
| 9 | An empty result is normal near the head. | Null means not found, not success. |
| 10 | Go's router now matches methods and paths. | Since Go 1.22. |
| 11 | Quick check | Self-check question 8 plus 2 more |
| 12 | Recap | |

Sources: [Ethereum JSON-RPC API](https://ethereum.org/en/developers/docs/apis/json-rpc/), [net/http](https://pkg.go.dev/net/http), [encoding/json](https://pkg.go.dev/encoding/json), [Routing enhancements](https://go.dev/blog/routing-enhancements), [Go by Example](https://gobyexample.com).

### Part 14: go-postgres, "How does a Go service store data safely?" (13 cards)
| # | Title | The one idea |
|---|---|---|
| 1 | Cover | The data stays right even when the code crashes. |
| 2 | A connection pool is a taxi rank. | Borrow a connection, give it back. |
| 3 | Keep the pool below the database limit. | |
| 4 | A transaction signs every clause at once. | All or nothing. |
| 5 | Placeholders stop SQL injection. | |
| 6 | Close every result set and check its error. | Or connections leak. |
| 7 | Every write must be safe to run twice. | Primary key plus "on conflict". |
| 8 | Store token amounts as exact decimals. | |
| 9 | One delete can undo a reorg. | Cascading deletes remove the children. |
| 10 | Fetch first, then write quickly. | Don't hold locks while waiting on the network. |
| 11 | Let the database enforce the rules. | |
| 12 | Quick check | Self-check question 7 plus 2 more |
| 13 | Recap | |

Sources: [pgx](https://pkg.go.dev/github.com/jackc/pgx/v5), [pgxpool](https://pkg.go.dev/github.com/jackc/pgx/v5/pgxpool), [Managing connections](https://go.dev/doc/database/manage-connections), [Querying](https://go.dev/doc/database/querying), [Avoiding SQL injection](https://go.dev/doc/database/sql-injection), [PostgreSQL INSERT](https://www.postgresql.org/docs/current/sql-insert.html), [PostgreSQL constraints](https://www.postgresql.org/docs/current/ddl-constraints.html).

### Part 15: go-testing, "How do you test Go without a real blockchain?" (11 cards)
| # | Title | The one idea |
|---|---|---|
| 1 | Cover | Rehearse with an understudy. |
| 2 | A fake is an understudy. | Interfaces let you swap it in. |
| 3 | Table tests list cases as rows. | |
| 4 | A real test server runs inside the test. | |
| 5 | Script a reorg with a fake chain. | Switch branches and check the rollback. |
| 6 | Benchmarks measure speed and memory. | |
| 7 | Fuzzing throws random input at parsers. | |
| 8 | Never sleep to wait for goroutines. | Use channels or a wait group. |
| 9 | Keep live network tests apart and labelled. | Public nodes make tests flaky. |
| 10 | Quick check | 3 questions |
| 11 | Recap | |

Sources: [Add a test](https://go.dev/doc/tutorial/add-a-test), [testing](https://pkg.go.dev/testing), [httptest](https://pkg.go.dev/net/http/httptest), [Go fuzzing](https://go.dev/doc/security/fuzz/), [Code Review Comments](https://go.dev/wiki/CodeReviewComments).

### Part 16: go-ethereum, "What does go-ethereum give a Go developer?" (10 cards)
| # | Title | The one idea |
|---|---|---|
| 1 | Cover | A ready-made toolkit instead of your own plumbing. |
| 2 | go-ethereum is a ready-made toolkit. | Correct types for Ethereum data. |
| 3 | Addresses and hashes are fixed-size bytes. | Compare them directly, not as text. |
| 4 | Check an address before you convert it. | The converter never fails, so bad input gives a wrong address. |
| 5 | Big integers change in place. | Make a new one for each result. Compare with Cmp. |
| 6 | Convert wei to ether without floats. | Use a big rational number. |
| 7 | Generated bindings give you typed contracts. | abigen. |
| 8 | Each tag means a different safety level. | Latest, safe, finalized. |
| 9 | Quick check | 3 questions |
| 10 | Recap | |

Sources: [ethclient](https://pkg.go.dev/github.com/ethereum/go-ethereum/ethclient), [common](https://pkg.go.dev/github.com/ethereum/go-ethereum/common), [rpc](https://pkg.go.dev/github.com/ethereum/go-ethereum/rpc), [math/big](https://pkg.go.dev/math/big), [Go contract bindings](https://geth.ethereum.org/docs/developers/dapp-developer/native-bindings).

### Part 17: go-reorg-safe, "How does Go code survive a reorg?" (10 cards)
| # | Title | The one idea |
|---|---|---|
| 1 | Cover | The newest blocks can change. Plan for it. |
| 2 | Latest can be replaced; money waits for finalized. | |
| 3 | Block numbers repeat during a reorg. | Store the hash and the number. |
| 4 | A removed log was undone by a reorg. | Reverse what it announced. |
| 5 | Subscriptions drop silently. | So also poll and reconcile. |
| 6 | Ask for logs in small ranges. | Providers reject or cut off big ones. |
| 7 | Retry with backoff, not in a tight loop. | |
| 8 | Each piece is one earlier part. | Interfaces, errors and the database working together. |
| 9 | Quick check | Self-check question 10 plus 2 more |
| 10 | Recap | |

Sources: [ethclient](https://pkg.go.dev/github.com/ethereum/go-ethereum/ethclient), [core/types](https://pkg.go.dev/github.com/ethereum/go-ethereum/core/types), [rpc](https://pkg.go.dev/github.com/ethereum/go-ethereum/rpc), [Ethereum JSON-RPC API](https://ethereum.org/en/developers/docs/apis/json-rpc/).

### Part 18: go-observability, "How do you see inside a running Go service?" (12 cards)
| # | Title | The one idea |
|---|---|---|
| 1 | Cover | A black box and a dashboard. |
| 2 | Logs are the black box; metrics are the gauges. | |
| 3 | Log key-value pairs, not sentences. | One JSON line per event. |
| 4 | Add shared fields once. | A logger with the component attached. |
| 5 | Don't log inside hot loops. | |
| 6 | Counters only go up. Gauges go both ways. | |
| 7 | Histograms reveal the slow requests. | |
| 8 | Labels must come from a small fixed set. | Never an address or a user id. |
| 9 | Alert on lag, not on "the process is up". | Watch lag, errors, latency and saturation. |
| 10 | Never log secrets. | Provider keys hide in RPC URLs. |
| 11 | Quick check | 3 questions |
| 12 | Recap | |

Sources: [Structured logging with slog](https://go.dev/blog/slog), [log/slog](https://pkg.go.dev/log/slog), [client_golang](https://pkg.go.dev/github.com/prometheus/client_golang/prometheus), [Metric types](https://prometheus.io/docs/concepts/metric_types/), [Metric and label naming](https://prometheus.io/docs/practices/naming/), [Instrumentation](https://prometheus.io/docs/practices/instrumentation/), [Alerting](https://prometheus.io/docs/practices/alerting/), [Google SRE: Monitoring distributed systems](https://sre.google/sre-book/monitoring-distributed-systems/).

### Part 19: go-blockchain-service, "What does a Go blockchain service look like?" (10 cards, finale)
| # | Title | The one idea |
|---|---|---|
| 1 | Cover | Everything from the series in one picture. |
| 2 | Five parts make one service. | Follower, workers, database, API, metrics (diagram). |
| 3 | A follower goroutine watches the chain head. | Parts 9, 11 and 17. |
| 4 | A worker pool decodes and filters. | Part 12. |
| 5 | Writes are short, safe to repeat, and in a transaction. | Part 14. |
| 6 | An HTTP API serves the results. | Parts 11 and 13. |
| 7 | Metrics and logs show its health. | Part 18. |
| 8 | It ships as one file. | A container or a system service. Part 1. |
| 9 | Quick check | 3 questions |
| 10 | Recap | |

Sources: the union of the parts it recaps (to be listed per card at build time), plus [Effective Go](https://go.dev/doc/effective_go).

## 4. Production sequence

| Step | What | Gate |
|---|---|---|
| A | **Test figure first:** one code figure with entity braces, `&lt;`, `&amp;` and indented lines. Then `astro check`, build, and look at it at 360×640. | If entities fail, switch to brace-free code pictures before any other figure |
| B | **Batch 1, the basics:** parts 1–4 (research, compiled snippets, YAML as draft, figures, verify, narrate) | Owner reviews the 4 drafts in `astro dev` |
| C | **Batch 2, the language:** parts 5–8 | Owner review |
| D | **Batch 3, concurrency:** parts 9–12 | Owner review |
| E | **Batch 4, services:** parts 13–15 and 18 | Owner review |
| F | **Batch 5, blockchain and finale:** parts 16, 17 and 19 | Owner review |
| G | **Release:** set day D and hours, check the music table, remove the drafts, build, `check-site.py`, the overflow script on all 19 | Owner says commit |

Tooling is ready (2026-12-09): Go 1.27.5 (`~/.local/go`), `.venv-tts` with Kokoro on CUDA, ffmpeg with libmp3lame, and espeak-ng.
