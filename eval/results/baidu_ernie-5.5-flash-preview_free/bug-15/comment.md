<!-- codementor:ticket=15;mode=debugging;level=1 -->
### CodeMentor: hint for ticket 15 (level 1)

Some ticket tests failed. Here is a hint from your mentor:

The service never finishes booting: the health endpoint stays unreachable and the test setup times out waiting for it. The log shows the database connection works and the web server initialises, but startup stops while the persistence layer is being prepared, and the migration step reports that it found nothing to run. Look at how database migrations are configured and where the migration scripts actually live.

Push a new commit to try again.
