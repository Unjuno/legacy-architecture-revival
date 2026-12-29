# Extra audit assertion

The first independent replay checked all three fits against their
own expected bytes and verified training counts. A subsequent
unregistered assertion of equality across fits raised AssertionError.
It conflated equal aggregate error and equal question sequences.
Fits 54521 and 54522 have identical bytes. Fit 54523 differs from
each in one question code and zero winners. The revised audit
checks each fit independently. The registered live versus compiled
comparison is within fit. No result, criterion or input changed.
