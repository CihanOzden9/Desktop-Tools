"""CSV Reader - Giris noktasi.

Kullanim:
    python main.py [dosya.csv]
"""
import sys

from csv_reader.app import CSVReaderApp


def main() -> None:
    app = CSVReaderApp()
    if len(sys.argv) > 1:
        app.open_file(sys.argv[1])
    app.mainloop()


if __name__ == "__main__":
    main()
