<!-- codementor:ticket=1;mode=debugging;level=1 -->
### CodeMentor: hint for ticket 1 (level 1)

Some ticket tests failed. Here is a hint from your mentor:

Valid orders are created fine, but whenever the cart has no items (empty list or the field left out) the request blows up deep inside the order-building flow and comes back as a 500 instead of a clean 400. The request seems to reach the business logic without anyone checking that it actually contains anything. Take a look at how the incoming request is validated before the order is assembled.

Push a new commit to try again.
