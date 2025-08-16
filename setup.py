"""
Setuptools setup script for backward compatibility
"""

from setuptools import setup, find_packages

setup(
    name="node-cleanup-manager",
    use_scm_version=True,
    packages=find_packages(),
    python_requires=">=3.8",
)