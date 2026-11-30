<!-- codementor:ticket=13;mode=debugging;level=1 -->
### CodeMentor: hint for ticket 13 (level 1)

Some ticket tests failed. Here is a hint from your mentor:

The request is answered with 400 as expected, yet the order list afterwards contains a new order holding only the first item. So the write to storage happens before the whole request has been accepted, and the failure path does not undo it. Have a look at the order creation flow and how a failed validation is signalled out of it.

Push a new commit to try again.
