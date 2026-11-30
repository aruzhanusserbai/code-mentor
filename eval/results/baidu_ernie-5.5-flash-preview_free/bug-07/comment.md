<!-- codementor:ticket=7;mode=debugging;level=1 -->
### CodeMentor: hint for ticket 7 (level 1)

Some ticket tests failed. Here is a hint from your mentor:

The service starts fine and the order is rejected, but with the wrong status: creating an order whose item points to a product that does not exist answers 404 with an error body, while the contract for that endpoint only allows 400 for a broken rule. Look at how the order creation flow reports a missing product, and how that signal is turned into an HTTP status. Is the same "not found" signal also used by a flow where 404 is the right answer?

Push a new commit to try again.
