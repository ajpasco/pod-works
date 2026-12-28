STR-4: tests for placing a bid

The STR-4 matrix rows the test client can run: a visitor's lot dialog,
a member bidding the starting price and raising their own bid, a bid
below the next minimum (from a rival, and a leader's own refused raise),
amounts not in pounds, a bid after the closing time and on a lot the
close job has closed, a closed lot with no form, the leader's display
name (shown as text), Download my bids and only my own in it, a bid
with no member signed in and one with no csrf field.

Tests: STR-4
