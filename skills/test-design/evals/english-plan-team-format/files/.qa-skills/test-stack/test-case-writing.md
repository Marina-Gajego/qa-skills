<!-- qa-skills:test-stack v2 -->
# Test case writing

## Gherkin
- Language: English, no `# language:` header.
- Style: declarative, business language; no clicks, selectors or HTTP verbs in UI scenarios.
- Title pattern: `Should <expected behavior> when <condition>` (e.g. "Should block checkout when the cart is empty").
- Tags: Jira key of the story first (`@ACC-212`), then suite tag `@smoke` or `@regression`, then `@api` or `@ui`.
- One `Feature` per story; `Background` for the logged-in customer.
- Scenario Outline used for data variations, Examples column names in snake_case.
