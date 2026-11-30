<!-- codementor:ticket=11;mode=debugging;level=1 -->
### CodeMentor: hint for ticket 11 (level 1)

Some ticket tests failed. Here is a hint from your mentor:

The list endpoint answers successfully, but the same order comes back once per product it contains, so an order with two items appears twice and one with three items appears three times. Nothing is failing in the service itself, so look at how the order list is fetched from the database rather than at the web layer. Could the query be returning more rows than there are orders?

Push a new commit to try again.
