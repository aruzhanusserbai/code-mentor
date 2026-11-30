<!-- codementor:ticket=2;mode=debugging;level=1 -->
### CodeMentor: hint for ticket 2 (level 1)

Some ticket tests failed. Here is a hint from your mentor:

The saved total matches only the first line of the order, while every additional line seems to disappear from the calculation. Single-item orders are fine, and the stored value is wrong too, so the problem happens before the order is saved rather than while reading it back. Look at the part of the order flow that builds the total from the request lines.

Push a new commit to try again.
