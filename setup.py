from setuptools import setup, find_packages

setup(
    name="david-ai-v2",
    version="2.0.0",
    packages=find_packages(),
    install_requires=[
        "anthropic>=0.39.0",
        "python-dotenv>=1.0.0",
    ],
    entry_points={
        "console_scripts": [
            "david=david.cli:main",
        ],
    },
    author="Your Name",
    description="Audio reading assistant with continuous conversation mode",
    python_requires=">=3.8",
)
