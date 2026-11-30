<!-- codementor:ticket=6;mode=debugging;level=1 -->
### CodeMentor: hint for ticket 6 (level 1)

Some ticket tests failed. Here is a hint from your mentor:

The order is created correctly and the response body looks right, but the HTTP status on that create request is 200 instead of the 201 the partner expects. Look at the web layer that handles the incoming create request and how it declares its success status. What does that handler currently promise to return?

Push a new commit to try again.
