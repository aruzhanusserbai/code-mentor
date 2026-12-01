<!-- codementor:ticket=5;mode=debugging;level=1 -->
### CodeMentor: hint for ticket 5 (level 1)

Some ticket tests failed. Here is a hint from your mentor:

It sounds like the tests are seeing a normal success response where they expected a not-found status instead. The flow seems to reach the point of building a response before any failure handling would apply. Where in the layers involved should a missing result be turned into that failure?

Push a new commit to try again.
