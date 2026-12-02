# SauceDemo – UI Test Automation with Selenium (Python)


Application under test: [SauceDemo (Swag Labs)](https://www.saucedemo.com).

This is a small companion to my main project,
[SauceDemo – Manual & Automated Testing (Playwright)]([https://github.com/meadcatt96-star/SauceDemo_Playwright]).
I automated the same key test cases with Selenium WebDriver to work with a second tool and compare the two.

---

## Tools

| Area | Tools |
|---|---|
| Automation | Selenium WebDriver 4, Python 3.13 |
| Test runner | pytest |
| Reporting | pytest-html |
| Browser | Google Chrome (driver managed automatically by Selenium Manager) |
| Editor | VS Code |
| [CI] | [GitHub Actions] |

---

## Test cases

The tests use the same IDs as the manual test cases in the main project.

| Test | Test case | What it checks |
|---|---|---|
| `test_f01_valid_login` | F-01 Valid login | Login works and 6 products are shown |
| `test_f02_empty_username` | F-02 Empty username | Correct error message without a username |
| `test_backpack_visible_xpath` | Products | A product is found and visible (XPath locator) |
| `test_f08_locked_out_user` | F-08 Locked out user | Locked user gets an error and stays on the login page |
| `test_f19_add_all_6_products` | F-19 Add all 6 products | Cart badge shows 6, all buttons change to "Remove" |
| `test_f31_complete_an_order` | F-31 Finish the order | Full flow: login → cart → checkout → overview (item total) → order complete |

Locators used: `By.ID`, `By.CSS_SELECTOR` (including `data-test` attributes), `By.CLASS_NAME`, `By.XPATH`.

---

## How to run

Requirements: Python 3 and Google Chrome.

```bash
git clone [link to this repo]
cd Selenium_SauceDemotesting
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

```bash
pytest -v                                              # run all tests
pytest -v -k f31                                       # run one test
pytest -v --html=report.html --self-contained-html     # run and create an HTML report
```

---

## Results

![pytest results]([docs/screenshots/pytest_results.png])

6 tests, all passing.

---

## What I learned: Selenium vs Playwright

| | Selenium | Playwright |
|---|---|---|
| Waiting | Explicit waits (`WebDriverWait` + expected conditions) | Automatic waiting in actions and `expect()` |
| Assertions | Read a value, then `assert` | `expect(locator).toHaveText(...)` and similar |
| Several elements | `find_elements()` + `len()` | `toHaveCount()` |
| Reports, recording, tracing | Extra libraries | Built in (HTML report, codegen, trace viewer) |

The main lesson: my first run failed because I waited for the URL to change, but the page was drawn a moment
later, so the elements weren't there yet. I replaced URL waits with element waits:

- `element_to_be_clickable` before clicking
- `visibility_of_element_located` before reading text
- `presence_of_all_elements_located` before counting

Playwright does this waiting automatically, which is one reason I prefer it.
But knowing Selenium helps me understand what happens under the hood and work with existing Selenium test suites.

---

