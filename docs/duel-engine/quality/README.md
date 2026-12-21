# Function mapping example

From the documentation root run `python3 -B verify_design.py`. The runner builds phase_example.c in a temporary directory, records successful cases against the source digest and checks both mapping rows. The example uses a hand-written one-function inventory. The main entry point is the test harness. No game code is included.

For production, run `python3 check_mapping.py inventory.csv function-tests.csv results.csv REVISION` from this directory. Use the actual commit and runner results with columns configuration,test,revision,status,evidence. Archive the independent inventory and evidence with the handoff. The checker validates reported links. It cannot detect an omitted source declaration or an assertion that checks the wrong property.
