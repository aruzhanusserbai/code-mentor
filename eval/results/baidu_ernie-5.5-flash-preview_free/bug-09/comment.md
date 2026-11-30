<!-- codementor:ticket=9;mode=debugging;level=1 -->
### CodeMentor: hint for ticket 9 (level 1)

Some ticket tests failed. Here is a hint from your mentor:

Orders with a single item succeed, but as soon as a second product is added the request is refused with a message about currencies not matching, even though every product is priced in the same currency. Look at the part of the order-creation flow that checks each additional item against the order's currency. How is that "same currency" decision actually being made?

Push a new commit to try again.
