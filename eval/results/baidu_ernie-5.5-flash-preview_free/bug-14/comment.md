<!-- codementor:ticket=14;mode=debugging;level=1 -->
### CodeMentor: hint for ticket 14 (level 1)

Some ticket tests failed. Here is a hint from your mentor:

The service starts fine, but every create-order request is rejected during input reading, before any business logic runs. Look at how JSON is turned into objects for incoming requests versus how objects are turned into JSON for responses. Why would a valid-looking request arrive with empty fields, and why do only multi-word field names seem affected?

Push a new commit to try again.
