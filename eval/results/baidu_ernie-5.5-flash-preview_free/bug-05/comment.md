<!-- codementor:ticket=5;mode=debugging;level=1 -->
### CodeMentor: hint for ticket 5 (level 1)

Some ticket tests failed. Here is a hint from your mentor:

The request for a missing order comes back as a successful response with nothing in the body instead of an error, so the lookup path is quietly succeeding when it should be reporting "not found". Have a look at the read/lookup flow for a single order and ask yourself what the service does when the search comes up empty. Is an empty result really a valid outcome for this endpoint?

Push a new commit to try again.
