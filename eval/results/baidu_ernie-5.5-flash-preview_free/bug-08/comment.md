<!-- codementor:ticket=8;mode=debugging;level=1 -->
### CodeMentor: hint for ticket 8 (level 1)

Some ticket tests failed. Here is a hint from your mentor:

The order lookup by id ends in a 500 for any id that is not a whole number, and the service log shows the generic "unexpected error" path being taken while converting the id from the URL. Look at the boundary where the request value from the URL is turned into the type the lookup expects, and at how the shared error handling reacts to that kind of failure. What kind of failure should a bad value coming from the client produce?

Push a new commit to try again.
