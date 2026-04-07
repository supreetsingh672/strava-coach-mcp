from setuptools import setup, find_packages

setup(
    name="strava-coach-mcp",
    version="0.1.0",
    description="MCP server that connects Strava to Claude for AI run coaching",
    author="Supreet Singh Thakur",
    author_email="supreetsingh672@github.com",
    url="https://github.com/supreetsingh672/strava-coach-mcp",
    package_dir={"": "src"},
    packages=find_packages(where="src"),
    python_requires=">=3.10",
    install_requires=[
        "mcp[cli]>=1.0.0",
        "requests>=2.31.0",
        "python-dotenv>=1.0.0",
    ],
    entry_points={
        "console_scripts": [
            "strava-coach-mcp=strava_coach.server:mcp.run",
        ],
    },
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
)
