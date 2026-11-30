<!-- codementor:ticket=3;mode=debugging;level=1 -->
### CodeMentor: hint for ticket 3 (level 1)

Some ticket tests failed. Here is a hint from your mentor:

The order is being created and returned as 201 even though the quantity is 0 or negative, and the total goes to zero or negative. The per-item quantity rule you already wrote is simply never being applied. Look at how the incoming request body is validated before it reaches the service: does validation actually reach inside the list of items?

Push a new commit to try again.
