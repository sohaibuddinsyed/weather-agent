"""Setup file for weather-agent package."""

from setuptools import setup, find_packages

setup(
    name="weather-agent",
    version="0.1.0",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
)
