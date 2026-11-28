"""PyInstaller entry point. Keep absolute imports for frozen execution."""
import multiprocessing

if __name__ == '__main__':
    multiprocessing.freeze_support()
    from pybe.__main__ import main
    main()
