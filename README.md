# package_statistics.py

A Python 3 command-line tool that downloads and parses the Debian Contents index
for a given architecture, then outputs the top 10 packages with the most associated files.

---

## How to Run

```bash
python package_statistics.py amd64
python package_statistics.py arm64
python package_statistics.py mips
```

No external dependencies — uses Python standard library only.

---
## Example Output

```
$ python package_statistics.py arm64
1. piglit                              54424
2. acl2-books                          20287
3. esys-particle                       18127
4. libboost1.88-dev                    16001
5. libboost1.83-dev                    15663
6. racket                              12202
7. libstarpu-dev                        9652
8. libtorch-dev                         8672
9. zoneminder                           8162
10. linux-headers-6.12.73+deb13-arm64  7478
```
---
## Workflow

```
download → parse → aggregate → output
```

| Step | Function | What it does |
|---|---|---|
| 1.Download | `download_file(arch)` | Fetches Contents-<arch>.gz from Debian mirror in chunks |
| 2.Parse | `parse_file(file_path)` | Reads the Debian Contents index format, separating each line into file path and package list |
| 3.Aggregate | `get_top_package(package_count)` | Sorts packages by file count, returns top 10 |
| 4.Output | `main()` | Prints ranked results to stdout |
---
## Approach & Design Decisions

### 1. No third-party dependencies
Used `urllib.request` from the standard library instead of `requests`.
This means the script runs on any machine with Python 3 — no pip install needed.

### 2. Streaming download
The Contents file is large (~20-50 MB compressed). The script reads it in
8192-byte chunks to avoid loading the entire file into memory at once.

### 3. Parsing strategy
Each line in the Contents index maps a file path to one or more packages.
Used `rsplit(None, 1)` to separate the file column from the package column,
then split the package column on commas and normalized each entry by taking
the last path component. A single file can belong to multiple packages,
so each package is counted independently.

### 4. Package name normalization
Package names appear as qualified names like `main/utils/foo`.
Used `pkg.split("/")[-1]` to extract just the package name (`foo`),
stripping the section prefix.

### 5. Sorting
Used `sorted()` with `reverse=True` for simplicity and readability.
`heapq.nlargest()` would be marginally faster at O(n log k) vs O(n log n),
but the difference is negligible for ~70,000 packages.

### 6. Error handling
- Architecture is validated indirectly — an invalid name returns a 404 and exits cleanly
- HTTP errors print a clear message to stderr and exit with a non-zero status
- Network failures are caught separately and reported to stderr
- All progress and error messages go to stderr so stdout contains only the clean results

---
## Code Organization
```
main()
├── download_file(arch)       # network layer
├── parse_file(file_path)     # parsing layer
├── get_top_package(count)    # aggregation layer
└── print results             # output layer
```

Each function has a single responsibility — easy to test, debug, and extend independently.

---
## Time Spent

| Task | Time |
|---|---|
| Reading the problem and Debian wiki | ~15 min |
| Writing and structuring the script | ~45 min |
| Testing against arm64, amd64, and an invalid architecture | ~15 min |
| Writing this README | ~15 min |
| **Total** | **~1.5 hours** |
