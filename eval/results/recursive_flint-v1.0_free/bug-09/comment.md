<!-- codementor:ticket=9;mode=debugging;level=1 -->
### CodeMentor: hint for ticket 9 (level 1)

Some ticket tests failed. Here is a hint from your mentor:

The service rejects an order that has more than one item, even though all the products in it use the very same currency, and the client gets a bad-request response while the order is being put together. The check that compares the items happens somewhere in the middle of that flow, so it may be worth looking again at how the order items are compared. What could make two equal values look different at that point?

Push a new commit to try again.
