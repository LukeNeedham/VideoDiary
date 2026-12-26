"""The UI test rules: id -> what it demands (docs/ui-tests.md has the same table), and which of them only warn.
The rules are inert unless the app has UI tests or tags objects (app.py), so no app without them is ever touched."""

from . import limits as n

RULES = {
    "UIT-1": "Names and files: XFlowTest in <app>.uitest.flows, XFlowRoutines in <app>.uitest.routines, XPageTags / XSheetTags, XPageItems / XSheetItems (a plain object of the instrumented source set, with an XPage / XSheet in the app); one declaration per file, named after it",
    "UIT-2": f"Length: a test body <= {n.MAX_METHOD_LINES} lines, a scenario <= {n.MAX_SCENARIO_ACTIONS} actions, a demo <= {n.MAX_DEMO_ACTIONS} actions and it ends with a see",
    "UIT-3": "A test is only DSL calls: no compose.ui.test / espresso / uiautomator imports, no sleep, delay, runBlocking, runTest, no for/while/if/when/repeat, no raw shell, UiDevice or Settings",
    "UIT-4": "Tags objects extend TagGroup, have an XPage or XSheet in their package and unique names; Modifier.testTag(\"literal\") fails (a StaticTag is used)",
    "UIT-4b": "(warning) testTag is only called in an XPageContent or XSheetContent file",
    "UIT-5": "Demo titles are non-empty, unique in a test and never nested; a test method name does not start with test",
    "UIT-6": f"Tag descriptions are non-empty, unique in their tags object and at most {n.MAX_TEXT} characters",
    "UIT-7": "Every entry of demos in pr.json is package.Class#method of a real @Test that contains a demo { }",
    "UIT-8": "(warning) A flow test class has exactly one @get:Rule val ui = UiTestRule(...) and nothing else of its own; its methods are = ui.scenario { }",
    "UIT-9": "No @Ignore, assume..., @Test(expected = ...), @FixMethodOrder, @BeforeClass or @Before",
    "UIT-10": f"No threads or waiting of its own, and a timeout of at most {n.MAX_TIMEOUT_SECONDS} s",
    "UIT-11": "(warning) No clock and no randomness in a test",
    "UIT-12": "A demo has at least one changing action (tap, typeText, scrollTo, swipe, goBack, longPress, clearText, perform) besides its final see",
    "UIT-13": "A test uses StaticTags only, read from XPageTags / XSheetTags or XPageItems / XSheetItems: no string as a tag, no raw matcher, no call of a DynamicTag",
    "UIT-14": "(warning) Every tag constant is used by a testTag in the code of the app, and a page or sheet uses only its own tags",
    "UIT-15": "ExternalTags needs a // lint:ignore UIT-15: reason",
    "UIT-16": f"Routine only in an XFlowRoutines object, at most {n.MAX_ROUTINE_ACTIONS} actions, no demo, perform(...) nested at most {n.MAX_ROUTINE_DEPTH} deep",
    "UIT-17": f"Descriptions, titles, labels and notes: capital first, no final full stop, at most {n.MAX_TEXT} characters ({n.MAX_TITLE} for a title), only letters, digits, spaces and - , ( ) '; labels and notes are literals or constants",
    "UIT-18": "No secret-looking literal in typeText (ghp_, Bearer, password, long random strings): captions are public",
    "UIT-19": f"Test method names are unique in the app and at most {n.MAX_TEST_NAME} characters",
    "UIT-20": f"demos in pr.json has no duplicates and at most {n.MAX_DEMOS} entries",
    "UIT-21": "(warning) The PR adds a @Test that is not in demos, or changes a page whose tags are used by tests that are not in demos",
    "UIT-23": "A DynamicTag is only called as the initializer of a val of an XPageItems / XSheetItems object (never in a test, a Routine block or an argument), once for each id in the app; its label is a literal or a constant and reads well (UIT-17)",
    "UIT-24": "(warning) The lambda of a dynamic tag(...) uses its parameter: tag { name -> \"$name row\" }",
    "UIT-22": "system.* only in a scenario, never in a Routine block or a demo",
}

WARNINGS = frozenset(rule for rule, text in RULES.items() if text.startswith("(warning)"))
ERROR_RULES = frozenset(RULES) - WARNINGS
