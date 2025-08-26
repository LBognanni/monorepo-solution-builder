#!/usr/bin/env python3
"""
Entry point script for create-solution CLI tool.
This allows running the tool with: python create_solution.py [args]
"""

from create_solution.main import main

if __name__ == '__main__':
    import sys
    sys.exit(main())