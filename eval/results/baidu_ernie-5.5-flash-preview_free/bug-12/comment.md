<!-- codementor:ticket=12;mode=debugging;level=1 -->
### CodeMentor: hint for ticket 12 (level 1)

Some ticket tests failed. Here is a hint from your mentor:

The service starts fine and the list endpoint answers with 200, but the orders come back newest first instead of oldest first. The problem is in the read path that assembles the full order list, not in creation or in the single-order lookup. Which direction is the collection being sorted in when it is fetched?

Push a new commit to try again.
