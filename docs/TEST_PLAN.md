# Test plan

**Application:** <https://www.saucedemo.com/>
**Approach:** functional UI tests; data-driven and keyword-driven; every test
starts with a new browser, so tests do not depend on each other.

## Test cases

| ID | Scenario | What is checked | Test |
|---|---|---|---|
| TC1 | Login with predefined users | All six users are let in or refused as expected; each user that can log in shows the behaviour described below | `test_login.py` `test_tc01_*` |
| TC2 | Invalid credentials | Eight invalid combinations are refused with the exact message; the product page cannot be opened by URL without login | `test_login.py` `test_tc02_*` |
| TC3 | Logout | Logout is visible, returns to the login page and ends the session | `test_login.py` `test_tc03_*` |
| TC4 | Cart icon | Visible on the listing, product details, cart, customer information and overview pages | `test_cart.py` `test_tc04_*` |
| TC5 | Random selection | 4 different products out of 6 are chosen; names and prices are logged | `test_cart.py` `test_tc05_*` |
| TC6 | Add to cart | The icon shows 4 and the same 4 products are listed | `test_cart.py` `test_tc06_*` |
| TC7 | Cart details | Name, description, price and quantity match | `test_cart.py` `test_tc07_*` |
| TC8 | Checkout | Products, item total, 8% tax and total are correct; screenshot of the summary; confirmation message; each customer field is required | `test_checkout.py` `test_tc08_*` |
| TC9 | Sorting | All four sort options | `test_products.py` `test_tc09_*` |
| TC10 | Reset App State | Cart is emptied; default state is restored | `test_products.py` `test_tc10_*` |
| - | Keyword-driven | Login and logout, locked-out user, buying one product | `test_keyword_driven.py` |

## Predefined users (TC1)

| User | Expected behaviour |
|---|---|
| `standard_user` | Everything works |
| `locked_out_user` | Refused with a "locked out" message |
| `problem_user` | Logs in; every product image is broken |
| `performance_glitch_user` | Logs in slowly (about 5 seconds) |
| `error_user` | Logs in; some products cannot be added to the cart |
| `visual_user` | Logs in; wrong prices are shown |

## Known defects

| Test | Steps | Expected | Actual |
|---|---|---|---|
| TC10 | Add products, then Menu > Reset App State on the product page | Buttons return to "Add to cart" | Buttons still say "Remove" until the page is reloaded |
| TC8 | Buy Bike Light, Red T-Shirt, Bolt T-Shirt and Fleece Jacket, added in that order | `Item total: $91.96` | `Item total: $91.96000000000001` |
