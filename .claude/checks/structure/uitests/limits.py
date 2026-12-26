"""Every limit of the UI test rules in one place (docs/ui-tests.md). A number in a rule is one of these."""

MAX_METHOD_LINES = 25  # UIT-2: the body of a test method
MAX_SCENARIO_ACTIONS = 30  # UIT-2: actions in one scenario, `demo` blocks included
MAX_DEMO_ACTIONS = 10  # UIT-2: actions in one `demo { }`
MAX_ROUTINE_ACTIONS = 8  # UIT-16: actions in one `Routine { }`
MAX_ROUTINE_DEPTH = 2  # UIT-16: `perform(...)` nested in `perform(...)`, the outer one counted
MAX_TEXT = 40  # UIT-6, UIT-17: description of a tag, label, note
MAX_TITLE = 60  # UIT-17: title of a demo
MAX_TIMEOUT_SECONDS = 30  # UIT-10: the `timeout` of an action
MAX_DEMOS = 5  # UIT-20: entries of `demos` in pr.json
MAX_TEST_NAME = 60  # UIT-19: characters of a test method name
