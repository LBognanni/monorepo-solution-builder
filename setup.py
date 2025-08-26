from setuptools import setup, find_packages

setup(
    name="create-solution",
    version="1.0.0",
    description="A Python command-line tool that creates .NET solution files by automatically discovering and including all project dependencies",
    author="Solution Maker",
    packages=find_packages(),
    python_requires=">=3.7",
    install_requires=[
        # No runtime dependencies - uses only Python standard library
    ],
    extras_require={
        "dev": [
            "pytest>=7.0.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "create-solution=create_solution.main:main",
        ],
    },
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Software Development :: Build Tools",
        "Topic :: Utilities",
    ],
)