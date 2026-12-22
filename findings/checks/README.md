# Running the calculations

`main_numbers.py` recalculates the main numbers of many pages with Python 3.11 or later and nothing else: `python findings/checks/main_numbers.py ST-042`. The other scripts go into detail. Run them from the top folder of this repository.

Some need more:

- Python packages: `python -m pip install defusedxml numpy scipy pandas openpyxl pyreadstat pillow pymupdf scikit-learn`
- Programs: `curl`, and `pdftotext` and `pdfimages` from Poppler, for scripts that read a paper's PDF
- [R](https://www.r-project.org/), for the file that ends in `.R`

Scripts that need a paper or its shared data download it from a public archive and check that it is the version we read. They print counts and summary results, never one person's row, and leave no file behind.
