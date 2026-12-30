# Update your project to Blood 0.0.28

Most of these errors take a few lines to fix. This guide covers the ones we saw most often when we checked hundreds of open-source Blood projects on 0.0.26 and 0.0.27. The fixes work on 0.0.28.

Using a coding agent? Give it [AGENT.md](AGENT.md).

## Start here

Commit your work first, then install 0.0.28.

If your `package.blood` or `workspace.blood` has a `grants` list, [add `source` to each `Grant`](#a-grant-needs-a-source) now. The commands below stop without it.

Then, in your package or workspace folder:

```sh
export BLOOD_TOOLCHAIN=local
blood pkg update
blood rewrite --to 0.0.28 --from 0.0.25
blood rewrite --to 0.0.28 --from 0.0.25 --apply --allow-dirty
blood pkg update
blood check --all-errors
```

- The `export` line makes Blood use the version you installed, even if your project asks for an older one.
- Replace `0.0.25` with the version your project uses now.
- The first `rewrite` shows the changes. The one with `--apply` makes them. `--allow-dirty` lets it run after you've edited files.
- Run `blood pkg update` before `blood rewrite`, or it can stop with an error about `package.lock`.

`blood rewrite` handles renames, but most projects need a few more changes. When we tried it on 62 projects that 0.0.26 broke, only one passed without them.

`blood check` stops at the first kind of problem it finds, so new errors can appear after you fix the first ones.

## Find your error

| The error says | Go to |
| --- | --- |
| ``Grant needs a field 'source'`` | [A `Grant` needs a source](#a-grant-needs-a-source) |
| ``needs `tls.Tls` `` | [Choosing encryption code for HTTP](#choosing-encryption-code-for-http) |
| `bsqlite`, with `.Random` or `needs blood pkg lock` | [SQLite needs `.Random`](#sqlite-needs-random) |
| ``a value that is kept (stored, returned or moved on) must be owned`` | [Keeping borrowed text](#keeping-borrowed-text) |
| `undeclared_dep` | [A package you use isn't listed](#a-package-you-use-isnt-listed) |
| ``no method `.to_owned` on `u64` `` | [Copying a number out of a map](#copying-a-number-out-of-a-map) |
| `unbound_name` | [A name moved or was removed](#a-name-moved-or-was-removed) |
| `view_escapes`, in a function that takes a callback | [Returning a callback's result](#returning-a-callbacks-result) |
| ``pattern binding in `is` holds a copy`` | [Changing a value inside `is .Some`](#changing-a-value-inside-is-some) |
| `use of moved value`, with text used in two `if`s | [Using the same text twice](#using-the-same-text-twice) |
| `service_wiring`, in a `main` | [A `main` in a package that others use](#a-main-in-a-package-that-others-use) |

## A `Grant` needs a source

New in 0.0.27, and the most common problem we saw there. Each `Grant` must say where its package comes from. For Blood's own packages, that's `.Blood`:

```diff
-Grant { via: ["http", "schedule"], caps: [.Clock] }
+Grant { source: .Blood, via: ["http", "schedule"], caps: [.Clock] }
```

0.0.26 refuses `source`, so change your project's Blood version in the same commit.

## Choosing encryption code for HTTP

New in 0.0.27. A program that uses `http` must name the code that handles HTTPS. To keep Blood's built-in code, which 0.0.26 used without saying so:

```diff
-provide { std.sys.Host, http.DnsLookup, http.ClientFetch(config) } {
+provide { std.sys.Host, http.DnsLookup, tls.Unaudited, http.ClientFetch(config) } {
```

```diff
 deps: [
     Dep { name: "http", source: .Blood, caps: [.Clock, .Fs, .Net, .Process, .Random, .Scheduler] }
+    Dep { name: "tls", source: .Blood, caps: [.Fs] }
 ]
```

If you had a `Grant` for `["http", "tls"]`, the new `Dep` replaces it.

**This is a security choice.** `tls.Unaudited` means nobody independent has reviewed that code. `tls.Disabled` refuses HTTPS, which suits a program that only uses plain HTTP. `tls.awslc`, new in 0.0.28, uses Amazon's AWS-LC library; we haven't tried it. It replaces `tls.openssl`, which 0.0.28 removes. See the [official upgrade notes](https://github.com/anomalyco/blood/releases/tag/v0.0.28).

## SQLite needs `.Random`

New in 0.0.27. Add `.Random` wherever you list what `bsqlite` may do:

```diff
-Dep { name: "bsqlite", source: .Blood, caps: [.Clock, .Fs, .Stdio] }
+Dep { name: "bsqlite", source: .Blood, caps: [.Clock, .Fs, .Random, .Stdio] }
```

If your package has its own `caps` list, add it there too, and in any package that depends on yours. This works on 0.0.26 as well.

## Keeping borrowed text

0.0.27 is stricter about text you borrow and then keep. Make a copy with `.clone()`:

```diff
-let out = if n == 1 { "one ${n}" } else { m.summary ?? "none" }
+let out = if n == 1 { "one ${n}" } else { m.summary.clone() ?? "none" }
```

This works on 0.0.25 and 0.0.26 too.

## A package you use isn't listed

New in 0.0.26. If your code names anything from a package, that package must be in `deps`, even when another dependency already brings it in. The usual one is `ui.tokens`.

```diff
 deps: [
     Dep { name: "ui", source: .Blood, allow_ffi: true, allow_callbacks: ["blood_ui_live_relayout_cb"] },
+    Dep { name: "ui.tokens", source: .Blood },
 ]
```

Then run `blood pkg update`. In a workspace, a member that uses another member needs it too: `Dep { name: "other.member" }`.

## Copying a number out of a map

New in 0.0.26. `get_view` now gives you a number directly, so there is nothing to copy. `get` works on both 0.0.25 and 0.0.26.

```diff
-if m.get_view(k) is .Some(n) { return n.to_owned() }
+if (try m.get(k)).ok() is .Some(n) { return n }
```

## A name moved or was removed

The error usually gives the new name. `blood rewrite` makes simple renames, such as `ui.app.Size` to `ui.Size`. It doesn't replace `std.bytes.Writer`, which is gone. Use a `Vec<u8>`:

```diff
-let w = std.bytes.Writer.new()
-w.push_u8(1)
-w.resize(8, 0)
-w.put_u8(0, 9)
+let w: Vec<u8> = []
+w.push(1)
+w.resize_u8(8, 0)
+w[0] = 9
```

`push_bytes` and the larger numbers, such as `push_u32_be`, keep their names. This version works on 0.0.25 too.

## Returning a callback's result

New in 0.0.26. A function that returns whatever its callback returns has to promise that the result isn't borrowed. Add `std.Storable` to the type:

```diff
-pub fn with_bytes<T>(xs: Vec<u8>, body: |[u8]| -> T from {}) -> Option<T> {
+pub fn with_bytes<T: std.Storable>(xs: Vec<u8>, body: |[u8]| -> T from {}) -> Option<T> {
```

`std.Storable` refuses types that hold functions. Those need a different design.

## Changing a value inside `is .Some`

Older than 0.0.26, but common in projects that skipped a few releases. The value you get from `is .Some` is a copy. Make your own before you change it:

```diff
-if o is .Some(v) { v.push(1); return v.len() }
+if o is .Some(found) { let v = found.clone(); v.push(1); return v.len() }
```

If the original should change too, assign the new value back to it.

## Using the same text twice

Also older. Text used in an `if` moves out of its variable, so the second use fails. Clone every use but the last:

```diff
-let a = Row { tail: if x { on } else { "" } }
+let a = Row { tail: if x { on.clone() } else { "" } }
 let b = Row { tail: if x { on } else { "" } }
```

## A `main` in a package that others use

New in 0.0.26. When another package depends on yours, your `main` can't set up system access such as `std.sys.Host`. Move that `main` into a package of its own that nothing depends on:

```text
lib/package.blood      Package { name: "lib", version: "0.1.0" }
lib_cli/package.blood  Package { name: "lib_cli", version: "0.1.0", entry: "lib_cli.main", deps: [Dep { name: "lib" }] }
```

Then add `lib_cli` to `members` in `workspace.blood`. This passed in a small test workspace. We haven't tried it on a real project yet.

## Before you call it done

- Run `blood test` and `blood lint`, and build the project. `blood check` doesn't run anything.
- If your project still supports an older Blood, test it there too. One of our own first fixes passed on 0.0.26 and broke 0.0.25.
- Update the version in `package.blood`, your CI and your README together.

Then [add your project](../CONTRIBUTING.md) to the list and [show its badge](../CONTRIBUTING.md#add-a-badge).

## Where this comes from

We checked 196 projects on 0.0.26 on 29 December 2026, and 246 on 0.0.27 the next day, all on Linux. They're mostly popular, active projects, and not a random sample.

- **0.0.26:** 62 of the 196 had worked on an older version and failed.
- **0.0.27:** 133 of the 246 failed. Some were already broken before that release. The missing `source` stopped 56 of them.

We checked every fix here with the 0.0.28 compiler. We haven't rechecked all the projects on 0.0.28 yet.

Found something missing? [Open an issue](https://github.com/conorbronsdon/awesome-blood/issues).
