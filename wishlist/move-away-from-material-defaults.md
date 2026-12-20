# Move away from the Material defaults

`AppTheme` in `ui/theme/Theme.kt` wraps the UI in the Material 2 `MaterialTheme` and maps the app's colours into `darkColors(...)` there, so that Material components that are not given colours still look right. (There is no `toMaterial` function: the mapping is inline.)

The Theme convention ([`docs/app-conventions.md`](https://github.com/LukeNeedham/ci-workflows/blob/main/docs/app-conventions.md) in ci-workflows) says the app does not rely on Material for its look: every Material component is given its colours explicitly from `AppTheme.current`. The goal is that no app needs a `toMaterial` colour scheme function, or a `MaterialTheme` wrapper, any more. For now the wrapper is tolerated.

Most of the work is done: a scan of the code (approximate) finds 107 Material component calls, of which a few still use the defaults. The `DropdownMenu` and its `DropdownMenuItem` and an `IconButton` have no colour parameter in Material 2, so they need another approach (an own menu, or moving to Material 3); one placeholder `Text` in a preview is left on purpose. Besides colours, the wrapper supplies the ripple, the text selection colours and the default text style, which are not set anywhere else.

What to do:

1. **Give every Material component its colours explicitly** from `AppTheme.current`, as the Theme convention asks ("If a Material 3 component is used, give it its colours explicitly from the app theme. The component must not fall back to `MaterialTheme` defaults"). Shared helpers such as `appButtonColors()` and `appTextFieldColors()` keep that short; the numbers above show where the defaults are still used.
2. **Provide what the wrapper supplies besides colours**, as composition locals set from the app theme: the ripple (`LocalIndication`), the text selection colours (`LocalTextSelectionColors`), the content colour (`LocalContentColor`) and the default text style (`LocalTextStyle`).
3. **Delete the `darkColors(...)` mapping in `AppTheme`** and the `MaterialTheme` wrapper in `AppTheme` (with its `@Suppress("NoMaterialTheme")`).
4. Check the previews comparison of the PR: the app should look the same.

The same goal is tracked in the wishlist of `ci-workflows` (`no-materialtheme-bridge.md`) for every app.
