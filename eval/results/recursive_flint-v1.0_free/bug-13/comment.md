<!-- codementor:ticket=13;mode=debugging;level=1 -->
### CodeMentor: hint for ticket 13 (level 1)

Some ticket tests failed. Here is a hint from your mentor:

The step that stores a newly built order runs before the whole request has been checked, so a failure along the way can still leave a saved record behind. The failing request gets rejected, yet the stored list afterwards contains it, with only part of the items. Have a look at where in that flow the write happens compared to the checks?

Push a new commit to try again.
