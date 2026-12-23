# RowDelta

Compare two CSV exports by ID, even when the rows move. Useful for answering “What changed in inventory since yesterday?” without sorting spreadsheets by hand.

## Try the sample

Python 3.9 or newer. No packages to install.

```sh
python rowdelta.py before.csv after.csv --key sku
```

| SKU | Change |
| --- | --- |
| 001 | Mango stock fell from 12 to 10 |
| 002 | Removed |
| 004 | Added |

The JSON report lists added and removed IDs and the old and new values of each changed field. Apple moved to the first row and stays out of the report.

## Use in a pipeline

Add `--check` for exit code 1 when data changes. Identical data returns 0. Invalid files return 2. Run the tests with `python -m unittest -v`.

Both UTF-8 files must have the same unique headers and a nonblank, unique key per record. Column order is flexible. Values are compared as exact strings, so `001` and `1` stay distinct. Both files must fit in memory.
