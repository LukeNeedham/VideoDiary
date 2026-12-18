# Move all the dependencies to the version catalog

Every dependency and plugin of the app should be declared in `gradle/libs.versions.toml` and used through the generated
`libs` accessors (`implementation(libs.koin.core)`, `alias(libs.plugins.…)`), as every other app does. Today only
`common` is there: everything else still lives in the `deps` object of `buildSrc/src/main/kotlin/deps.kt` (with the
plugin versions in `deps.plugins.versions`) and is used from `app/build.gradle.kts` and the root `build.gradle.kts`.

How it should look is in ci-workflows: [`docs/app-conventions.md`](https://github.com/LukeNeedham/ci-workflows/blob/main/docs/app-conventions.md#the-version-of-common)
for where versions live, and the catalog of the template app
([`templates/new-app/gradle/libs.versions.toml.tmpl`](https://github.com/LukeNeedham/ci-workflows/blob/main/templates/new-app/gradle/libs.versions.toml.tmpl))
for the layout: `[versions]`, `[libraries]` (with `version.ref`, and the BOMs used as `platform(libs.…)`) and `[plugins]`.

- Move every dependency and plugin of `deps.kt` into the catalog, and use the `libs` accessors in the Gradle files.
- Remove `deps.kt` (and `buildSrc`, if nothing else is left in it) once it is empty.
- Keep the versions as they are: this is a move, not an upgrade. The build must give the same dependency tree.
- `common` stays as it is, the first entry of `[versions]`.
