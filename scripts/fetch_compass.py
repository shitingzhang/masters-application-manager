"""Collect unverified 指南者留学 case text from permitted public detail pages.

Record source URLs and timestamps, preserve selected evidence, mark absent
fields as missing, and stop on access restrictions. Use as a raw inventory.
"""

from public_case_fetch import main


if __name__ == "__main__":
    raise SystemExit(main("指南者留学", __doc__))
