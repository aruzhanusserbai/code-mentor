<!-- codementor:ticket=15;mode=debugging;level=1 -->
### CodeMentor: hint for ticket 15 (level 1)

Some ticket tests failed. Here is a hint from your mentor:

The service is crashing during startup while it prepares and checks the database schema, so the context never finishes booting and the health endpoint never comes up. Look at how the database schema is set up and whether anything runs before the framework validates the existing tables. What do you think could be missing between the database connection and the health check?

Push a new commit to try again.
