<!-- codementor:ticket=4;mode=debugging;level=1 -->
### CodeMentor: hint for ticket 4 (level 1)

Some ticket tests failed. Here is a hint from your mentor:

The create-order endpoint answers 500 when an order line arrives without a quantity, while the log shows the service blowing up while it computes the order total. The request seems to slip past the input checks and only breaks later, deep in the order-building flow. Which layer should have rejected an incomplete order line before any total is calculated?

Push a new commit to try again.
