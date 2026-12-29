# Update your project to Blood 0.0.26

Most of these errors take a few lines to fix. This guide covers the ones we saw most often when we checked 196 open-source Blood projects on 0.0.26.

Using a coding agent? Give it [AGENT.md](AGENT.md).

## Start here

Commit your work first. Then, in your package or workspace folder:

```sh
blood pkg update
blood rewrite --to 0.0.26 --from 0.0.25
blood rewrite --to 0.0.26 --from 0.0.25 --apply
blood pkg update
blood check --all-errors
```

- Replace `0.0.25` with the version your project uses now. If `package.blood` has a `toolchain` line, you can leave out `--from`.
- The first `rewrite` shows the changes. The one with `--apply` makes them.
- Run `blood pkg update` before `blood rewrite`, or it can stop with an error about `package.lock`.

`blood rewrite` handles renames. We tried these commands on 62 projects that 0.0.26 broke, and only one passed without further changes. The most common problem left was a package missing from `deps`. The sections below cover that and the rest.

`blood check` stops at missing names before it looks at the rest, so new errors can appear after you fix the first ones.

## Find your error

| The error says | Go to |
| --- | --- |
| `undeclared_dep` | [A package you use isn't listed](#a-package-you-use-isnt-listed) |
| ``no method `.to_owned` on `u64` `` | [Copying a number out of a map](#copying-a-number-out-of-a-map) |
| `unbound_name` | [A name moved or was removed](#a-name-moved-or-was-removed) |
| `view_escapes`, in a function that takes a callback | [Returning a callback's result](#returning-a-callbacks-result) |
| ``pattern binding in `is` holds a copy`` | [Changing a value inside `is .Some`](#changing-a-value-inside-is-some) |
| `use of moved value`, with text used in two `if`s | [Using the same text twice](#using-the-same-text-twice) |
| `service_wiring`, in a `main` | [A `main` in a package that others use](#a-main-in-a-package-that-others-use) |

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

We checked these projects on 29 December 2026, on Linux. Of the 196, 62 worked on an older version and failed on 0.0.26. They're mostly popular, active projects, and not a random sample. We ran every before-and-after example here through the 0.0.26 compiler, and the fixes through 0.0.25 too, except the `ui.tokens` one, which we tested on 0.0.25 in real projects.

Found something missing? [Open an issue](https://github.com/conorbronsdon/awesome-blood/issues).
