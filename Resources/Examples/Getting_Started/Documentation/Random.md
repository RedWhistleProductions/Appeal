# Random integers

`Random First Second` is a core Appeal command returning one integer in the
inclusive range between two C++ int bounds. Either order is accepted; equal
bounds return that value. Non-integers and values outside the int range are errors.

```appeal
Set_Var Die (Random 1 6)
Print Var Die
Print (Random -10 10)
```

The C++ implementation uses `std::mt19937_64` and
`std::uniform_int_distribution<int>`. It seeds each thread's generator once from
the high-resolution clock, then advances it on each call. Compiled scripts draw
at runtime too. This is time-seeded pseudorandomness, suitable for game rolls;
it is not true randomness or a cryptographic generator.
