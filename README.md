# Manual Double-Sided Printing

printing utility functions for double-sided printing

- merge pictures into pdf
- merge pdfs into a bigger pdf for easy manual double-sided printing (only 1 time flip is required)

## tips

for manual double-sided printing.

1. print all even pages in reverse order.
2. if total number of pages is odd, place another blank page on top of the printed even pages, otherwise skip this step.
3. print all the odd pages in reverse order.


# Manual Booklet Printing

- use Adobe Acrobat Reader
1. choose booklet mode
2. print back pages in normal order
3. flip the paper horizontally
4. print the front pages in normal order

## Dependency

```
OS	Installation Command
Linux (Debian/Ubuntu)	sudo apt-get install poppler-utils
macOS	brew install poppler (using Homebrew)
Windows	Download Poppler binaries (e.g., from a reputable source like Poppler for Windows) and add the bin folder to your system's PATH environment variable.
```